# WM Round 10 复跑

从物理实验目录运行。沿用 [Round 7](../round7/reproduce.md) 的官方 CoPhy checkout 及 V-JEPA 2-L 环境和权重。主干使用第 18 层及最终层，具体代码提交和 GPU 记录在两个 summary 的 evidence 字段。依赖 CUDA PyTorch、NumPy、OpenCV、SciPy、scikit-learn 和 timm。

设定以下环境变量。

- `RUN10_CACHE` 为本轮缓存目录，`RUN10_OUTPUT` 为新建的结果目录，主实验和顺序补充共用。
- `RUN10_COPHY` 为官方 CoPhy 仓库，`RUN10_VJEPA` 为 V-JEPA 2 checkout，`RUN10_WEIGHT` 为官方 V-JEPA 2-L 权重。
- `RUN08_COPHY_DATA`、`RUN09_COPHY_DATA` 分别为 Round 8 的 `cophy-data` 和 Round 9 的 `cophy` 视频缓存，按 [Round 8](../round8/reproduce.md)、[Round 9](../round9/reproduce.md) 的区间下载步骤复建。使用额外已缓存的分片时请核对训练、开发和确认 ID。
- 本次 CoPhy 提交为 `170fe463c9e80ddf0978110438a710cabb4997e2`。`large.sparse.pt` 的 SHA-256 为 `8a662219a4f9e6d79865574ef202c74aeadb7c81c0e1cd985ec6ea9ae0077d01`。

```bash
export PYTHONPATH="$PWD/source:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
mkdir -p "$RUN10_OUTPUT"

python - <<'PY'
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
from functools import partial
from round10_assets import run

cache = Path(os.environ['RUN10_CACHE'])
inputs = {
    'cophy': 'cophy-ranges.json',
    'cophy-balls-extra': 'cophy-balls-extra-ranges.json',
    'cophy-order': 'cophy-order-ranges.json',
}
for subdir, filename in inputs.items():
    root = cache / subdir
    (root / 'ranges').mkdir(parents=True, exist_ok=True)
    rows = json.loads((Path('round10') / filename).read_text())
    jobs = [(row['family'], row['offset'], row['length']) for row in rows]
    with ThreadPoolExecutor(20) as pool:
        list(pool.map(partial(run, root), jobs))
PY

generate=(python -m round10_generate --repo "$RUN10_VJEPA" --checkpoint "$RUN10_WEIGHT"
          --cophy "$RUN10_COPHY" --round8 round8 --round9 round9)
primary=("$RUN10_CACHE/cophy" "$RUN09_COPHY_DATA" "$RUN08_COPHY_DATA")

"${generate[@]}" --output "$RUN10_CACHE/blind" --data "${primary[@]}"
cp "$RUN10_CACHE/blind/manifest.json" "$RUN10_OUTPUT/initial-roster.json"
"${generate[@]}" --output "$RUN10_CACHE/blind" --families balls2 --confirm 80 \
  --reference "$RUN10_OUTPUT/initial-roster.json" \
  --data "${primary[@]}" "$RUN10_CACHE/cophy-balls-extra"
python -m round10_evaluate --inputs "$RUN10_CACHE/blind" --output "$RUN10_OUTPUT"

"${generate[@]}" --output "$RUN10_CACHE/order" --families balls4 --dev 48 --confirm 80 \
  --stride 2 --data "$RUN10_CACHE/cophy-order"
python -m round10_evaluate --inputs "$RUN10_CACHE/order" --output "$RUN10_OUTPUT/order"
python -m round10_report "$RUN10_OUTPUT"
```

初始 BallsCF-2 确认集从缓存分片抽取 30 条。追加分片将确认集扩至 80 条，最初的 30 条保留。追加集沿用原训练、开发、相机名单和相同的拟合规则。错配经验按最终确认名单重新配对。各次运行的实际路由见 [初始名单](initial-roster.json)、[最终名单和结果](summary.json)及[四球名单和结果](order/summary.json)。

原始协议见 [protocol.json](protocol.json)。四球补充按两帧一步预测到第 24 个原始帧。交互首次身份变化和严格逆序均独立汇报，主实验的门槛仍以原始三个场景为准。各组的验证权重、确认选择和逐样本评估存于各自目录。
