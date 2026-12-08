# Visual Evidence Transport 官方 Benchmark 主结果

两项 Benchmark 共用同一个 V-JEPA 2 未来潜空间融合算子。对齐的 Encoder 证据先修正 Predictor 输出，再由各自的任务读出头输出结果。

Physion++ 已完成 768 段测试。V-JEPA 2 与加入视觉经验的准确率分别为 61.72% 和 58.33%。同场景对自助抽样的增量为 -3.39 pp，95% CI [-6.12, -0.52]。


## Physion++ · With property · OCP Accuracy (%)


| 方法 | 来源与训练 | Mass | Friction | Elasticity | Deformability | Overall |
| --- | --- | --- | --- | --- | --- | --- |
| MCVD | 论文 · 统一训练 | 52.6 | 52.6 | 53.1 | 58.9 | 54.3 |
| DeiT-mlp | 论文 · 统一训练 | 50.5 | 54.2 | 52.1 | 56.3 | 53.3 |
| ResNet-mlp | 论文 · 统一训练 | 48.0 | 50.5 | 55.2 | 55.2 | 52.2 |
| VGG-mlp | 论文 · 统一训练 | 53.6 | 50.0 | 51.6 | 52.1 | 51.8 |
| ALOE | 论文 · 统一训练 | 52.1 | 52.1 | 51.6 | 51.6 | 51.9 |
| SlotFormer | 论文 · 统一训练 | 53.6 | 50.5 | 52.6 | 52.1 | 52.2 |
| V-JEPA 2 | 本地 · 冻结骨干与监督读出 | 62.50 | 53.65 | 53.12 | 77.60 | 61.72 |
| V-JEPA 2 + Visual Evidence Transport | 本地 · 冻结骨干与监督读出 | 62.50 | 52.60 | 58.33 | 59.90 | 58.33 |

论文数值来自 Table 2 的统一训练行。MCVD、ALOE 和 SlotFormer 使用视觉或学习到的对象表示。DeiT、ResNet 和 VGG 行使用 ImageNet 监督预训练。DPI-Net 使用模拟器粒子状态，原论文统一训练的总分为 53.0%，独立训练为 60.2%。原论文视觉方法中独立训练的最高总分为 SlotFormer 的 56.7%。 [Physion++ Table 2](https://www.mit.edu/~k2smith/pdf/Tung_Ding_et_al_PhysionPP_2023.pdf#page=8)

共享融合系数为 0.973439，只由公开 Physion++ 读出集拟合。单个读出用于两个 V-JEPA 2 分支，每段独立输出 YES 或 NO。模型输入包括官方预截止 RGB 和红黄对象 cue。公开读出 ZIP 提供每类 200 段，论文描述为每类 192 段。本地行使用发行版这一完整读出集。

四个官方 CSV 各有 192 段视频，覆盖 384 个匹配场景。发行版中的形变目录有两个名称，均计入官方 Deformability 行。当一段测试视频的红色 cue 缺失时，模型用同尺寸图像坐标网格完成读出。本地 V-JEPA 2 骨干使用外部预训练权重，按已发布的预测截止限制可见 RGB。论文的不同训练以及公开读出包条数差异随表保留。 [Physion++ 数据说明与截止定义](https://www.mit.edu/~k2smith/pdf/Tung_Ding_et_al_PhysionPP_2023.pdf#page=14)

### 全部发行目录


| 测试目录 | 条数 | V-JEPA 2 (%) | + Transport (%) | 差值 (pp) |
| --- | --- | --- | --- | --- |
| bouncy_platform | 96 | 50.00 | 55.21 | +5.21 |
| bouncy_wall | 96 | 56.25 | 61.46 | +5.21 |
| deform_clothhang | 96 | 84.38 | 68.75 | -15.62 |
| deform_clothhit | 96 | 70.83 | 51.04 | -19.79 |
| friction_cloth | 64 | 51.56 | 54.69 | +3.12 |
| friction_collision | 64 | 51.56 | 48.44 | -3.12 |
| friction_platform | 64 | 57.81 | 54.69 | -3.12 |
| mass_collision | 64 | 59.38 | 56.25 | -3.12 |
| mass_dominoes | 64 | 43.75 | 46.88 | +3.12 |
| mass_waterpush | 64 | 84.38 | 84.38 | +0.00 |

## CoPhy · 原论文 Table 2–4 · 轨迹 MSE ↓


| 训练→测试 | 坐标 | Copy C | Copy B | IN | NPE | CoPhyNet | V-JEPA 2 | + Transport |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BlocktowerCF 3→3 | XYZ | 0.470 | 0.601 | 0.318 | 0.331 | 0.294 | 0.334 | 1.008 |
| BlocktowerCF 3→3 † | XYZ | 0.365 | 0.592 | 0.298 | 0.319 | 0.289 | 0.347 | 1.105 |
| BlocktowerCF 3→4 | XYZ | 0.754 | 0.846 | 0.524 | 0.523 | 0.482 | 0.587 | 1.330 |
| BlocktowerCF 4→4 | XYZ | 0.735 | 0.852 | 0.521 | 0.528 | 0.453 | 0.579 | 2.748 |
| BlocktowerCF 4→4 † | XYZ | 0.597 | 0.861 | 0.480 | 0.476 | 0.423 | 0.584 | 2.706 |
| BlocktowerCF 4→3 | XYZ | 0.480 | 0.618 | 0.342 | 0.350 | 0.301 | 0.339 | 2.315 |
| BallsCF 4→2 | XY | 7.271 | 3.267 | 5.060 | 4.989 | 2.307 | 4.905 | 15.863 |
| BallsCF 4→3 | XY | 6.820 | 2.865 | 4.895 | 4.901 | 1.990 | 4.861 | 15.976 |
| BallsCF 4→4 | XY | 6.538 | 2.688 | 4.785 | 4.821 | 1.978 | 4.833 | 15.437 |
| BallsCF 4→5 | XY | 6.221 | 2.568 | 4.732 | 4.817 | 1.958 | 4.918 | 15.091 |
| BallsCF 4→6 | XY | 6.045 | 2.488 | 4.661 | 4.668 | 1.899 | 4.751 | 14.658 |
| CollisionCF all→all | XYZ | 4.370 | 0.665 | 0.701 | 0.697 | 0.173 | 0.529 | 2.659 |
| CollisionCF sphere→cylinder | XYZ | 4.245 | 0.481 | 0.715 | 0.710 | 0.220 | 0.559 | 3.378 |
| CollisionCF cylinder→sphere | XYZ | 4.571 | 0.932 | 0.720 | 0.699 | 0.152 | 0.527 | 5.605 |

† 表示官方未见混杂因素组合划分。原论文的 IN sup. 读取真实混杂变量，只作输入权限不同的参考。CoPhyNet 的视觉输入依赖受监督的姿态预训练模块，轨迹模型也使用监督训练。 [CoPhy Table 2–4](https://arxiv.org/pdf/1909.12000)

| 真实混杂变量参考 | IN sup. |
| --- | --- |
| BlocktowerCF 3→3 | 0.296 |
| BlocktowerCF 3→3 † | 0.282 |
| BlocktowerCF 3→4 | 0.467 |
| BlocktowerCF 4→4 | 0.481 |
| BlocktowerCF 4→4 † | 0.464 |
| BlocktowerCF 4→3 | 0.297 |
| BallsCF 4→2 | 2.109 |
| BallsCF 4→3 | 1.886 |
| BallsCF 4→4 | 2.069 |
| BallsCF 4→5 | 2.346 |
| BallsCF 4→6 | 2.564 |
| CollisionCF all→all | 0.332 |
| CollisionCF sphere→cylinder | 0.435 |
| CollisionCF cylinder→sphere | 0.586 |

CollisionCF 的 `moving_sphere` 和 `moving_cylinder` 后缀标记训练域。两组使用同后缀训练和测试清单，训练与测试的场景 ID 完全分离。按运动对象字面名称跨接后缀，会让两组分别重叠 1,620 和 1,592 条。 [发行版划分与运动类型核对](evidence/cophy/collision-split-audit.json)

本地两臂的测试输入为完整 AB 的 RGB 与 C 的首帧，轨迹监督来自各自官方训练划分。公开的 CoPhy 去渲染权重从 RGB 提供对象槽、存在标记、边界框与坐标初值。AB 的 Encoder 特征按对象槽和时间对齐，在共享轨迹读出之前与 Predictor 特征融合。轨迹 MSE 对所有 D 帧、存在对象和相应坐标求平均。本地实现已与原代码在 XY 和 XYZ 上逐元素核对。 [CoPhy 官方评分与划分](https://github.com/fabienbaradel/cophy/blob/170fe463c9e80ddf0978110438a710cabb4997e2/cf_learning/main.py)
