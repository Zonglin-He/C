# 公开数据实验协议与复跑

CVR 和 ARC 采用公开仓库。自建装置的严格双世界结果在 [Phase 1](../phase1/results.md)。模型为 [冻结 V-JEPA 2 ViT-L 及 Wan2.1-T2V-1.3B](../phase1/reproduce.md)。期间没有更新模型权重。

## 实验设置

- **CVR** 按仓库中 103 条规则分别生成 4 个训练示例、6 道标准测试题和 6 道泛化题。数据生成种子分别为 0、2、2，遵循发布脚本。每题选奇的原始目标保持不变，随机打乱四图位置。RGB/L18 Set 基线全量跑每条规则的 12 道题，按候选剩余三图的特征散度选择。带经验版本用四个示例重加权。视频打包版本用两个示例，每个划分里取每条规则的第一道题。Wan 固定抽 24 条规则。未直接比较样本预算有差异的行。
- **ARC-AGI-1/2** 固定程序库对全部 400/120 个公开评估任务输出一份候选答案，只有所有测试网格精确匹配才算任务成功。程序候选通过示例拟合和排序，评估答案不参与生成。Best-of-4 报候选包有解的覆盖率。另将公开正确输出与三个尺寸、颜色直方图相同的编辑输出排成四选一。先按任务哈希排序，再取各 96 个符合条件的任务。Wan 取同序前 24 个。该四选一是衍生评估，答案提供方式与 ARC 的原始开放输出不同。
- **ComPhy** 以公开验证问答清单定场景，从发布的 TAR 字节区间抽取目标和四个参考视频。候选是同一段未来帧的四种顺序，帧集合不变。使用四个场景参考视频比较正确、错配、打乱和移除经验。任务衡量视频时序兼容性，公开物理问答仍单独处理。
- **ICLWorld** 用官方元数据核对任务族与规则版本，使用本地官方协议测试验证接入。互动结果依赖运行环境及动作代理。

ICLWorld 本地测试用官方仓库的 `tests`。在同一 Python 环境安装其依赖后，用 `python -m icl_audit` 传入公开 `metadata.jsonl` 路径、ICLWorld checkout 和输出目录。元数据版本为 `99cacf7147e18eb16f983f048765afc76b20f36a`。[官方数据](https://huggingface.co/datasets/Aoraku/ICLWorld)

结果的 95% CI 按 CVR 规则、ARC 任务和 ComPhy 场景分别作 8,000 次 bootstrap。不同干预按同一单位配对重采样。

## 命令

设 `PUBLIC_REPOS` 指向下载后的官方仓库父目录，仓库命名分别为 `CVR`、`ARC-AGI` 和 `ARC-AGI-2`。按照 [模型准备](../phase1/reproduce.md) 设置 `VKC_ASSETS` 和 `VKC_CACHE`。设 `PUBLIC_OUT` 为新结果目录。

```bash
export PYTHONPATH="$PWD/source:$PWD/../physical-latent-tta/source:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
mkdir -p "$PUBLIC_OUT"
python -m public_data cvr "$PUBLIC_REPOS/CVR" "$PUBLIC_OUT"
python -m public_data arc1 "$PUBLIC_REPOS/ARC-AGI" "$PUBLIC_OUT"
python -m public_data arc2 "$PUBLIC_REPOS/ARC-AGI-2" "$PUBLIC_OUT"
python -m run_public "$VKC_ASSETS" "$PUBLIC_OUT" arc1 arc2 cvr
python -m run_public "$VKC_ASSETS" "$PUBLIC_OUT" arc1 arc2 cvr --wan "$VKC_CACHE/diffusers"
python -m comphy_stage "$PUBLIC_REPOS" --ranges public-benchmarks/comphy-video-ranges.json
cp public-benchmarks/comphy-overview.json "$PUBLIC_OUT"
python -m run_comphy "$VKC_ASSETS" "$PUBLIC_REPOS" "$PUBLIC_OUT"
python -m run_comphy "$VKC_ASSETS" "$PUBLIC_REPOS" "$PUBLIC_OUT" --wan "$VKC_CACHE/diffusers"
cp public-benchmarks/reproduce.md "$PUBLIC_OUT"
python -m public_report "$PUBLIC_OUT"
```

[CVR](https://github.com/serre-lab/CVR) · [ARC-AGI-1](https://github.com/fchollet/ARC-AGI) · [ARC-AGI-2](https://github.com/arcprize/ARC-AGI-2) · [ComPhy](https://comphyreasoning.github.io/) · [ICLWorld](https://github.com/ICLWorld/ICLWorld)
