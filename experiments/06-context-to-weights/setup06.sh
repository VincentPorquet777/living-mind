#!/bin/bash
set -e
cd /workspace
python3 -m venv /workspace/env
P=/workspace/env/bin/python
$P -m pip install -q --upgrade pip
$P -m pip install -q "torch==2.11.0" --index-url https://download.pytorch.org/whl/cu128
$P -m pip install -q "transformers==5.27.1" accelerate huggingface_hub
$P -c "import torch,transformers; assert torch.cuda.is_available(); print(torch.__version__, transformers.__version__, torch.cuda.get_device_name())"
$P -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen3-4B', allow_patterns=['*.json','*.safetensors','*.txt'])" > /dev/null 2>&1
echo SETUP_OK
