# WM Round 8 复跑

从本实验目录运行，沿用 [Round 7 环境和数据准备](../round7/reproduce.md)。在该环境安装 scikit-learn，保留 Round 7 两套 V-JEPA 冻结视觉特征缓存。当前运行的 DATA 为 /tmp/stop-wm7。以下假定 LARGE、REPO 和 COPHY 已分别指向官方模型权重、模型代码、CoPhy 官方代码。

```bash
export PYTHONPATH="$PWD/source:$PYTHONPATH"

# Stage additional CoPhy archive slices. The exact byte offsets are archived.
python - <<'PY'
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,os
from round7_cophy_assets import extract
root=Path(os.environ["DATA"])/"cophy-data"
jobs=json.loads(Path("round8/cophy-ranges.json").read_text())
(root/"shards").mkdir(parents=True,exist_ok=True)
with ThreadPoolExecutor(20) as executor:
    list(executor.map(lambda row:extract(root,row["family"],row["offset"],row["length"]),jobs))
PY

python - <<'PY'
from pathlib import Path
import json,os
from round7_assets import get_index,save_members
root=Path(os.environ["DATA"])/"physionpp"
test=json.loads((root/"manifest.json").read_text())["test"]
keys=[row["video"].replace("_img.mp4",".pkl") for row in test]
save_members(get_index(root,"test"),keys,root/"download",32)
PY

co() {
  python source/round8_cophy.py --root "$DATA/cophy-data" --cophy "$COPHY" \
    --repo "$REPO" --checkpoint "$LARGE" --previous round7 "$@"
}

co --split dev --output round8/cophy-dev.json
python source/round8_analysis.py --rows round8/cophy-dev.jsonl \
  --output round8/cophy-dev-analysis.json --lock-out round8/lock-v2.json
co --split confirm --lock round8/lock-v2.json --max-confirm 100 \
  --output round8/cophy-confirm-final.json
python source/round8_analysis.py --rows round8/cophy-confirm-final.jsonl \
  --lock-in round8/lock-v2.json --output round8/cophy-confirm-final-analysis.json
python source/round8_profile.py --root "$DATA/cophy-data" --repo "$REPO" --checkpoint "$LARGE" \
  --confirm round8/cophy-confirm-final.json --lock round8/lock-v2.json --output round8/cophy-profile.json

python source/round8_reliability.py --rows round8/cophy-dev.jsonl --output round8/reliability-lock.json
co --split confirm --max-confirm 50 --lock round8/reliability-lock.json \
  --exclude-run round8/cophy-confirm-final.json --exclude-run round8/cophy-confirm.json \
  --output round8/cophy-reliability-fresh.json
python source/round8_reliability.py --rows round8/cophy-reliability-fresh.jsonl \
  --lock round8/reliability-lock.json --output round8/reliability-results.json

python source/round8_physion.py --root "$DATA/physionpp" --original round7/physion-ocp-vjepa2.json \
  --cache "$DATA/round8-state-cache" --output round8/physion-diagnosis.json
python source/round8_precision.py --root "$DATA/cophy-data" --repo "$REPO" --checkpoint "$LARGE" \
  --previous round7 --diagnostics round8 --output round8/cophy-precision-audit.json
python source/round8_precision.py --canonical-confirm --root "$DATA/cophy-data" --repo "$REPO" \
  --checkpoint "$LARGE" --previous round7 --diagnostics round8 --output round8/cophy-canonical-confirm.json
python source/round8_plot.py round8/cophy-confirm-final-analysis.json round8/cophy-horizons.png
python source/round8_report.py round8
```

cophy-confirm.json 记录追加 BallsCF 区间入库前的小批确认，只在可靠性新测阶段用于排除看过的 ID。cophy-confirm-final.json 保存两组各 100 个主要确认 ID。开发集和新测 JSONL 包含原始预测坐标、教师读出和离线真值诊断。source.sha256 固定本轮代码。
