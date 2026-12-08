# Phase 1 复跑

从本实验目录开始，使用 PyTorch CUDA、OpenCV、NumPy、SciPy、timm、Diffusers 0.37.1、Accelerate 1.13.0、safetensors 和 huggingface_hub。RTX 5090 上完成正式测试。设 `VKC_ASSETS` 指向已有 `vjepa2/` 与 `large.sparse.pt` 的模型目录，`VKC_CACHE` 指向权重缓存路径，`VKC_OUTPUT` 指向新结果目录。V-JEPA 2 权重与模型环境见 [WM Round 7](../../physical-latent-tta/round7/reproduce.md)。

```bash
export PYTHONPATH="$PWD/source:$PWD/../physical-latent-tta/source:${PYTHONPATH:-}"
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
mkdir -p "$VKC_OUTPUT"

python - <<'PY'
import os
from pathlib import Path
from huggingface_hub import snapshot_download

cache = Path(os.environ['VKC_CACHE'])
snapshot_download('Wan-AI/Wan2.1-T2V-1.3B-Diffusers',
    revision='0fad780a534b6463e45facd96134c9f345acfa5b',
    local_dir=cache/'config',allow_patterns=['transformer/config.json','vae/config.json'])
snapshot_download('Comfy-Org/Wan-2.1',
    revision='d6258323e18f14c60d37899da97ca555f3118259',
    local_dir=cache/'package',allow_patterns=[
        'split_files/diffusion_models/wan2.1_t2v_1.3B_bf16.safetensors',
        'split_files/vae/wan_2.1_vae.safetensors'])
PY
python -m prepare_wan "$VKC_CACHE/package" "$VKC_CACHE/config" "$VKC_CACHE/diffusers"

for split in dev confirm; do
  python -m worlds "$split" "$VKC_OUTPUT"
  python -m run_jepa "$split" "$VKC_ASSETS" "$VKC_OUTPUT"
  python -m run_wan "$split" "$VKC_CACHE/diffusers" "$VKC_OUTPUT" --batch 24
done
cp phase1/{protocol.md,wan-protocol-addendum.md,example.png,reproduce.md} "$VKC_OUTPUT"
python -m diagnose "$VKC_ASSETS" "$VKC_OUTPUT"
python -m diagnose_attention "$VKC_ASSETS" "$VKC_OUTPUT"
python -m evaluate "$VKC_OUTPUT"
```

设计文件保存种子、候选哈希和评估答案。预测文件保存所有候选的分值，Wan 另保留每个噪声水平的未聚合损失。运行支持逐环境续跑。重新执行相同分析时保留原始预测文件和锁定协议。模型提交、GPU、样本数和推理时间写入汇总。推理时间从准备输入计至能量输出，模型下载和初始化另计。
