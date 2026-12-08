# Prior–Experience Separation 复跑

在本实验目录使用 [Phase 1 环境](../phase1/reproduce.md) 及 [公开数据缓存](../public-benchmarks/reproduce.md)。新增 PyBullet。确认轮次复用 Wan 和 V-JEPA 已冻结权重。CoPhy 提交及生成记录写在物理名单中。

设置 `VKC_ASSETS` 为 V-JEPA 资产目录，`VKC_WAN` 为转换后的 Wan 权重目录，`VKC_COMPHY` 为含已下载 ComPhy 验证场景的缓存目录，`VKC_COPHY_REPO` 为官方 CoPhy 路径。用本目录作为 `VKC_ROOT`，用新目录作为 `VKC_PRIOR_OUT`。

```bash
export PYTHONPATH="$VKC_ROOT/source:$VKC_ROOT/../physical-latent-tta/source:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
mkdir -p "$VKC_PRIOR_OUT"
python -m prior_arc "$VKC_ROOT/public-benchmarks" "$VKC_PRIOR_OUT"
python -m prior_physics "$VKC_PRIOR_OUT" --repo "$VKC_COPHY_REPO" --workers 8

for model in jepa wan; do
  python -m prior_arc "$VKC_ROOT/public-benchmarks" "$VKC_PRIOR_OUT" \
    --model "$model" --assets "$VKC_ASSETS" --weights "$VKC_WAN"
  python -m prior_physics "$VKC_PRIOR_OUT" \
    --model "$model" --assets "$VKC_ASSETS" --weights "$VKC_WAN"
  python -m prior_legacy "$VKC_ROOT" "$VKC_PRIOR_OUT" \
    --model "$model" --assets "$VKC_ASSETS" --weights "$VKC_WAN" --comphy "$VKC_COMPHY"
done
python -m prior_stats "$VKC_PRIOR_OUT"
```

由 `python -m prior_report prior-experience` 在项目目录下重建报告。若在另一目录复跑，可将新输出放在本项目下，以使报告找到相邻的 `phase1`。统计不读取候选之外的模型输入。原始 Phase 1 和公开评估结果保留在相邻目录。

等长无关参考和单独的无关对照使用固定但不同的供体，物理场景从独立固定种子确定候选位置和示范顺序。记录的提名轨迹颜色、姿态和质量用于复跑与真值审计，推理只读合成的视频像素。

每个物理环境的 NPZ 键为 `<id>_c`、`<id>_ab` 和 `<id>_d`。它们分别包含一张共享查询帧、两个世界各两段八帧示范，以及两条八帧候选轨迹，均为 RGB。每条轨迹按官方模拟步的顺序采样。
