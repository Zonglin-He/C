# WM Round 9 复跑

沿用 [Round 7 环境](../round7/reproduce.md) 和 [Round 8 CoPhy 轨迹](../round8/results.md)。本轮使用 V-JEPA 2-L、RTX 5090、OpenCV、PyTorch、NumPy、SciPy 和 scikit-learn。VIS 指向上一轮的 Physion++ 缓存目录，DATA 指向本轮的空缓存目录，REPO 和 COPHY 指向各自的官方代码 checkout，LARGE 指向冻结权重。把这五个路径导出到环境后从本实验目录运行。

```bash
export PYTHONPATH="$PWD/source:$PYTHONPATH"

python - <<'PY'
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json, os
import round7_cophy_assets as base
root=Path(os.environ['DATA'])/'cophy'
(root/'shards').mkdir(parents=True,exist_ok=True)
base.FILES=base.FILES|{'ab/bboxes.npy','cd/bboxes.npy'}
jobs=json.loads(Path('round9/cophy-ranges.json').read_text())
with ThreadPoolExecutor(18) as pool:
    list(pool.map(lambda j: base.extract(root,j['family'],j['offset'],j['length']),jobs))
PY

python source/round9_residual.py --dev round8/cophy-dev.jsonl \
  --confirm round8/cophy-confirm-final.jsonl --output round9/cophy-residual.json
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python source/round9_readout.py \
  --root "$DATA/cophy" --repo "$REPO" --cophy "$COPHY" --checkpoint "$LARGE" \
  --previous round8 --output round9/cophy-readout.json
OPENBLAS_NUM_THREADS=2 python source/round9_probe_stats.py \
  --rows round9/cophy-readout.jsonl --output round9/cophy-readout-paired.json

python source/round9_events.py --root "$VIS" --repo "$REPO" --checkpoint "$LARGE" \
  --cache "$DATA/physion-features" --batch 4
OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python source/round9_event_score.py \
  --cache "$DATA/physion-features" --output round9/physion-events.json
python source/round9_event_profile.py --root "$VIS" --repo "$REPO" --checkpoint "$LARGE" \
  --output round9/physion-profile.json
python source/round9_report.py round9
```

VIS 中需要已校验的公开 readout 和正式测试视频以及对应 PKL。取 PKL 的命令见 [Round 8 复跑](../round8/reproduce.md)。训练、开发和确认 CoPhy ID 在 cophy-readout.json。逐样本文件保存完整误差或分数，便于核对样本与比较结果。
