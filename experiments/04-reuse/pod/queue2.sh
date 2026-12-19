#!/bin/bash
# Second pod: the runs the first pod's GPU failure stopped. B resumes after its last finished skill.
cd /workspace/04
P=/workspace/env/bin/python
export PYTHONUTF8=1 OMP_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
mkdir -p logs
job() {
  for t in 1 2 3; do
    $P -u run.py run --arm $1 --seeds $2 >> logs/main-$1-$2.log 2>&1 && return
    echo "try $t failed" >> logs/main-$1-$2.log; sleep 30
  done
}
for j in "B 42" "B 40" "B 41" "A 40" "A 41" "A 42"; do
  job $j &
  while [ $(jobs -r | wc -l) -ge 5 ]; do wait -n; done
done
wait
date > logs/ALL_DONE
