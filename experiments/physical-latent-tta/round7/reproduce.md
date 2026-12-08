# WM Round 7 复跑

## 环境与版本

- 官方 CoPhy splits 来自 [CoPhy](https://github.com/fabienbaradel/cophy)，commit `170fe463c9e80ddf0978110438a710cabb4997e2`。
- 两套冻结主干及原生预测器来自 [V-JEPA 2](https://github.com/facebookresearch/vjepa2)，commit `204698b45b3712590f06245fbfba32d3be539812`。使用 ViT-L 256 和 V-JEPA 2.1 ViT-B 检查点，主干提取为第 18 层和第 9 层。2.1 的 384 检查点按前几轮流水线在 256 输入上运行。
- GPU 为 RTX 5090。Python 依赖包含 PyTorch、NumPy、OpenCV、SciPy、timm 和 PyBullet。两项官方归档采用公开下载地址，未在结果文件夹重复存储视频。

## 数据和命令

以下从 `physical-latent-tta` 目录执行。先设置 `DATA` 为缓存目录，`COPHY` 为官方 CoPhy git checkout，`REPO` 为 V-JEPA checkout，`LARGE` 和 `BASE21` 为两份官方权重的本地路径。运行环境沿用已安装的 CUDA PyTorch。

```bash
export PYTHONPATH="$PWD/source:${PYTHONPATH:-}"

python source/round7_assets.py "$DATA/physionpp"
python source/round7_physion_assets.py "$DATA/physionpp"

python source/round7_physion.py --root "$DATA/physionpp" --repo "$REPO" \
  --checkpoint "$LARGE" --variant large --output "$DATA/physionpp/large"
python source/round7_physion.py --root "$DATA/physionpp" --repo "$REPO" \
  --checkpoint "$BASE21" --variant base21 --confirm-only --output "$DATA/physionpp/base21"

for pair in 'large vjepa2' 'base21 vjepa21'; do
  read -r variant name <<< "$pair"
  python source/round7_score.py --cache "$DATA/physionpp/$variant" \
    --output "round7/physion-ocp-$name.json"
  python source/round7_score.py --cache "$DATA/physionpp/$variant" \
    --output "round7/physion-ocp-$name-balanced.json" --balanced
done

python source/round7_candidates.py --dataset physion --root "$DATA/physionpp" \
  --repo "$REPO" --checkpoint "$LARGE" --output round7/physion-candidates-vjepa2.json

python source/round7_cophy_assets.py "$DATA/cophy" --shards 36 --mib 4
python source/round7_cophy.py --root "$DATA/cophy" --cophy "$COPHY" --repo "$REPO" \
  --checkpoint "$LARGE" --output round7/cophy-ab-c-to-d-vjepa2.json
python source/round7_replay.py --root "$DATA/cophy" --cophy "$COPHY" --repo "$REPO" \
  --checkpoint "$LARGE" --output round7/cophy-pybullet-fixture-vjepa2.json \
  --balls-mass-only --count 24

python source/round7_cophy_assets.py "$DATA/cophy" --shards 36 --mib 4 --phase .5
python source/round7_candidates.py --dataset cophy --root "$DATA/cophy" --cophy "$COPHY" \
  --repo "$REPO" --checkpoint "$LARGE" --output round7/cophy-candidates-vjepa2.json

python source/round7_cophy.py --root "$DATA/cophy" --cophy "$COPHY" --repo "$REPO" \
  --checkpoint "$LARGE" --reference round7/cophy-ab-c-to-d-vjepa2.json \
  --output round7/cophy-confirm-vjepa2.json
python source/round7_cophy.py --root "$DATA/cophy" --cophy "$COPHY" --repo "$REPO" \
  --checkpoint "$BASE21" --variant base21 --reference round7/cophy-ab-c-to-d-vjepa2.json \
  --output round7/cophy-confirm-vjepa21.json

python source/round7_replay.py --root "$DATA/cophy" --cophy "$COPHY" --repo "$REPO" \
  --checkpoint "$LARGE" --output round7/cophy-pybullet-balls-friction-vjepa2.json \
  --families balls2 --count 24
```

原始 BallsCF 回放是在追加区间仍在传输时抽取几何。完全复现该批几何时，添加 `--fixtures round7/cophy-pybullet-balls-friction-vjepa2.jsonl` 并另设输出路径。所有 CoPhy 公开轨迹实验的训练和测试 ID 均记录在汇总 JSON。Physion++ 的确定性分组和文件清单见 [manifest](physion-manifest.json)。CoPhy 区间见 [ranges](cophy-ranges.json)。
