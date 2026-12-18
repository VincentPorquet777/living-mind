"""Experiment 06: writing context into weights (see BRIEF.md).

Usage:
  python run.py ceiling [--seed 69]        # floor and ceiling on one seed's lessons
  python run.py pilot                      # seed 69: timing, LoRA steps, ridge strength
  python run.py part1 --seeds 60,61,...    # one lesson, every method
  python run.py part2 --seeds 60,61,62 --methods A,L
  python run.py report                     # charts + summary.md

The base model stays frozen in its own precision. Every change is held beside it in small
fp32 low-rank pairs (one module per linear layer), so the change can be measured exactly
and removed exactly, and so small changes are not lost to bf16 rounding.
"""
import os
os.environ.setdefault("USE_HUB_KERNELS", "0")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import argparse
import json
import math
import random
import re
import sys
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import lessons as LS  # noqa: E402
from lessons import FactLesson, RuleLesson  # noqa: E402
from general import general_candidates, NEUTRAL  # noqa: E402

RESULTS = HERE / "results.json"
CONFIG = HERE / "config.json"

DEFAULTS = {
    "model": "Qwen/Qwen3-4B",
    "dtype": "bfloat16",
    "n_words": 8, "n_probes": 256,
    "lora_r": 16, "lora_alpha": 32,
    "target_modules": ["gate_proj", "up_proj", "down_proj"],
    "lr": 2e-4, "steps": 200, "batch": 8,
    "a_out_weight": 0.015, "topk": 64,
    "ridge_alpha": 1.0, "l_rank": 64, "l_max_rows": 4096,
    "replay_per_lesson": 64,
    "part2_lessons": 8,
}
DEV = "cuda"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def load_cfg():
    cfg = dict(DEFAULTS)
    if CONFIG.exists():
        cfg.update(json.loads(CONFIG.read_text()).get("settings", {}))
    return cfg


def load_results():
    return json.loads(RESULTS.read_text()) if RESULTS.exists() else {}


def save_results(res):
    tmp = RESULTS.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=1))
    tmp.replace(RESULTS)


# ================================================================ low-rank change beside a frozen linear
class DeltaLinear(nn.Module):
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.frozen = []          # list of (A [r, in], B [out, r]) kept in fp32 (or bf16 for space)
        self.A = None             # trainable pair
        self.B = None
        self.scale = 1.0

    def forward(self, x):
        y = self.base(x)
        if not self.frozen and self.A is None:
            return y
        xf = x.float()
        d = None
        for A, B in self.frozen:
            t = (xf @ A.float().t()) @ B.float().t()
            d = t if d is None else d + t
        if self.A is not None:
            t = (xf @ self.A.t()) @ self.B.t() * self.scale
            d = t if d is None else d + t
        return y + d.to(y.dtype)

    def start_training(self, r, alpha, seed):
        g = torch.Generator(device="cpu").manual_seed(seed)
        fan_in = self.base.in_features
        bound = 1 / math.sqrt(fan_in)
        A = (torch.rand(r, fan_in, generator=g) * 2 - 1) * bound
        self.A = nn.Parameter(A.to(DEV))
        self.B = nn.Parameter(torch.zeros(self.base.out_features, r, device=DEV))
        self.scale = alpha / r

    def freeze_training(self, store_dtype=torch.bfloat16):
        if self.A is None:
            return
        self.frozen.append((self.A.detach().to(store_dtype), (self.B.detach() * self.scale).to(store_dtype)))
        self.A = self.B = None

    def drop_training(self):
        self.A = self.B = None

    def clear(self):
        self.frozen = []
        self.A = self.B = None

    def delta_sq_norm(self):
        """||sum of all frozen B A||_F^2, computed without forming the dense matrix."""
        if not self.frozen:
            return 0.0
        As = torch.cat([A.float() for A, _ in self.frozen], 0)   # [R, in]
        Bs = torch.cat([B.float() for _, B in self.frozen], 1)   # [out, R]
        return float(torch.trace((Bs.t() @ Bs) @ (As @ As.t())))


# ================================================================ model plumbing
class Lab:
    def __init__(self, cfg):
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.backends.cuda.matmul.allow_tf32 = False
        torch.backends.cudnn.allow_tf32 = False
        self.cfg = cfg
        self.tok = AutoTokenizer.from_pretrained(cfg["model"])
        self.eot = self.tok.convert_tokens_to_ids("<|endoftext|>")
        dtype = getattr(torch, cfg["dtype"])
        self.model = AutoModelForCausalLM.from_pretrained(cfg["model"], dtype=dtype).to(DEV)
        self.model.eval()
        for p in self.model.parameters():
            p.requires_grad_(False)
        gc = self.model.generation_config
        gc.temperature = gc.top_p = gc.top_k = None
        gc.do_sample = False
        self.layers = self.find_layers()
        self.n_layers = len(self.layers)
        # norms of every linear weight in each layer (denominator for "how much changed")
        self.layer_norm2 = []
        for layer in self.layers:
            s = 0.0
            for name, mod in layer.named_modules():
                if isinstance(mod, nn.Linear):
                    s += float(mod.weight.float().pow(2).sum())
            self.layer_norm2.append(s)
        # wrap target modules
        self.deltas = []   # (layer index, module name, DeltaLinear)
        for i, layer in enumerate(self.layers):
            for parent_name in ("mlp", "self_attn"):
                parent = getattr(layer, parent_name)
                for name in cfg["target_modules"]:
                    if hasattr(parent, name):
                        dl = DeltaLinear(getattr(parent, name))
                        setattr(parent, name, dl)
                        self.deltas.append((i, name, dl))
        self.backbone = self.model.model
        self.lm_head = self.model.lm_head

    def find_layers(self):
        for name, mod in self.model.named_modules():
            if name.endswith("layers") and isinstance(mod, nn.ModuleList):
                return mod
        raise RuntimeError("no layers")

    def down(self, i):
        for li, name, dl in self.deltas:
            if li == i and name == "down_proj":
                return dl
        raise RuntimeError("down_proj is not a target module")

    def clear_all(self):
        for _, _, dl in self.deltas:
            dl.clear()

    def change_by_layer(self):
        d2 = [0.0] * self.n_layers
        for i, _, dl in self.deltas:
            d2[i] += dl.delta_sq_norm()
        rel = [math.sqrt(d / b) for d, b in zip(d2, self.layer_norm2)]
        total = math.sqrt(sum(d2) / sum(self.layer_norm2))
        return rel, total

    def trainable(self):
        return [p for _, _, dl in self.deltas for p in (dl.A, dl.B) if p is not None]

    # ---- tokens
    def enc(self, text):
        return self.tok(text, add_special_tokens=False).input_ids if text else []

    # ---- generation (greedy, left padded)
    @torch.no_grad()
    def generate(self, prompts_ids, max_new, bs=8):
        outs = []
        for i in range(0, len(prompts_ids), bs):
            chunk = prompts_ids[i:i + bs]
            L = max(len(x) for x in chunk)
            ids = torch.full((len(chunk), L), self.eot)
            att = torch.zeros((len(chunk), L), dtype=torch.long)
            for j, x in enumerate(chunk):
                ids[j, L - len(x):] = torch.tensor(x)
                att[j, L - len(x):] = 1
            g = self.model.generate(input_ids=ids.to(DEV), attention_mask=att.to(DEV),
                                    max_new_tokens=max_new, do_sample=False,
                                    pad_token_id=self.eot, eos_token_id=self.eot)
            for j in range(len(chunk)):
                outs.append(self.tok.decode(g[j, L:], skip_special_tokens=True))
        return outs

    # ---- forward with per-layer states (right padded)
    def forward(self, seqs, starts, n_logits=None, want_states=True, stop_after=None, capture_down_in=None):
        """seqs: token lists; starts: where the shared part (question + answer) begins.
        states: [n_layers, n_shared, H] per item (layer outputs at shared positions).
        logits: at the n_logits positions that predict the last n_logits tokens of each item."""
        L = max(len(x) for x in seqs)
        ids = torch.full((len(seqs), L), self.eot)
        att = torch.zeros((len(seqs), L), dtype=torch.long)
        for j, x in enumerate(seqs):
            ids[j, :len(x)] = torch.tensor(x)
            att[j, :len(x)] = 1
        ids, att = ids.to(DEV), att.to(DEV)
        caught, hooks = {}, []

        class Stop(Exception):
            pass

        def mk(i):
            def hook(mod, inp, out):
                h = out[0] if isinstance(out, tuple) else out
                # without gradients (teacher, L) the states go straight to the CPU to keep the card under 10 GB
                caught[i] = h if torch.is_grad_enabled() else h.to("cpu")
                if stop_after is not None and i == stop_after:
                    raise Stop()
            return hook
        if want_states or stop_after is not None:
            for i, layer in enumerate(self.layers):
                if stop_after is None or i <= stop_after:
                    hooks.append(layer.register_forward_hook(mk(i)))
        if capture_down_in is not None:
            def dh(mod, inp):
                caught["down_in"] = inp[0].float().cpu()
            hooks.append(self.down(capture_down_in).register_forward_pre_hook(dh))
        last = None
        try:
            try:
                out = self.backbone(input_ids=ids, attention_mask=att)
                last = out.last_hidden_state
            except Stop:
                pass
        finally:
            for h in hooks:
                h.remove()
        res = []
        layer_ids = sorted(k for k in caught if isinstance(k, int))
        for j, x in enumerate(seqs):
            s, e = starts[j], len(x)
            item = {}
            if want_states:
                item["states"] = torch.stack([caught[i][j, s:e] for i in layer_ids])
            if capture_down_in is not None:
                item["down_in"] = caught["down_in"][j, s:e]
            if n_logits is not None and last is not None:
                k = n_logits[j]
                item["logits"] = self.lm_head(last[j, e - 1 - k:e - 1]).float()
            res.append(item)
        return res


# ================================================================ prompts
def student_seq(lab, frame_ids, q_ids, a_ids=()):
    return [lab.eot] + frame_ids + list(q_ids) + list(a_ids)


def teacher_seq(lab, frame_ids, ctx_ids, q_ids, a_ids=()):
    return [lab.eot] + frame_ids + ctx_ids + list(q_ids) + list(a_ids)


# ================================================================ scoring
def words_of(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def score_one(kind, out, expected):
    if kind == "word":
        w = words_of(out.split("\n")[0])
        return bool(w) and w[0] == expected[0]
    if kind == "line":
        return words_of(out.split("\n")[0])[:len(expected) + 1] == expected
    if kind == "firstcolour":
        cols = [x for x in words_of(out.split("\n")[0]) if x in LS.COLOURS]
        return bool(cols) and cols[0] == expected[0]
    if kind == "lastis":
        found = re.findall(r"\bis ([a-z]+)", out.split("\n")[0].lower())
        return bool(found) and found[-1] == expected[0]
    if kind == "answer":
        for line in out.split("\n"):
            if line.strip().startswith("answer:"):
                return words_of(line.split("answer:", 1)[1]) == expected
        return False
    raise ValueError(kind)


MAX_NEW = {"word": 5, "line": 14, "answer": 64, "firstcolour": 8, "lastis": 24}


def run_tests(lab, lesson, with_context=False, keep=0):
    frame = lab.enc(lesson.frame)
    ctx = lab.enc(lesson.context) if with_context else []
    out = {}
    for name, items in lesson.tests.items():
        kind = lesson.parse[name]
        prompts = [teacher_seq(lab, frame, ctx, lab.enc(q)) for q, _ in items]
        gens = lab.generate(prompts, MAX_NEW[kind])
        ok = [score_one(kind, g, exp) for g, (_, exp) in zip(gens, items)]
        out[name] = sum(ok) / len(ok)
        if keep:
            out[name + "_wrong"] = [(q, exp, g) for (q, exp), g, k in zip(items, gens, ok) if not k][:keep]
    return out


def general_set(lab):
    cache = HERE / f"general_kept_{lab.cfg['model'].split('/')[-1]}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    cands = general_candidates()
    gens = lab.generate([[lab.eot] + lab.enc(c["prompt"]) for c in cands], 6)
    kept = [c for c, g in zip(cands, gens) if words_of(g) and words_of(g)[0] in c["accept"]]
    log(f"general questions: {len(kept)} of {len(cands)} answered by the bare model; keeping 100")
    kept = kept[:100]
    cache.write_text(json.dumps(kept, indent=1))
    return kept


def general_score(lab, kept):
    gens = lab.generate([[lab.eot] + lab.enc(c["prompt"]) for c in kept], 6)
    return sum(1 for c, g in zip(kept, gens) if words_of(g) and words_of(g)[0] in c["accept"]) / len(kept)


@torch.no_grad()
def neutral_logprobs(lab):
    out = []
    for s in NEUTRAL:
        ids = [lab.eot] + lab.enc(s)
        r = lab.forward([ids], [0], n_logits=[len(ids) - 1], want_states=False)[0]
        out.append(F.log_softmax(r["logits"], -1).cpu())
    return out


@torch.no_grad()
def neutral_drift(lab, bare_lp):
    """Mean KL(bare || edited) per token over the neutral sentences."""
    tot, n = 0.0, 0
    for s, b in zip(NEUTRAL, bare_lp):
        ids = [lab.eot] + lab.enc(s)
        r = lab.forward([ids], [0], n_logits=[len(ids) - 1], want_states=False)[0]
        lp = F.log_softmax(r["logits"], -1)
        b = b.to(DEV)
        tot += float((b.exp() * (b - lp)).sum())
        n += b.shape[0]
    return tot / n


# ================================================================ teacher targets
def cut_answer(lesson, text):
    """The teacher's own answer, cut where a single answer ends."""
    if lesson.kind == "rule":
        lines = text.split("\n")
        keep = []
        for line in lines:
            keep.append(line)
            if line.strip().startswith("answer:"):
                break
            if len(keep) >= 2:
                break
        return "\n".join(keep) + "\n"
    return text.split("\n")[0] + "\n"


@torch.no_grad()
def teacher_targets(lab, lesson, questions, own=False, bs=8):
    """Targets for writing. own=False: the model with the lesson in context (the teacher).
    own=True: the current model itself without context (self-replay targets).
    Returns items with the student sequence and the teacher's answer, states and top-k."""
    cfg = lab.cfg
    frame = lab.enc(lesson.frame)
    ctx = [] if own else lab.enc(lesson.context)
    q_ids = [lab.enc(q) for q in questions]
    max_new = 64 if lesson.kind == "rule" else 10
    gens = lab.generate([teacher_seq(lab, frame, ctx, q) for q in q_ids], max_new)
    items = []
    for q, qi, g in zip(questions, q_ids, gens):
        a = cut_answer(lesson, g)
        ai = lab.enc(a)
        items.append({"q": q, "answer": a, "q_ids": qi, "a_ids": ai,
                      "stud": student_seq(lab, frame, qi, ai), "start": 1 + len(frame)})
    for i in range(0, len(items), bs):
        chunk = items[i:i + bs]
        seqs = [teacher_seq(lab, frame, ctx, it["q_ids"], it["a_ids"]) for it in chunk]
        starts = [1 + len(frame) + len(ctx)] * len(chunk)
        res = lab.forward(seqs, starts, n_logits=[len(it["a_ids"]) for it in chunk])
        for it, r in zip(chunk, res):
            it["states"] = r["states"].to("cpu", torch.bfloat16)
            lp = F.log_softmax(r["logits"], -1)
            v, idx = lp.topk(cfg["topk"], -1)
            it["top_idx"], it["top_lp"] = idx.cpu(), v.cpu()
    return items


# ================================================================ writing methods
def rms(x):
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6)


def write_gradient(lab, method, new_items, replay_items, seed):
    """T, O or A: train one fresh low-rank pair per target module, then freeze it."""
    cfg = lab.cfg
    for k, (_, _, dl) in enumerate(lab.deltas):
        dl.start_training(cfg["lora_r"], cfg["lora_alpha"], seed * 1000 + k)
    params = lab.trainable()
    opt = torch.optim.AdamW(params, lr=cfg["lr"], weight_decay=0.0)
    rng = random.Random(f"write-{seed}-{method}")
    lab.model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    lab.model.train()
    B = cfg["batch"]
    losses = []
    for step in range(cfg["steps"]):
        if replay_items:
            batch = rng.sample(new_items, B // 2) + rng.sample(replay_items, B - B // 2)
        else:
            batch = rng.sample(new_items, B)
        seqs = [it["stud"] for it in batch]
        starts = [it["start"] for it in batch]
        res = lab.forward(seqs, starts, n_logits=[len(it["a_ids"]) for it in batch],
                          want_states=(method == "A"))
        loss = 0.0
        for it, r in zip(batch, res):
            lp = F.log_softmax(r["logits"], -1)
            if method == "T":
                tgt = torch.tensor(it["a_ids"], device=DEV)
                loss = loss + F.nll_loss(lp, tgt)
            else:
                p = F.softmax(it["top_lp"].to(DEV), -1)
                out_l = -(p * lp.gather(-1, it["top_idx"].to(DEV))).sum(-1).mean()
                if method == "O":
                    loss = loss + out_l
                else:
                    t = it["states"].to(DEV).float()
                    s = r["states"].float()
                    act = (rms(s) - rms(t)).pow(2).mean()
                    loss = loss + act + cfg["a_out_weight"] * out_l
        loss = loss / len(batch)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        losses.append(float(loss))
    lab.model.eval()
    lab.model.gradient_checkpointing_disable()
    for _, _, dl in lab.deltas:
        dl.freeze_training()
    return {"loss_first": sum(losses[:10]) / 10, "loss_last": sum(losses[-10:]) / 10}


@torch.no_grad()
def write_local(lab, new_items, replay_items, bs=16):
    """L: layer by layer from the bottom, one ridge-regression change to that layer's MLP output
    weights so the layer's output on the probes matches the target; recompute above; move up.
    The change is kept as its best rank-r part (reduced-rank regression), r = l_rank."""
    cfg = lab.cfg
    items = new_items + replay_items
    r_keep = cfg["l_rank"]
    info = []
    for li in range(lab.n_layers):
        Xs, Rs = [], []
        for i in range(0, len(items), bs):
            chunk = items[i:i + bs]
            res = lab.forward([it["stud"] for it in chunk], [it["start"] for it in chunk],
                              stop_after=li, capture_down_in=li)
            for it, r in zip(chunk, res):
                Xs.append(r["down_in"])
                Rs.append(it["states"][li].float() - r["states"][li].float())
        X = torch.cat(Xs)          # [N, Dff]
        R = torch.cat(Rs)          # [N, H]
        del Xs, Rs
        if X.shape[0] > cfg["l_max_rows"]:   # a fixed random subset of positions per layer
            keep = torch.randperm(X.shape[0], generator=torch.Generator().manual_seed(li))[:cfg["l_max_rows"]]
            X, R = X[keep], R[keep]
        X, R = X.to(DEV), R.to(DEV)
        N = X.shape[0]
        K = X @ X.t()
        lam = cfg["ridge_alpha"] * float(torch.trace(K)) / N
        K.diagonal().add_(lam)
        sol = torch.linalg.solve(K, R)       # [N, H]
        del K
        Wt = X.t() @ sol                      # [Dff, H]  (change, transposed)
        fit = X @ Wt                          # [N, H]
        _, _, Vh = torch.linalg.svd(fit, full_matrices=False)
        V = Vh[:r_keep].t()                   # [H, r]
        A = (Wt @ V).t().contiguous()         # [r, Dff]
        Bm = V.contiguous()                   # [H, r]
        lab.down(li).frozen.append((A, Bm))
        before = float(R.pow(2).sum())
        after = float((R - (X @ A.t()) @ Bm.t()).pow(2).sum())
        info.append(round(after / max(before, 1e-12), 4))
        del X, R, sol, Wt, fit
        torch.cuda.empty_cache()
    return {"residual_left_by_layer": info}


# ================================================================ one write + its tests
def evaluate(lab, lesson, kept, bare_lp, keep=0):
    out = run_tests(lab, lesson, keep=keep)
    out["unrelated"] = general_score(lab, kept)
    out["neutral_kl"] = neutral_drift(lab, bare_lp)
    rel, total = lab.change_by_layer()
    out["change_by_layer"] = [round(x, 7) for x in rel]
    out["change_total"] = total
    return out


def do_write(lab, method, new_items, replay_items, seed):
    t = time.time()
    if method == "L":
        info = write_local(lab, new_items, replay_items)
    else:
        info = write_gradient(lab, method, new_items, replay_items, seed)
    info["write_seconds"] = round(time.time() - t, 1)
    info["peak_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    return info


def build_lesson(seed, kind, idx=0, cfg=None):
    if kind == "fact":
        return FactLesson(seed, idx, cfg["n_words"]).build(cfg["n_probes"])
    return RuleLesson(seed, cfg["n_words"]).build(cfg["n_probes"])


# ================================================================ commands
def cmd_ceiling(lab, seed, keep=4):
    res = {}
    for kind in ("fact", "rule"):
        lesson = build_lesson(seed, kind, cfg=lab.cfg)
        floor = run_tests(lab, lesson)
        ceil = run_tests(lab, lesson, with_context=True, keep=keep)
        log(kind, "floor  ", floor)
        log(kind, "ceiling", {k: v for k, v in ceil.items() if not k.endswith("_wrong")})
        for k, v in ceil.items():
            if k.endswith("_wrong"):
                for row in v:
                    log("   wrong", k, repr(row)[:200])
        res[kind] = {"floor": floor, "ceiling": {k: v for k, v in ceil.items() if not k.endswith("_wrong")}}
    return res


def part1_seed(lab, seed, methods, kept, bare_lp, res, key="part1", kinds=("fact", "rule")):
    for kind in kinds:
        slot = res.setdefault(key, {}).setdefault(str(seed), {}).setdefault(kind, {})
        lesson = build_lesson(seed, kind, cfg=lab.cfg)
        lab.clear_all()
        if "floor" not in slot:
            slot["floor"] = run_tests(lab, lesson)
            slot["ceiling"] = run_tests(lab, lesson, with_context=True)
            slot["floor"]["unrelated"] = general_score(lab, kept)
            log(seed, kind, "floor", slot["floor"], "ceiling", slot["ceiling"])
        t = time.time()
        items = teacher_targets(lab, lesson, lesson.probes)
        slot["teacher_seconds"] = round(time.time() - t, 1)
        slot["teacher_example"] = [items[0]["q"], items[0]["answer"], items[-1]["q"], items[-1]["answer"]]
        for m in methods:
            if m in slot:
                continue
            lab.clear_all()
            info = do_write(lab, m, items, [], seed)
            ev = evaluate(lab, lesson, kept, bare_lp, keep=3)
            ev.update(info)
            slot[m] = ev
            log(seed, kind, m, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in ev.items()
                                if k not in ("change_by_layer", "residual_left_by_layer") and not k.endswith("_wrong")})
            save_results(res)
        lab.clear_all()
        del items
        torch.cuda.empty_cache()


def part2_run(lab, seed, method, replay, kept, bare_lp, res):
    cfg = lab.cfg
    key = f"{method}|{'replay' if replay else 'no-replay'}"
    slot = res.setdefault("part2", {}).setdefault(key, {}).setdefault(str(seed), {})
    if slot.get("done"):
        return
    lab.clear_all()
    lessons = [FactLesson(seed, i, cfg["n_words"]).build(cfg["n_probes"]) for i in range(cfg["part2_lessons"])]
    slot["matrix"] = []        # row k: scores on lessons 0..k after writing lesson k
    slot["names"] = [l.name for l in lessons]
    for k, lesson in enumerate(lessons):
        t = time.time()
        new = teacher_targets(lab, lesson, lesson.probes)
        replay_items = []
        if replay and k > 0:
            for j in range(k):
                rng = random.Random(f"replay-{seed}-{k}-{j}")
                qs = rng.sample(lessons[j].probes, cfg["replay_per_lesson"])
                replay_items += teacher_targets(lab, lessons[j], qs, own=True)
        info = do_write(lab, method, new, replay_items, seed * 100 + k)
        row = []
        for j in range(k + 1):
            sc = run_tests(lab, lessons[j])
            row.append(sc)
        slot["matrix"].append(row)
        slot.setdefault("info", []).append({"write_seconds": info["write_seconds"],
                                            "step_seconds": round(time.time() - t, 1)})
        log(seed, key, f"after lesson {k}", [round((r["direct"] + r["applied"] + r["chained"] + r["inverse"]) / 4, 2) for r in row])
        save_results(res)
        del new, replay_items
        torch.cuda.empty_cache()
    slot["unrelated_end"] = general_score(lab, kept)
    slot["neutral_kl_end"] = neutral_drift(lab, bare_lp)
    slot["change_total_end"] = lab.change_by_layer()[1]
    slot["done"] = True
    save_results(res)
    lab.clear_all()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--seed", type=int, default=69)
    ap.add_argument("--seeds", default="60,61,62,63,64")
    ap.add_argument("--methods", default="T,O,A,L")
    ap.add_argument("--set", default="", help="key=value overrides for the pilot only")
    ap.add_argument("--kinds", default="fact,rule")
    a = ap.parse_args()
    cfg = load_cfg()
    for kv in filter(None, a.set.split(",")):
        k, v = kv.split("=")
        cfg[k] = type(DEFAULTS[k])(float(v)) if isinstance(DEFAULTS[k], (int, float)) else v
    if a.cmd == "report":
        import report
        report.main()
        return
    lab = Lab(cfg)
    log("model", cfg["model"], cfg["dtype"], "layers", lab.n_layers, "targets", cfg["target_modules"],
        "GPU GB", round(torch.cuda.memory_allocated() / 1e9, 2))
    res = load_results()
    methods = a.methods.split(",")
    if a.cmd == "ceiling":
        t = time.time()
        r = cmd_ceiling(lab, a.seed)
        log("ceiling took", round(time.time() - t), "s")
        res.setdefault("ceiling_checks", {})[f"{cfg['model']}|seed{a.seed}|{time.strftime('%m-%d %H:%M')}"] = r
        save_results(res)
        return
    kept = general_set(lab)
    bare_lp = neutral_logprobs(lab)
    if a.cmd == "pilot":
        tag = f"pilot|{a.set or 'default'}"
        sub = {}
        part1_seed(lab, a.seed, methods, kept, bare_lp, sub, key="p", kinds=a.kinds.split(","))
        res.setdefault("pilot", {})[tag] = sub["p"]
        save_results(res)
    elif a.cmd == "part1":
        for s in [int(x) for x in a.seeds.split(",")]:
            part1_seed(lab, s, methods, kept, bare_lp, res, kinds=a.kinds.split(","))
    elif a.cmd == "part1fix":
        # added 18 Dec: the fact lesson rerun with the same frozen settings, to score the words outside
        # swap pairs (chained_ns, inverse_ns), which the first Part 1 pass did not separate
        for s in [int(x) for x in a.seeds.split(",")]:
            part1_seed(lab, s, methods, kept, bare_lp, res, key="part1_fix", kinds=["fact"])
    elif a.cmd == "part2":
        for s in [int(x) for x in a.seeds.split(",")]:
            for m in methods:
                for replay in (False, True):
                    part2_run(lab, s, m, replay, kept, bare_lp, res)
    log("peak GPU GB", round(torch.cuda.max_memory_allocated() / 1e9, 2))


if __name__ == "__main__":
    main()
