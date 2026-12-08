# WM Round 7 · 公开物理基准迁移

**CollisionCF 支持一个局部结论，Physion++ 未显示稳定的经验收益。** CollisionCF 的 R4 有初筛和独立复验，最强的经典 RGB 跟踪基线误差仍然更低。Physion++ 的 576 个正式 RGB 视频上，R5 与原生预测器的准确率差为 +0.00 [-2.08, +1.91] 个百分点。两套主干均冻结，未使用 TTT。

## 一、数据与评估协议

- **Physion++ 接触预测**采用官方 mass、bounciness、friction 标签与预测帧。每种属性 192 个视频，两个物理世界为一组，共 288 组。每种属性按组划为各 48 组筛查和复验。读出独立使用官方 readout 归档中按路径哈希确定的 288 个视频，按场景配置划分拟合和校准。每个正式试次只输入官方截止前的 RGB。每个视频采 8 帧早期经验与 8 帧晚期观察。这里的无经验条件省略早期窗口。原生 Predictor 只输入晚期 4 帧并推演 4 帧。R4 和 R5 只在可见窗口上计算关系特征。所有读出均为独立拟合的线性岭回归。原论文有其他动态模型与读出流程，本轮采用自己固定的冻结读出。 [Physion++ 项目](https://dingmyu.github.io/physion_v2/) · [论文和补充材料](https://papers.neurips.cc/paper_files/paper/2023/hash/d3e8011c912e651ab2a76e7935a1e464-Abstract-Datasets_and_Benchmarks.html)

- **CoPhy 公开轨迹评估**用 224 版官方 BallsCF-2、CollisionCF-normal split 与归档 RGB。每种场景使用 144 条官方训练 split 的 AB 拟合位置读出。测试模型只读 AB RGB 与 C 的第一帧。D 的发布坐标仅用于评估。指标为 D 的第 2、4、6、8、10、12 帧，先按试次计算活动物体的 3D 坐标 RMSE，再按试次取均值。重复 C 作为原生预测器的起始上下文，RGB 跟踪用颜色轨迹和 AB 位移。归档按字节区间取样，试次有限，数值对应本轮预测步长和评估子集。 [CoPhy 项目](https://cophy.projet.liris.cnrs.fr/) · [官方代码与 splits](https://github.com/fabienbaradel/cophy) · [224 版归档](https://zenodo.org/records/3674790)

- **候选选择**把 D 放入候选评分，正式接触读出和 CoPhy 公开轨迹预测使用独立数据入口。PyBullet 诊断只取发布的初始位姿速度，重新渲染两个世界的 AB 和 D。先核对物理状态，再核对两份 C 的 RGB 逐像素相等。该诊断的轨迹和材质来自下述近似回放。 [CoPhy 官方生成代码](https://github.com/fabienbaradel/cophy/tree/master/data_generation)

- 所有区间为 4,000 次配对 bootstrap 的 95% 区间。Physion++ 与候选实验按成对场景重采样，CoPhy 公共轨迹实验按官方试次重采样。多项次要对照同时报告，区间未做多重比较校正。

## 二、Physion++ 正式接触预测

表中为准确率。平衡版是单独的敏感性实验，在独立 readout 上做类别加权，并对 query、R4、R5 特征块单独定标。方法名与汇总 JSON 一致。正确、错配与打乱条件共用对应的相同读出参数。错配取配对世界的早期窗口，打乱只重排本视频早期帧。

| 方法 | V-JEPA 2-L 全部 | V-JEPA 2-L 复验 | V-JEPA 2.1-B 复验 | 2-L 平衡复验 | 2.1-B 平衡复验 |
| --- | --- | --- | --- | --- | --- |
| fusion | 50.69% | 50.69% | 49.65% | 50.00% | 50.69% |
| latent_flat_context | 50.00% | 51.04% | 50.35% | 52.78% | 51.04% |
| latent_flat_context_wrong | 49.83% | 50.69% | 49.65% | 50.00% | 48.26% |
| latent_query | 50.87% | 51.04% | 49.31% | 51.74% | 49.31% |
| latent_r4_knn | 50.69% | 50.35% | 49.31% | 50.35% | 49.65% |
| latent_r4_knn_k4 | 49.65% | 50.69% | 49.31% | 50.00% | 50.35% |
| latent_r4_knn_k6 | 50.17% | 50.69% | 50.00% | 50.00% | 51.04% |
| latent_r4_knn_shuffled | 50.35% | 50.35% | 50.00% | 50.35% | 50.69% |
| latent_r4_knn_wrong | 49.83% | 50.00% | 49.65% | 50.69% | 48.26% |
| latent_r4_local | 50.52% | 50.35% | 50.00% | 51.04% | 48.61% |
| latent_r4_local_k4 | 50.35% | 51.04% | 50.00% | 51.39% | 51.39% |
| latent_r4_local_k6 | 50.35% | 50.35% | 50.00% | 51.39% | 48.61% |
| latent_r4_local_shuffled | 50.52% | 50.69% | 49.65% | 52.08% | 49.31% |
| latent_r4_local_wrong | 51.04% | 51.39% | 50.00% | 49.65% | 49.65% |
| latent_r4_r5 | 50.52% | 50.35% | 50.00% | 49.31% | 51.04% |
| latent_r4_r5_shuffled | 50.52% | 50.69% | 49.31% | 47.92% | 49.65% |
| latent_r4_r5_wrong | 51.04% | 51.39% | 49.31% | 50.00% | 49.31% |
| latent_r5 | 50.87% | 51.04% | 49.65% | 47.22% | 50.69% |
| latent_r5_query | 50.87% | 51.04% | 49.65% | 48.61% | 50.35% |
| latent_r5_shuffled | 50.87% | 51.04% | 49.65% | 49.31% | 47.22% |
| latent_r5_wrong | 50.87% | 51.04% | 49.65% | 51.04% | 50.35% |
| native | 50.87% | 51.39% | 50.35% | 50.00% | 51.74% |
| rgb_flat_context | 50.00% | 50.00% | 50.00% | 50.00% | 50.00% |
| rgb_flat_context_wrong | 50.00% | 50.00% | 50.00% | 50.00% | 50.00% |
| rgb_query | 50.17% | 50.35% | 50.35% | 50.35% | 50.35% |
| rgb_r4_knn | 48.96% | 48.96% | 48.96% | 47.92% | 47.92% |
| rgb_r4_knn_k4 | 49.48% | 49.31% | 49.31% | 48.61% | 48.61% |
| rgb_r4_knn_k6 | 49.65% | 49.65% | 49.65% | 48.26% | 48.26% |
| rgb_r4_knn_shuffled | 49.83% | 50.35% | 50.35% | 50.00% | 50.00% |
| rgb_r4_knn_wrong | 50.35% | 50.35% | 50.35% | 52.43% | 52.43% |
| rgb_r4_local | 50.00% | 50.35% | 50.35% | 48.61% | 48.61% |
| rgb_r4_local_k4 | 49.65% | 50.35% | 50.35% | 50.35% | 50.35% |
| rgb_r4_local_k6 | 50.17% | 50.35% | 50.35% | 50.00% | 50.00% |
| rgb_r4_local_shuffled | 50.00% | 50.00% | 50.00% | 50.35% | 50.35% |
| rgb_r4_local_wrong | 50.17% | 50.35% | 50.35% | 49.65% | 49.65% |
| rgb_r4_r5 | 49.83% | 50.00% | 50.00% | 48.61% | 48.61% |
| rgb_r4_r5_shuffled | 50.17% | 50.35% | 50.35% | 49.65% | 49.65% |
| rgb_r4_r5_wrong | 50.17% | 50.35% | 50.35% | 50.69% | 50.69% |
| rgb_r5 | 49.83% | 50.35% | 50.35% | 48.96% | 48.96% |
| rgb_r5_query | 50.00% | 50.35% | 50.35% | 51.39% | 51.39% |
| rgb_r5_shuffled | 50.00% | 50.35% | 50.35% | 48.96% | 48.96% |
| rgb_r5_wrong | 49.83% | 50.35% | 50.35% | 53.47% | 53.47% |
| tracker_context | 50.69% | 50.69% | 50.69% | 52.43% | 52.43% |
| tracker_context_shuffled | 50.52% | 50.00% | 50.00% | 50.35% | 50.35% |
| tracker_context_wrong | 49.13% | 48.61% | 48.61% | 50.35% | 50.35% |
| tracker_query | 50.00% | 50.00% | 50.00% | 49.31% | 49.31% |

全量 V-JEPA 2-L 各属性的准确率与 AUROC。

| 方法 | 质量 | 弹性 | 摩擦 |
| --- | --- | --- | --- |
| native | 51.56% / 0.506 | 49.48% / 0.501 | 51.56% / 0.524 |
| latent_query | 51.04% / 0.502 | 50.00% / 0.500 | 51.56% / 0.508 |
| latent_flat_context | 50.00% / 0.513 | 48.96% / 0.503 | 51.04% / 0.504 |
| latent_r4_local | 50.52% / 0.500 | 50.00% / 0.500 | 51.04% / 0.508 |
| latent_r4_knn | 52.08% / 0.517 | 50.00% / 0.509 | 50.00% / 0.498 |
| latent_r5 | 51.04% / 0.502 | 50.00% / 0.500 | 51.56% / 0.509 |
| latent_r4_r5 | 50.52% / 0.500 | 50.00% / 0.500 | 51.04% / 0.508 |
| latent_r5_wrong | 51.04% / 0.502 | 50.00% / 0.500 | 51.56% / 0.509 |
| latent_r5_shuffled | 51.04% / 0.502 | 50.00% / 0.500 | 51.56% / 0.509 |
| rgb_r5 | 50.00% / 0.500 | 50.00% / 0.500 | 49.48% / 0.496 |
| tracker_context | 51.56% / 0.525 | 51.56% / 0.490 | 48.96% / 0.509 |
| fusion | 51.04% / 0.508 | 49.48% / 0.500 | 51.56% / 0.509 |

正式复验比较。数值为准确率差的百分点和成对区间。

| 比较 | V-JEPA 2-L 复验 | V-JEPA 2.1-B 复验 | 2-L 平衡复验 | 2.1-B 平衡复验 |
| --- | --- | --- | --- | --- |
| latent_r5 vs native | -0.35 [-3.47, +2.78] | -0.69 [-2.43, +1.04] | -2.78 [-6.60, +1.04] | -1.04 [-4.86, +2.78] |
| latent_r5 vs latent_r5_query | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.39 [-5.21, +2.43] | +0.35 [-3.47, +4.17] |
| latent_r5 vs latent_flat_context | +0.00 [-1.74, +1.74] | -0.69 [-1.74, +0.00] | -5.56 [-9.03, -2.08] | -0.35 [-4.17, +3.12] |
| latent_r5 vs rgb_r5 | +0.69 [-1.39, +2.78] | -0.69 [-1.74, +0.00] | -1.74 [-6.60, +3.12] | +1.74 [-2.78, +6.60] |
| latent_r5 vs latent_r5_wrong | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -3.82 [-7.29, -0.35] | +0.35 [-4.17, +4.86] |
| latent_r5 vs latent_r5_shuffled | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -2.08 [-5.90, +1.74] | +3.47 [-0.35, +7.29] |
| latent_r4_local vs latent_query | -0.69 [-1.74, +0.00] | +0.69 [+0.00, +1.74] | -0.69 [-3.12, +1.74] | -0.69 [-2.78, +1.39] |
| latent_r4_knn vs latent_r4_knn_wrong | +0.35 [-1.04, +1.74] | -0.35 [-1.04, +0.00] | -0.35 [-3.82, +3.12] | +1.39 [-1.39, +4.51] |
| latent_r4_knn vs latent_r4_knn_shuffled | +0.00 [-1.04, +1.04] | -0.69 [-1.74, +0.00] | +0.00 [-1.74, +1.74] | -1.04 [-2.78, +0.69] |
| latent_r4_r5 vs latent_r4_local | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | -1.74 [-4.86, +1.39] | +2.43 [-1.39, +6.60] |
| fusion vs native | -0.69 [-3.48, +2.43] | -0.69 [-2.43, +1.04] | +0.00 [+0.00, +0.00] | -1.04 [-2.78, +0.35] |
| fusion vs latent_r5 | -0.35 [-2.78, +2.08] | +0.00 [+0.00, +0.00] | +2.78 [-1.04, +6.60] | +0.00 [-3.47, +3.82] |

原生 Predictor 与 R5 互补性。Oracle union 只描述已知逐试次真值时的上限。固定融合系数按属性在独立校准集选择，每个属性一组系数，测试前固定。

| 试次口径 | 两者都对 | 仅 Predictor 对 | 仅 R5 对 | 两者都错 | Oracle union | 错误 Jaccard | 固定融合 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V-JEPA 2-L 全部 | 39.06% | 11.81% | 11.81% | 37.33% | 62.67% | 61.25% | 50.69% |
| V-JEPA 2-L 复验 | 39.24% | 12.15% | 11.81% | 36.81% | 63.19% | 60.57% | 50.69% |
| V-JEPA 2.1-B 复验 | 44.79% | 5.56% | 4.86% | 44.79% | 55.21% | 81.13% | 49.65% |
| 2-L 平衡复验 | 33.33% | 16.67% | 13.89% | 36.11% | 63.89% | 54.17% | 50.00% |
| 2.1-B 平衡复验 | 36.46% | 15.28% | 14.24% | 34.03% | 65.97% | 53.55% | 50.69% |

读出拟合、校准与原生 Predictor 的融合权重。

| 读出 | 属性 | 拟合 N / 正例 | 校准 N / 正例 | 原生权重 |
| --- | --- | --- | --- | --- |
| V-JEPA 2-L 全部 | 弹性 | 55 / 26 | 17 / 3 | 0.75 |
| V-JEPA 2-L 全部 | 摩擦 | 85 / 40 | 23 / 9 | 0.0 |
| V-JEPA 2-L 全部 | 质量 | 89 / 51 | 19 / 7 | 0.75 |
| V-JEPA 2.1-B 复验 | 弹性 | 55 / 26 | 17 / 3 | 0.0 |
| V-JEPA 2.1-B 复验 | 摩擦 | 85 / 40 | 23 / 9 | 0.5 |
| V-JEPA 2.1-B 复验 | 质量 | 89 / 51 | 19 / 7 | 0.0 |
| 2-L 平衡复验 | 弹性 | 55 / 26 | 17 / 3 | 1.0 |
| 2-L 平衡复验 | 摩擦 | 85 / 40 | 23 / 9 | 1.0 |
| 2-L 平衡复验 | 质量 | 89 / 51 | 19 / 7 | 1.0 |
| 2.1-B 平衡复验 | 弹性 | 55 / 26 | 17 / 3 | 0.25 |
| 2.1-B 平衡复验 | 摩擦 | 85 / 40 | 23 / 9 | 1.0 |
| 2.1-B 平衡复验 | 质量 | 89 / 51 | 19 / 7 | 1.0 |

## 三、CoPhy 公开轨迹预测

下表为试次平均 3D 坐标 RMSE，越低越好。同一轮两套读出均按官方训练/测试 ID 严格分开。复验追加归档字节区间，剔除首批出现过的所有测试 ID，沿用首批训练 ID。R4 经验来自原 AB，错配来自另一个官测场景，顺序打乱保留相同画面。经验量实验在同一 AB 时间范围内抽取 4、8 或 16 个帧位，因此采样间隔随预算变化。

### CollisionCF-normal

| 方法 | 首批 V-JEPA 2-L · 144 | 复验 V-JEPA 2-L · 144 | 复验 V-JEPA 2.1-B · 144 |
| --- | --- | --- | --- |
| latent_persist | 1.1855 | 1.2510 | 1.2341 |
| latent_r4_knn_correct | 1.0529 | 1.1066 | 1.1282 |
| latent_r4_knn_shuffled | 1.1626 | 1.2105 | 1.2034 |
| latent_r4_knn_wrong | 1.1271 | 1.1755 | 1.1835 |
| latent_r4_local_correct | 1.0695 | 1.1176 | 1.1581 |
| latent_r4_local_k4 | 1.3922 | 1.4830 | 1.4285 |
| latent_r4_local_k8 | 1.1081 | 1.1659 | 1.2154 |
| latent_r4_local_shuffled | 1.2465 | 1.3202 | 1.2910 |
| latent_r4_local_wrong | 1.0949 | 1.1313 | 1.1589 |
| native | 1.1509 | 1.1946 | 1.1943 |
| rgb_persist | 1.1371 | 1.1967 | 1.1967 |
| rgb_r4_knn_correct | 1.0742 | 1.1293 | 1.1293 |
| rgb_r4_knn_shuffled | 1.1358 | 1.1883 | 1.1883 |
| rgb_r4_knn_wrong | 1.1514 | 1.2045 | 1.2045 |
| rgb_r4_local_correct | 1.1310 | 1.1765 | 1.1765 |
| rgb_r4_local_k4 | 1.3564 | 1.4358 | 1.4358 |
| rgb_r4_local_k8 | 1.1521 | 1.2028 | 1.2028 |
| rgb_r4_local_shuffled | 1.1690 | 1.2233 | 1.2233 |
| rgb_r4_local_wrong | 1.1362 | 1.1754 | 1.1754 |
| tracker_correct | 0.7939 | 0.8365 | 0.8365 |
| tracker_persist | 1.7713 | 1.8394 | 1.8394 |
| tracker_shuffled | 1.3757 | 1.4279 | 1.4279 |
| tracker_wrong | 1.5850 | 1.6346 | 1.6346 |

| 成对差值，负值有利于 R4 | 首批 V-JEPA 2-L · 144 | 复验 V-JEPA 2-L · 144 | 复验 V-JEPA 2.1-B · 144 |
| --- | --- | --- | --- |
| latent_r4_local_correct minus latent_persist | -0.1160 [-0.1367, -0.0960] | -0.1333 [-0.1552, -0.1118] | -0.0759 [-0.0965, -0.0561] |
| latent_r4_local_correct minus native | -0.0814 [-0.1042, -0.0584] | -0.0770 [-0.1021, -0.0497] | -0.0362 [-0.0550, -0.0180] |
| latent_r4_local_correct minus latent_r4_local_wrong | -0.0255 [-0.0433, -0.0074] | -0.0137 [-0.0332, 0.0063] | -0.0007 [-0.0228, 0.0205] |
| latent_r4_local_correct minus latent_r4_local_shuffled | -0.1771 [-0.2066, -0.1488] | -0.2026 [-0.2321, -0.1729] | -0.1328 [-0.1582, -0.1067] |
| latent_r4_local_correct minus rgb_r4_local_correct | -0.0615 [-0.0841, -0.0395] | -0.0589 [-0.0819, -0.0366] | -0.0184 [-0.0389, 0.0010] |
| latent_r4_knn_correct minus latent_persist | -0.1326 [-0.1555, -0.1110] | -0.1443 [-0.1677, -0.1204] | -0.1059 [-0.1223, -0.0888] |
| latent_r4_knn_correct minus latent_r4_knn_wrong | -0.0743 [-0.0914, -0.0588] | -0.0688 [-0.0849, -0.0536] | -0.0553 [-0.0675, -0.0439] |
| latent_r4_knn_correct minus latent_r4_knn_shuffled | -0.1098 [-0.1229, -0.0975] | -0.1039 [-0.1166, -0.0916] | -0.0752 [-0.0850, -0.0655] |

逐试次保存全部时间步的汇总 RMSE 和期末 RMSE。训练、测试 ID 和两者的区间见原始文件。

### BallsCF-2

| 方法 | 首批 V-JEPA 2-L · 103 | 复验 V-JEPA 2-L · 106 | 复验 V-JEPA 2.1-B · 106 |
| --- | --- | --- | --- |
| latent_persist | 1.8956 | 1.9079 | 1.9284 |
| latent_r4_knn_correct | 1.8890 | 1.9124 | 1.9279 |
| latent_r4_knn_shuffled | 1.9018 | 1.9136 | 1.9266 |
| latent_r4_knn_wrong | 1.9754 | 1.9632 | 1.9605 |
| latent_r4_local_correct | 1.9042 | 1.9235 | 1.9435 |
| latent_r4_local_k4 | 2.1102 | 2.1675 | 2.0901 |
| latent_r4_local_k8 | 1.9538 | 1.9790 | 1.9734 |
| latent_r4_local_shuffled | 1.8941 | 1.8960 | 1.9237 |
| latent_r4_local_wrong | 1.9039 | 1.9120 | 1.9300 |
| native | 1.8868 | 1.9021 | 1.9491 |
| rgb_persist | 1.9036 | 1.9139 | 1.9139 |
| rgb_r4_knn_correct | 1.9065 | 1.9239 | 1.9239 |
| rgb_r4_knn_shuffled | 1.9118 | 1.9181 | 1.9181 |
| rgb_r4_knn_wrong | 1.9692 | 1.9592 | 1.9592 |
| rgb_r4_local_correct | 1.9018 | 1.9157 | 1.9157 |
| rgb_r4_local_k4 | 2.0383 | 2.1219 | 2.1219 |
| rgb_r4_local_k8 | 1.9312 | 1.9726 | 1.9726 |
| rgb_r4_local_shuffled | 1.9191 | 1.9196 | 1.9196 |
| rgb_r4_local_wrong | 1.9082 | 1.9110 | 1.9110 |
| tracker_correct | 1.5971 | 1.5906 | 1.5906 |
| tracker_persist | 1.5549 | 1.5338 | 1.5338 |
| tracker_shuffled | 1.5606 | 1.6256 | 1.6256 |
| tracker_wrong | 1.7966 | 1.6808 | 1.6808 |

| 成对差值，负值有利于 R4 | 首批 V-JEPA 2-L · 103 | 复验 V-JEPA 2-L · 106 | 复验 V-JEPA 2.1-B · 106 |
| --- | --- | --- | --- |
| latent_r4_local_correct minus latent_persist | 0.0085 [-0.0032, 0.0208] | 0.0156 [0.0026, 0.0296] | 0.0151 [0.0057, 0.0247] |
| latent_r4_local_correct minus native | 0.0173 [-0.0114, 0.0457] | 0.0214 [-0.0129, 0.0566] | -0.0057 [-0.0214, 0.0103] |
| latent_r4_local_correct minus latent_r4_local_wrong | 0.0003 [-0.0153, 0.0162] | 0.0115 [-0.0058, 0.0291] | 0.0135 [0.0008, 0.0264] |
| latent_r4_local_correct minus latent_r4_local_shuffled | 0.0100 [-0.0046, 0.0255] | 0.0275 [0.0112, 0.0459] | 0.0198 [0.0079, 0.0320] |
| latent_r4_local_correct minus rgb_r4_local_correct | 0.0023 [-0.0162, 0.0212] | 0.0078 [-0.0119, 0.0267] | 0.0277 [0.0118, 0.0439] |
| latent_r4_knn_correct minus latent_persist | -0.0066 [-0.0199, 0.0066] | 0.0045 [-0.0146, 0.0236] | -0.0005 [-0.0127, 0.0115] |
| latent_r4_knn_correct minus latent_r4_knn_wrong | -0.0864 [-0.1089, -0.0644] | -0.0508 [-0.0740, -0.0292] | -0.0327 [-0.0523, -0.0143] |
| latent_r4_knn_correct minus latent_r4_knn_shuffled | -0.0127 [-0.0186, -0.0073] | -0.0012 [-0.0086, 0.0069] | 0.0013 [-0.0036, 0.0064] |

逐试次保存全部时间步的汇总 RMSE 和期末 RMSE。训练、测试 ID 和两者的区间见原始文件。

## 四、同一 C 的候选构造与候选评分

- **CoPhy 归档核验**读取 3589 个 CollisionCF 与 2129 个 BallsCF-2 完整试次。核对物体颜色与存储槽位，再按初始位置容差 0.005 搜索和复核速度／旋转。该抽样找到 0 个可进入像素核验的同一官测 split 配对。归档抽样由 144 个 4 MiB 字节区间组成。官方库的公开生成脚本覆盖 BlocktowerCF。
- **Physion++ 截止帧核验**审计 288 个正式配对。截止前一帧的 RGB 逐像素相等为 0 对，预设近似门槛（0–255 RGB 的 MAE ≤ 0.75，差值大于 8 的像素 ≤ 2.5%）内为 0 对。该结果限定于本轮选取的帧和解码后的图像。官方语义上的初态匹配由原论文描述。最终接触标签和标准读出照常评估。

**PyBullet 外部回放**为每种场景取得 24 组。CollisionCF 仅交换两物体质量 1 和 5，BallsCF 同时改变质量、横向摩擦与滚动摩擦。对 C 的物体几何和渲染采用近似重建，两种质量世界共用同一渲染器。后续位置分离阈值为 0.2 模拟单位。CollisionCF 还要求至少一个未来出现两物体接触。BallsCF 质量交换单独尝试扫描了 103 个首批公开几何，满足全部候选和视觉经验筛选的数量为 0。改变摩擦后才得到独立的 24 组诊断。

| 方法 | CollisionCF 质量交换 | BallsCF 质量与摩擦变化 |
| --- | --- | --- |
| flow_right | 81.25% | 81.25% |
| flow_shuffled | 87.50% | 91.67% |
| flow_wrong | 18.75% | 18.75% |
| latent_flat_right | 95.83% | 83.33% |
| latent_persist | 50.00% | 50.00% |
| latent_r4_knn_right | 91.67% | 87.50% |
| latent_r4_knn_right_k4 | 97.92% | 93.75% |
| latent_r4_knn_right_k8 | 93.75% | 89.58% |
| latent_r4_knn_shuffled | 93.75% | 89.58% |
| latent_r4_knn_wrong | 8.33% | 12.50% |
| latent_r4_local_right | 50.00% | 50.00% |
| latent_r4_local_right_k4 | 47.92% | 52.08% |
| latent_r4_local_right_k8 | 56.25% | 50.00% |
| latent_r4_local_shuffled | 50.00% | 50.00% |
| latent_r4_local_wrong | 50.00% | 50.00% |
| latent_r5_right | 77.08% | 58.33% |
| latent_r5_shuffled | 52.08% | 45.83% |
| latent_r5_wrong | 22.92% | 41.67% |
| native | 50.00% | 50.00% |
| rgb_flat_right | 93.75% | 83.33% |
| rgb_persist | 50.00% | 50.00% |
| rgb_r4_knn_right | 83.33% | 72.92% |
| rgb_r4_knn_right_k4 | 87.50% | 89.58% |
| rgb_r4_knn_right_k8 | 91.67% | 93.75% |
| rgb_r4_knn_shuffled | 87.50% | 91.67% |
| rgb_r4_knn_wrong | 16.67% | 27.08% |
| rgb_r4_local_right | 47.92% | 52.08% |
| rgb_r4_local_right_k4 | 54.17% | 52.08% |
| rgb_r4_local_right_k8 | 83.33% | 52.08% |
| rgb_r4_local_shuffled | 47.92% | 50.00% |
| rgb_r4_local_wrong | 52.08% | 47.92% |
| rgb_r5_right | 60.42% | 56.25% |
| rgb_r5_shuffled | 50.00% | 47.92% |
| rgb_r5_wrong | 39.58% | 43.75% |

| 成对差值，百分点 | CollisionCF 质量交换 | BallsCF 质量与摩擦变化 |
| --- | --- | --- |
| latent_r4_local_right vs latent_r4_local_wrong | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| latent_r4_knn_right vs latent_r4_knn_wrong | +83.33 [+66.67, +95.83] | +75.00 [+58.33, +91.67] |
| latent_r4_local_right vs latent_r4_local_shuffled | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| latent_r4_knn_right vs latent_r4_knn_shuffled | -2.08 [-12.50, +8.33] | -2.08 [-10.42, +6.25] |
| latent_r5_right vs latent_r5_wrong | +54.17 [+29.17, +79.17] | +16.67 [-8.33, +41.67] |
| latent_r5_right vs latent_r5_shuffled | +25.00 [+6.25, +41.67] | +12.50 [-2.08, +27.08] |
| latent_r5_right vs rgb_r5_right | +16.67 [+4.17, +29.17] | +2.08 [-14.58, +16.72] |
| latent_r5_right vs native | +27.08 [+14.58, +39.58] | +8.33 [-4.17, +20.83] |
| latent_r4_local_right vs rgb_r4_local_right | +2.08 [+0.00, +6.25] | -2.08 [-6.25, +0.00] |
| latent_r4_knn_right vs rgb_r4_knn_right | +8.33 [+0.00, +18.75] | +14.58 [+6.25, +25.00] |
| latent_r5_right vs latent_flat_right | -18.75 [-33.33, -4.17] | -25.00 [-41.67, -8.33] |
| latent_r5_right vs flow_right | -4.17 [-18.75, +10.42] | -22.92 [-39.58, -6.25] |

无经验原生分数在同一个 C 下对两种物理世界相同，因此汇总为 50%。RGB 平坦上下文和光流基线使用相同经验。候选侧的 oracle 重叠保存在汇总，固定权重融合在有独立校准集的 Physion++ 上运行。

## 五、耗时、显存与阶段结论

| 任务 | 计时 | 峰值 CUDA allocated |
| --- | --- | --- |
| Physion++ V-JEPA 2-L 全部 | 60.1 ms / 视频 | 1407 MiB |
| Physion++ V-JEPA 2.1-B 复验 | 36.9 ms / 视频 | 582 MiB |
| CoPhy 首批 V-JEPA 2-L collision | 160.5 ms / 视频 | 1484 MiB |
| CoPhy 首批 V-JEPA 2-L balls2 | 167.5 ms / 视频 | 1486 MiB |
| CoPhy 复验 V-JEPA 2-L collision | 158.5 ms / 视频 | 1484 MiB |
| CoPhy 复验 V-JEPA 2-L balls2 | 168.5 ms / 视频 | 1486 MiB |
| CoPhy 复验 V-JEPA 2.1-B collision | 100.5 ms / 视频 | 659 MiB |
| CoPhy 复验 V-JEPA 2.1-B balls2 | 111.3 ms / 视频 | 662 MiB |
| PyBullet CollisionCF 质量交换 | 303.4 ms / 对 | 1370 MiB |
| PyBullet BallsCF 质量与摩擦变化 | 299.2 ms / 对 | 1370 MiB |

RTX 5090 批量实验。Physion++ 计时为缓存特征提取，单独保存了解码耗时。CoPhy 计时覆盖逐批预测与对照运行。PyBullet 时长包含候选评分和光流计算，模拟渲染在计时之前。所有 profile 均是本轮运行条件下的测量。

| 阶段 | 执行结果 |
| --- | --- |
| P0-A | 核验两种 CoPhy 归档与生成器。公开轨迹评估与独立模拟候选均完成，归档中通过严格规则的候选为零。 |
| P0-B / P0-C | 跑完 Physion++ 原生预测器、R4 Local、kNN、R5、R4+R5 与独立读出。CoPhy 轨迹评估跑了 R4，R5 进入单独的模拟候选测试。 |
| P1-A / P1-B | 完成同经验量的上下文、等价 RGB、跟踪／光流、正确／错配／打乱经验、无经验、错误重叠、oracle 和独立校准的固定融合。 |
| P1-C | 未达到 R4/R5 的公开验证条件，未启动 R6。 |
| P2 | 完成第二个冻结主干、无重叠样本复验、成对区间、耗时显存及经验帧数敏感性。 |

## 结果文件

| 实验 | 完整数据 |
| --- | --- |
| physion-ocp-vjepa2 | [汇总](physion-ocp-vjepa2.json) · [逐样本](physion-ocp-vjepa2.jsonl) |
| physion-ocp-vjepa21 | [汇总](physion-ocp-vjepa21.json) · [逐样本](physion-ocp-vjepa21.jsonl) |
| physion-ocp-vjepa2-balanced | [汇总](physion-ocp-vjepa2-balanced.json) · [逐样本](physion-ocp-vjepa2-balanced.jsonl) |
| physion-ocp-vjepa21-balanced | [汇总](physion-ocp-vjepa21-balanced.json) · [逐样本](physion-ocp-vjepa21-balanced.jsonl) |
| cophy-ab-c-to-d-vjepa2 | [汇总](cophy-ab-c-to-d-vjepa2.json) · [逐样本](cophy-ab-c-to-d-vjepa2.jsonl) |
| cophy-confirm-vjepa2 | [汇总](cophy-confirm-vjepa2.json) · [逐样本](cophy-confirm-vjepa2.jsonl) |
| cophy-confirm-vjepa21 | [汇总](cophy-confirm-vjepa21.json) · [逐样本](cophy-confirm-vjepa21.jsonl) |
| cophy-pybullet-fixture-vjepa2 | [汇总](cophy-pybullet-fixture-vjepa2.json) · [逐样本](cophy-pybullet-fixture-vjepa2.jsonl) |
| cophy-pybullet-balls-friction-vjepa2 | [汇总](cophy-pybullet-balls-friction-vjepa2.json) · [逐样本](cophy-pybullet-balls-friction-vjepa2.jsonl) |
| physion-candidates-vjepa2 | [汇总](physion-candidates-vjepa2.json) · [逐样本](physion-candidates-vjepa2.jsonl) |
| CoPhy 归档候选核验 | [汇总](cophy-candidates-vjepa2.json) |
| Physion++ 文件和分组 | [manifest](physion-manifest.json) |
| CoPhy 官方归档区间 | [ranges](cophy-ranges.json) |
| 执行入口与源文件哈希 | [复跑说明](reproduce.md) · [sha256](source.sha256) |

