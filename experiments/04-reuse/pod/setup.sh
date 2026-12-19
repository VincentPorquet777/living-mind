#!/bin/bash
# Runs on the pod: the same library versions as the PC, then the model download.
set -e
cd /workspace/04
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH=$HOME/.local/bin:$PATH
uv venv --python 3.12 /workspace/env
P=/workspace/env/bin/python
uv pip install --python $P torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
if ! $P -c "import torch; assert torch.cuda.is_available()"; then
  echo "cu128 torch cannot use this driver; trying cu126"
  uv pip install --python $P --reinstall torch==2.11.0 --index-url https://download.pytorch.org/whl/cu126
fi
uv pip install --python $P -r requirements.txt
$P -c "import torch; print(torch.__version__, torch.cuda.get_device_name())"
$P -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-0.6B')"
echo SETUP_OK
