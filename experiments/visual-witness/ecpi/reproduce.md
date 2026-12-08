# ECPI 复跑

以本目录为工作路径。使用上一轮保留的 TempCloze 作者快照、源视频索引、96 个开发视频以及 V-JEPA 2.1 ViT-B/16-384 原生 predictor 和 ViT-G teacher。Meta 官方源码版本为 `204698b45b3712590f06245fbfba32d3be539812`。模型运行 PyTorch CUDA BF16。依赖 NumPy、Torch、Safetensors、Decord、Pillow 和 Matplotlib。底层数据读取和模型初始化复用旧实验。 [原模型与数据来源](../reproduce.md)

```bash
experiment="$PWD"
assets=/tmp/stop-visual-witness
checkpoint=/tmp/stop-physical.igEhzs
old="$experiment/../evidence/roster.json"
out="$experiment/evidence"
runner="$assets/run-ecpi.sh"

bash "$runner" -m ecpi_data --assets "$assets" --out "$out" --old "$old"
bash "$runner" -m ecpi --stage development --assets "$assets" --out "$out" --old "$old" --checkpoint "$checkpoint"
bash "$runner" -m ecpi_stats --stage development --out "$out"
bash "$runner" -m ecpi_cases --assets "$assets" --out "$out" --old "$old"
bash "$runner" -m ecpi --stage confirmation --assets "$assets" --out "$out" --old "$old" --checkpoint "$checkpoint"
bash "$runner" -m ecpi_stats --stage confirmation --out "$out"
bash "$runner" -m ecpi_plot "$out"
```

重新配置环境时，可令 `PYTHONPATH` 包含当前 `source`、`../source`、`../../visual-relation-pilots/source`，以该 CUDA Python 替换 runner。下载阶段先验证归档成员 CRC 或发布文件 LFS SHA-256，再核对落盘 SHA-256。正式候选区间、取样帧索引、每个候选的分数、残差和计时都保存在 `evidence`。
