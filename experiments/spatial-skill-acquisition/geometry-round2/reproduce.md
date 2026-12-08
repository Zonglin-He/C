# 复现实验

从本目录运行。沿用上轮已下载的 VideoWorld 2 官方模型、推理依赖和四个 Video-CraftBench 开发视频。[模型与开发数据准备](../reproduce.md)

```bash
export VW2_ASSETS=/tmp/stop-vw2
export FOLD_ASSETS=/tmp/stop-fold2
export VW2_PYTHON="$(command -v python)"
export VW2_FFMPEG="$(command -v ffmpeg)"
experiment="$PWD"
export PYTHONPATH="$experiment/source:$experiment/../source:$VW2_ASSETS/VideoWorld/VideoWorld2:$PYTHONPATH"
weights="$VW2_ASSETS/checkpoints"
output="$experiment/evidence-repro"
mkdir -p "$FOLD_ASSETS" "$output"

curl -fL --retry 3 'https://huggingface.co/datasets/mayaweiz/PurelandFold/resolve/df09f5169a6a1e8bdd9f6c97ea235a42e2c7fa0b/data/train-00000-of-00001.parquet' -o "$FOLD_ASSETS/parquet"
sha256sum "$FOLD_ASSETS/parquet"
"$VW2_PYTHON" -m fetch_heart "$output/heart-provenance.json" --heart "$FOLD_ASSETS/heart"
"$VW2_PYTHON" -m data_read --parquet "$FOLD_ASSETS/parquet" --root "$FOLD_ASSETS/frames" --out "$output/benchmark-audit.json"
"$VW2_PYTHON" -m run_round --weights "$weights" --out "$output" --heart "$FOLD_ASSETS/heart" --frames "$FOLD_ASSETS/frames" --prior "$experiment/../evidence/prepared"
for stage in folded_start paired_checks pose_check; do
  "$VW2_PYTHON" -m "$stage" --weights "$weights" --out "$output" --heart "$FOLD_ASSETS/heart" --frames "$FOLD_ASSETS/frames"
done

mkdir -p "$VW2_ASSETS/renderer/checkpoints"
ln -sfnT "$weights" "$VW2_ASSETS/renderer/checkpoints/VideoWorld2_dLDM_2B"
cd "$VW2_ASSETS/renderer"
"$VW2_PYTHON" -m render_pairs --weights "$weights" --out "$output"
"$VW2_PYTHON" -m render_pairs --weights "$weights" --out "$output" --heart "$FOLD_ASSETS/heart"
"$VW2_PYTHON" -m summarize "$output"
```

Parquet 的预期 SHA-256 为 `76cf5123b569837eedf696c8382beb0a5deea5cb93010d252bb5a5e072d129f0`。关键帧网页资源的逐文件散列记录于 [evidence/heart-provenance.json](evidence/heart-provenance.json)。CPU 索引读取额外需要 `duckdb`。DiT 使用已发布的 2B 480p 配置、固定 tokenizer 和负向嵌入。本次运行使用 RTX 5090 上 PyTorch 2.15.0+cu132，单卡 eager 模式用 PyTorch 实现 RMSNorm 与位置编码。
