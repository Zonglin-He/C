# 复现原生协议

以下命令从本轮目录运行。先准备上一轮的官方权重、仓库和推理依赖。[权重和环境](../reproduce.md)

```bash
round="$PWD"
assets=/tmp/stop-vw2
frames="$assets/native-prep"
weights="$assets/checkpoints"
upstream="$assets/VideoWorld/VideoWorld2"
export PYTHONPATH="$round/source:$round/../source:$round/../geometry-round2/source:$upstream:$PYTHONPATH"
export VW2_FFMPEG="$(command -v ffmpeg)"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3
python ../source/craft_files.py PaperAirplane.zip --parallel --extract "$assets/craft" --match 'PaperAirplane/paper_airplane_(supp_4|supp_complex_(8|15))\.mp4'
python ../source/craft_files.py PaperBoat.zip --parallel --extract "$assets/craft" --match 'PaperBoat/paper_boat_59\.mp4'
python -m prepare_native --keys ../evidence/index-keyframes.json --craft "$assets/craft" --upstream "$upstream" --out "$frames"
python -m audit_codes --weights "$weights" --clips "$frames/native-windows.npz" --out evidence/code-alignment-audit.json
mkdir -p "$assets/dit-runtime/checkpoints"
ln -sfnT "$weights" "$assets/dit-runtime/checkpoints/VideoWorld2_dLDM_2B"
cd "$assets/dit-runtime"
python -m native_render --weights "$weights" --upstream "$upstream" --out "$round/evidence" --scenes paper_airplane_supp_4 paper_airplane_supp_complex_8 paper_boat_59
python -m review_native --references "$frames" --renders "$round/evidence" --out "$round/evidence/review-v0" --blind-videos
```

V1 从相同工作目录调用 `native_render`，加入 `--clips "$frames/native-windows.npz" --stage V1`，`--scenes` 只选择 V0 通过的场景。V2 使用相同帧文件和上一阶段成功场景，将 `--stage V1` 改为 `--stage V2`。生成后用不同输出目录重建匿名评阅包。匿名视频和条带文件名仅带编号；条件映射在同目录的 `review-key.json`。
