# Visual Witness 复跑

共享路径分别取实验目录、下载目录、作者代码和先前冻结模型本地资产。包使用 NumPy、PyTorch CUDA、Transformers、Accelerate、Decord、Pillow、Safetensors 和 Matplotlib。数据下载复用上一轮对公开归档的 HTTP Range、ZIP CRC 和成员读取代码。

```bash
exp="$PWD"
assets=/tmp/stop-visual-witness
meta_model=/tmp/stop-physical.igEhzs
dino=/tmp/stop-change-pilot/dino-snapshot
qwen=/home/administ/3eed/assets/models/Qwen3-VL-8B-Instruct/0c351dd01ed87e9c1b53cbc748cba10e6187ff3b
export PYTHONPATH="$exp/source:$exp/../visual-relation-pilots/source:$PYTHONPATH"

python -m acquire --assets "$assets" --out "$exp/evidence" --repo "$assets/Temporal-Cloze"
python -m gaussian "$exp/evidence/gaussian.json"
python -m pilot --assets "$assets" --checkpoint "$meta_model" --dino "$dino" --out "$exp/evidence"
python -m seam --assets "$assets" --checkpoint "$meta_model" --out "$exp/evidence"
python -m seam --assets "$assets" --checkpoint "$meta_model" --out "$exp/evidence" --cohort confirmation
```

V-JEPA 是 Meta 官方代码版本 `204698b45b3712590f06245fbfba32d3be539812`。使用发布的 384 分辨率 ViT-B distilled EMA 编码器与 predictor，以及 ViT-G target encoder。ViT-G 在先前工作中从发布权重转换为 FP16 Safetensors。模型均冻结，运行 BF16。DINOv2 ViT-L/14 使用发布权重 `47b73eefe95e8d44ec3623f8890bd894b6ea2d6c`。视频的原发布 ID、归档成员 CRC 或原始 LFS SHA-256、下载的 SHA-256 与原视频分组保存在 `evidence`，大体积视频与模型留在本机缓存。

P0 满足 [预设门槛](protocol.md) 时，下面的命令运行 P1–P3。校准和确认按名单锁定并使用不同原始视频。

```bash
for cohort in calibration confirmation; do
  python -m witness_features --assets "$assets" --checkpoint "$meta_model" --dino "$dino" \
    --out "$exp/evidence" --cohort "$cohort"
done
python -m rank "$exp/evidence"
python -m revision "$exp/evidence"
python -m vlm_baselines --weights "$qwen" --assets "$assets" --out "$exp/evidence" --microbatch 4
python -m online --assets "$assets" --checkpoint "$meta_model" --out "$exp/evidence"
python -m plot_budget "$exp/evidence"
python -m cases --assets "$assets" --out "$exp/evidence"
```

在本机可用 `bash /tmp/stop-visual-witness/run.sh` 替代 `python` 复用当前 CUDA 环境。Qwen 安排在 JEPA 特征生成结束后运行。P0 与 P1 的确认输入均来自原视频，P1 对所有证据块单独前向后缓存。策略回放始终只读取其选中的块，GPU 总时间应从真实前向记录核对。
