# Vision to Intelligence · JEPA 研究线结题报告

2026 年 12 月 8 日 · 台北时间

## 结题判断

**公开实拍上已复验一个无语言的视觉推理闭环。** 固定同一段接触前查询，系统从另一段实拍中选择并读取受体运动，预测未来轨迹。新画面到达后，从图像测量当前位置并修正尚未发生的未来。Physics 101 最终复验中，匿名选择示范相对同受体群体先验，短期误差由 8.56 降至 5.80 px，较远两帧由 20.64 降至 9.41 px。接触后的 RGB 位置校正将两帧误差从同预算的保持位置基线 7.43 降至 3.45 px。另一套光流评分复核了这三项收益。[公开实拍主报告](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-public-confirmation.md)

**JEPA 的证据集中在可读表征、部分任务的检索与受控干预响应。** 最终实拍全组的 JEPA 和全 RGB 管线短期 MAE 分别为 5.80 和 5.67 px，配对区间包含零。真正稳健的实拍结论是选用视觉示范优于同受体群体先验，以及新画面能修正预测。原生 Predictor 会响应某些视觉输入方向，实拍上仍未稳定区分对象匹配的示范。[冻结表征与实拍 RGB 对照](spectral-utilization/adaptation/dynamics/transfer/metric/evidence/physics101-public-confirmation/crosscheck.json) · [原生 Predictor 实拍实验](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-predictor-witness.md)

本报告覆盖 Visual Witness／ECPI、WMReward 复现与代码审计、Physion++ Representation–Utilization、频谱实验、测试时适配、受控模拟与最后的真实公开数据验证。更早的折纸、视觉 ICL、ARC/CVR/ComPhy 和原始 WM 项目作为前置分支列入归档。多轮常复用同一队列，以下样本量按各自协议解释。逐配置结果、复跑及诊断讲义见实验索引。[全实验和结果文件索引](vision-to-intelligence-experiment-index.md) · [早晨全量档案](../Vision-to-Intelligence-overnight-2026-12-08.md)

## 一、真实公开数据验证了什么

### Physics 101 · 主实验

数据来自公开实拍归档。最后一轮排除了此前登记的拍摄 take 和重复 CRC，取得 450 段 20°、固定机位的碰撞录像。预先划分 246 条示范和 204 条查询，最终 73 条示范通过读取门槛。88 条查询只有接触前画面进入首次预测。初始预测在读取目标帧前封存。更新分支只读截止后 +4、+7、+10 帧，并在 +14/+18 帧评分。位置标注由自动跟踪量得，横向位移统一在 480 px 宽的画幅。配对区间按入射物体重采样。协议和结果属于本研究提出的衍生评估。[Physics 101 官方归档](https://phys101.csail.mit.edu/) · [录像、切点及核验](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-public-confirmation.md)

| 队列和对照 | 查询 / 物体 | JEPA 示范预测 MAE ↓ | 对照 MAE ↓ | 误差降低与 95% CI |
| --- | ---: | ---: | ---: | ---: |
| 最终队列，+4/+7/+10，同受体群体先验 | 83 / 37 | **5.80** | 8.56 | **2.76 [1.23, 4.46] px** |
| 最终队列，短期，同受体错入射物体 | 83 / 37 | **5.80** | 7.22 | **1.43 [0.49, 2.48] px** |
| 最终队列，短期，同入射物体错受体 | 32 / 15 | 5.89 | 6.74 | 0.86 [−1.72, 3.35] px |
| 最终队列，+14/+18，同受体群体先验 | 54 / 29 | **9.41** | 20.64 | **11.22 [6.69, 16.76] px** |
| 最终队列，较远时点，同受体错入射物体 | 54 / 29 | **9.41** | 15.06 | **5.65 [2.34, 8.88] px** |
| 较早独立队列，短期，同受体群体先验 | 54 / 18 | **6.28** | 9.90 | **3.62 [1.57, 5.91] px** |
| 较早独立队列，短期完整对照，同入射物体错受体 | 35 / 10 | **5.84** | 8.31 | **2.47 [1.13, 3.94] px** |
| 较早独立队列，短期完整对照，同受体错入射物体 | 35 / 10 | **5.84** | 7.47 | **1.63 [0.04, 3.21] px** |

两批使用不重叠的查询录像。较早队列的入射物体与其校准材料分开，但示范库可以有同物体的另一次拍摄。最终队列中，严格新物体短期只剩 12 条、4 个物体。相对群体先验的误差降低为 0.85 px [−2.31, 2.64]。总体结果主要由已见物体的新录像支撑。最后一轮完整错配对照有 25 条、8 个物体，两种错配的优势区间均跨零。独立光流在 65 条短期、37 条较远预测上确认了相对群体先验的改善，分别为 2.15 px [0.75, 3.57] 与 8.05 px [3.29, 13.44]。光流对错配特异性的区间较宽，较远窗的同物体错受体对照还出现反向结果。因此适合写“示范优于群体先验”，错配优势要交代队列、对照类型和评分器。[最终分组统计](spectral-utilization/adaptation/dynamics/transfer/metric/evidence/physics101-public-confirmation/confirmation.json) · [较早独立队列](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-independent-inference.md) · [独立光流](spectral-utilization/adaptation/dynamics/transfer/metric/evidence/physics101-public-confirmation/flow-audit.json)

### 新画面能修正多少预测

| 预测 +14/+18 帧 | 模板评分 · 54 条 | 独立光流评分 · 37 条 |
| --- | ---: | ---: |
| 保留接触前 JEPA 示范预测 | 9.41 px | 10.74 px |
| 保持 +10 时刻的 RGB 位置 | 7.43 px | 10.84 px |
| +7 到 +10 RGB 速度线性外推 | 23.78 px | 18.07 px |
| RGB 新观测重加权并校正 JEPA 示范 | 3.60 px | **4.17 px** |
| 保留示范运动形状，用 +10 的 RGB 位置校正 | **3.45 px** | 4.42 px |

简单位置校正相对同预算的保持位置基线，分别改善 3.98 px [1.75, 6.61] 和 6.42 px [4.15, 8.90]。保持同样轨迹假设，用冻结 L28 位置读出去重加权并校正，模板评分由 9.41 到 8.04 px，改善区间 [−1.81, 4.51]，首选示范未改变。已封存的 RGB 更新和等输入基线给出了闭环证据。最简单的锚点方法来自评分后的对照诊断，论文宜标为同批消融，保留它与重加权两种实现的区别。该分支尚未直接比较完整 RGB 示范生成、RGB 读取和 RGB 修正的全流程。原片复跑用全部 73 段合格示范，精确复现一次查询的选择、初次预测及位置更新，属于运行一致性核查。[逐条修正与等输入对照](spectral-utilization/adaptation/dynamics/transfer/metric/evidence/physics101-public-confirmation/update-rgb-crosscheck.json) · [冻结位置更新](spectral-utilization/adaptation/dynamics/transfer/metric/evidence/physics101-public-confirmation/update-evaluation.json) · [可执行 MP4 入口](spectral-utilization/adaptation/dynamics/transfer/metric/physics101_public_query.py) · [原片复跑](spectral-utilization/adaptation/dynamics/transfer/metric/evidence/physics101-public-confirmation/raw-replay.json)

### 真实数据其他分支

| 实拍任务 | 得到的结果 | 论文里的角色 |
| --- | --- | --- |
| Physics 101 · Ramp → Multi 二体到三体 | 129 条通过前缀，47 条成对短窗，45 条长窗。动态 L28 对第二受体长窗 MAE 为 6.03 px，先验 7.85，错配 6.08。沿用原位移尺度后，动态 L28 在既有 Multi 长窗首受体的匹配示范相对错配改善 7.46 px [1.38, 15.08]，属于同队列复跑。 | 尺度与阶段机制消融。第二受体缺少匹配优势，固定级联规则由实验提供。[二体到三体](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-contact-transfer.md) · [位移曲线与尺度](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-response-profile.md) |
| Physics 101 · Ramp 角度、检索和起点 | 20° 配对短窗 23 条。早期 10° 组仅两条完整对照，来自同一物体。被选的 L28 曲线采用独立学习的起点头后，旧查询误差 12.84 → 11.01 px，简单旧中位数为 10.95。用 L28 上下文选示范、RGB 读响应时，旧 23 条相对群体先验 12.67 → 10.07 px。 | 支持接触时钟、匿名匹配和固定起点的选型。跨角度结论未建立。[匿名检索](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-visual-binding.md) · [起点实验](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-onset-alignment.md) |
| Physics 101 · 新表面反弹，63 条 | 增加真实后段观测，L28 归一化 MAE .11474 → .09247。相对重复帧降低 .01604 [.00014, .03500]，相对错配运动降低 .08292 [.03870, .14848]。RGB 晚段修正 .08994。 | 新观测有效的实拍佐证，单独增加独立示范的收益不稳。[留出表面](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-held-surface.md) |
| Physics 101 · 跨表面组合、逐步核验 | 反弹增量组合在四帧版 23 条为 .08884，错表面 .09010，乱序 .07727。泡沫和玻璃逐步验证 AUC .487 → .701，但 MAE .10593，查询外推 .10557。锁定方法复验桌面和金属 31 条，较查询外推无收益，保守核验为 .08956，查询外推 .08854。 | 组合与门控的关键失败对照。[组合](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-precontact-composition.md) · [核验发现](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-visual-revision.md) · [独立录像复验](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-visual-revision-confirm.md) |
| Physics 101 · 实拍弹簧，45 条 | 全组 L28 固定平均 .06614，新增观测下连续细化 .06729。颜色轨迹下重加权为 .04706。彩色子集 27 条的 L28 细化 .02456 → .02003，真实新增观测相对重复降低 .00568 [.00152, .01295]。 | 实拍机制扩展与读出敏感性。探索性子集支持结论的边界。[弹簧](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-spring-transfer.md) |
| Physics 101 · 原生 Predictor 的反弹与 Ramp | 反弹写入真实最后一槽，沿用 Encoder 头 .17793 → .14477。重拟合 Predictor 头则 .13888 → .15498。Ramp 四步原生 37.25 px，示范注入 33.18，同受体错物体 33.29。外部推进器在同帧为 7.19。 | 读出方式和干预时序的机制证据。原生特异收益尚未成立。[反弹干预](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-native-revision.md) · [Ramp 干预](spectral-utilization/adaptation/dynamics/transfer/metric/physics101-predictor-witness.md) |
| MORPHEUS · 碰撞与球反弹 | 碰撞 9 条留一，像素定位 MAE 1.82 px，最佳 L28 局部模板 6.24 px。反弹 10/11 合格，L28 结合固定视觉经验由短前缀 .792 降到新增观测 .301 球直径，RGB 由 .243 降至 .165。按查询调整经验权重基本无增益。 | 支持视觉经验传递简单曲率约束，RGB 提供了更准的观测。样本较小。[MORPHEUS 官方数据](https://huggingface.co/datasets/physics-from-video/morpheus-real-world) · [实验](spectral-utilization/adaptation/dynamics/transfer/metric/morpheus-real-motion.md) |
| GS Physics · 实拍保龄球 | 当前可见运动强读出，原图 L28 AUROC .9515。固定静止锚点的动态残差使同 131 场的场景内排序 57.93% → 69.28% 和 59.61% → 74.00%，两相机是同步视角。19 条官方测试录像的 AP 分别下降 4.51 和 2.55 pp。邻居交换、遮挡恢复后接收者首动、事件对时及中继全池普遍欠稳定。93 场固定分母的四帧首动窗中，JEPA 冻结读出相对固定时钟 Brier 改善 .01449 [.00398, .02486]，所有可用四帧录像区间跨零。 | 写进迁移结果与失败分析，保留场景内排序与跨场景 AP 的差别。[GS Physics 官方数据](https://huggingface.co/datasets/chkim403/gs_physics) · [实拍入口和 RGB 基线](spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-real.md) · [动态残差](spectral-utilization/adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md) · [时间窗](spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-event-window.md) |
| GS Physics · 实拍积木与视角迁移 | 四帧单视角排序相对静止延续 +12.81 pp [4.65, 20.90]，四视角汇总 +2.10 [−3.13, 6.85]。新 30 场跨视角匹配可核实身份 91.6%，但锁定注入 AP 从 14.60% 到 14.50%，50 对未翻转。原始 RGB 回投对象修正帮助检测，当前视觉特征比二维几何的事件 AP 高 .0874 [.0037, .1610]。 | 检测、跨视角身份与最终决策分开报告。可作为机制对比，效果不宜合并计入主实拍结论。[积木残差](spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-residual-transfer.md) · [独立跨视角](spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-view-transport.md) · [原图入口](spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-rgb-only.md) |

## 二、JEPA 相比纯 RGB 的具体贡献

| 比较层次 | 实际证据 | 可归因的增益 |
| --- | --- | --- |
| 完整实拍管线 | Physics 101 最终短期 83 条，L28 5.80、全 RGB 5.67 px，配对改善 −0.13 [−1.06, 0.90]。较早 54 条，6.28 对 6.65，配对改善 0.37 [−0.98, 1.71]。 | 两次都能用冻结 JEPA 完成推演。整体性能与强 RGB 管线相近，优势未被确认。 |
| 单独替换检索 | 固定同一个 L28 响应读出，最后全组更换为 RGB 检索得到 5.99 px，L28 为 5.80，差 0.19 [−0.43, 0.92]。25 条完整对照为 6.63 对 5.23，差 1.40 [0.20, 3.54]。全组身份首选 RGB 59/62，L28 57/62。 | 局部样本中，L28 的示范选择对最终误差有效。全组泛化尚不确定，身份命中率和下游预测误差是不同指标。 |
| 可见物理信息的读出 | Physion++ 同切点 203 对，在官方切点前 4 帧，L40 60.6%，同协议 RGB＋光流 49.3%，+11.3 pp [2.0, 20.7]。事件对齐的近接触组上，L40 65.5%，RGB＋光流 69.0%，差的区间跨零。 | 特定固定时钟下，冻结表征提供该 RGB＋光流基线以外的可读信息。效果依赖时钟和任务。 |
| Predictor 对证据的响应 | 固定时钟做等范数定向交换，相对随机轴使预测端判别边际下降 .0135 [.0038, .0229] logit。同批 L40 为 60.6%，Predictor 重拟合头 51.2%，沿用 Encoder 头 58.1%。实拍注入也会改变预测，但匹配示范排序优势不稳。 | 可陈述被干预的视觉方向影响输出。读出方式和干预设计共同决定测得的利用程度。 |
| 高精度几何与最后修正 | MORPHEUS、CoPhy，及 Physics 101 的新到达帧，RGB 跟踪或颜色轨迹经常更准。Physics 101 的混合闭环保留 JEPA 示范轨迹，最终用 RGB 位置修正。 | JEPA 当前提供另一种可用的中间表征及假设来源。像素测量对亚局部位移仍是强对照，混合方案的效应不能全归给 JEPA。 |

等输入 RGB 具体指像素、轮廓、颜色、光流或模板跟踪，按原实验定义使用。它们与 JEPA 可共享接触时钟、示范池和几何推进。当前证据无法把最终实拍的 32% 或 54% 误差下降解释为 backbone 提升。[实拍 RGB 同条件对照](spectral-utilization/adaptation/dynamics/transfer/metric/evidence/physics101-public-confirmation/crosscheck.json) · [Physion++ 固定时钟与干预](representation-utilization/precontact/report.md)

## 三、机制实验和全路线变体

| 研究分支 | 实测结果 | 解释 |
| --- | --- | --- |
| Visual Witness / ECPI | TempCloze 衍生确认组 48 条，正确相对错结尾的单干扰配对 +20.1 pp [5.6, 34.7]，四选一区间跨零。主动四区 34/48、随机与不确定性各 33/48。ECPI 确认 64 条，候选距离 .01067 → .00511，近间隔 31/64 持平，远间隔 30/64 → 25/64。 | 视觉证据能改变兼容性，局部重预测可能同时拉近不同假设。候选区分与预测误差应各自报告。[Witness](../visual-witness/results.md) · [ECPI](../visual-witness/ecpi/results.md) |
| WMReward 原始固定池复现 | 24 场景×8 条发布的 MAGI 候选，ViT-G CLI 49 帧 Q 53.12 → 62.77，增量 9.64 [3.69,16.65]。本地 IQ* 增量 4.43 [−0.89,10.85]。扩至 48 场景的 Q 为 WMReward 63.14、GeoPhys+ 64.85、Oracle 71.44。GeoPhys+ 相对 WMReward +1.71 [−0.87,4.53]。 | 这是发布候选池上的筛选复验。候选是生成视频，条件和评价参考含实拍。不可与真实轨迹预测或原论文 BoN-16 的配置混用。[24 场景](results.md) · [48 场景](evidence-specificity/report.md) · [Physics-IQ 发布](https://physics-iq.github.io/) |
| 公开实现审计 | MAGI 引导与独立 scorer 的余弦轴不同。离线改轴在开发 24 场景使 Q +7.83 [2.08,14.78]，留出 24 场景 −0.54 [−8.57,6.51]。FPS、条件路径共享、非零引导、seed、I2V/V2V 路由及 SMC 有工程证据与补丁。 | 可报告实现差异和离线排序敏感性。完整生成 A/B 无证据，改轴的总收益没有复验。[代码审计及留出结果](code-audit/audit.md) |
| 历史对比、候选不足及 Interaction P1 | 历史对比未稳定增加 WMReward 或 GeoPhys+ 的排序。48 场景中 19 个八候选全低于描述阈值 Q≥60，4 个有候选却被 GeoPhys+ 漏选。P1 五场景正确时序均提高判别边际，全部条件实际排序均 3/5。正式人类盲评结果未见回收记录。 | 自动指标支持定位案例，不能作为真人物理正确性或全池主要瓶颈的确认。[历史与候选诊断](evidence-specificity/report.md) · [P1 与盲评状态](interaction-verification/p1-results.md) |
| Physion++ 表征与短期接触 | 读出分层看到位置、速度和部分未来接触信号。固定时钟短期 54 个异标签对上，L40 相对位置加匀速为 38.9%，原生 Predictor 路径加包络 55.6%，半幅锚点 59.3%，已知真实未来的离线包络 98.1%。 | 事件标签通常能从足够准确的未来轨迹区分。可见状态估计、外推规则和原生预测误差都影响结果。[总体表征](representation-utilization/report.md) · [接触前核查](representation-utilization/precontact/report.md) · [短期事件时钟](spectral-utilization/adaptation/contact-clock/report.md) · [Physion++ 发布](https://dingmyu.github.io/physion_v2/) |
| DCT 频带读出、利用与 WMReward 频带分解 | 固定时钟有效速度对上空间低频比高频排序 +19.4 pp [7.9,30.9]，最终接触低高差 +9.4 [−0.5,19.7]。自然幅度的时间 DC 交换在两个时钟上改变预测边际 .02233 和 .04137 logit。WMReward 384 条候选的精确分解中空间高频占损失 45.1%、占坐标 71.5%，时间 DC 占损失 51.0%、占坐标 25.0%。 | 频带角色取决于任务、层位、时钟和读出容量。两项前置条件未同时满足，未执行新的频谱加权候选重排。[频带完整报告和全表](spectral-utilization/report.md) · [独立频带干预](spectral-utilization/adaptation/report.md) |
| Physion++ 前缀校准、真实状态替换、速度及示范注入 | 660 个输入上小剂量干预令独立组几何 RMSE 1.041 → .990，配对下降 .0504 [.0205,.0803]。收益主要修正双世界共有偏差，世界间差异误差 .116 → .125，最终接触仅 28 个异标签对、增加一对；时间倒序同分。用示范校准斜率和曲率，去除原生曲率已可解释大部分附加结果。 | 同时记录绝对轨迹、双世界差、排序和原生读出头，防止把更小 RMSE 当作更好反事实判断。[小剂量](spectral-utilization/adaptation/dynamics/transfer/metric/physion-predictor-dose.md) · [视觉校准](spectral-utilization/adaptation/dynamics/transfer/metric/physion-visual-support.md) · [内部注入](spectral-utilization/adaptation/dynamics/transfer/metric/physion-support-injection.md) |
| Physion++ 摩擦、反弹、平台、质量碰撞 | 摩擦 28 对光流有序读出 76.8%，冻结 L40 同条件 50.0%，无序运动量 82.1%。反弹 23 对正确早期光流轨迹相对固定恢复系数改善 5.17 px [3.70,6.63]。平台与质量分支分别检验净空、障碍、响应、后验与归档冲突。去除重复相关轨迹后，一项质量碰撞联合更新相对四帧先验 Brier 仍低 .02230 [.00442,.04101]。 | 这些是公开模拟数据上的分机制证据。保留 RGB 物理读出优势和独立小样本限制。[摩擦与回弹](spectral-utilization/adaptation/dynamics/transfer/report.md) · [平台](spectral-utilization/adaptation/dynamics/transfer/metric/platform-joint-event.md) · [质量碰撞归档核查](spectral-utilization/adaptation/dynamics/transfer/metric/mass-relation-confirmation.md) |
| 自建同查询双世界 · 原生 Predictor | 192 个新种子、768 个世界，配准拆分相对联合编码在结果反转查询由 50.00% 到 57.31%，原生单世界分数 Brier .19988 → .14930。另一批 64 个新种子的 49 个翻转查询中，4 倍输入 79.59%，原生 54.08%、等范数倒序 69.39%、错配 23.47%；4 倍输出外推 76.53%。 | 证明固定查询可因视觉示范改变原生预测与排序。与等幅输出比较尚无确定的内部特有增益。[配准拆分](spectral-utilization/adaptation/dynamics/transfer/metric/mass-crossed-replication.md) · [等范数与独立复验](spectral-utilization/adaptation/dynamics/transfer/metric/mass-support-amplification.md) |
| 自建同查询双世界 · 无候选推演 | 同一批 64 个确认种子改用无候选端点，L28 原生响应读出 Brier .1013，查询先验 .1606，错配 .2854，RGB 观测几何 .0547。49 个翻转查询中 L28 的概率差方向均正确，两边绝对判断都对为 27/49。 | 支持视觉响应可供外部推演，也说明正确方向和两世界绝对判断不同。[无候选结果](spectral-utilization/adaptation/dynamics/transfer/metric/mass-candidate-free.md) |
| 自建组合、开放库与修正 | 两段 L28 示范使到达准确率 69.0% → 84.6%，错误示范后用实际运动修正 59.9% → 87.0%。两级组合和加法对到达准确率打平，位移交互 MAE 5.64 对 23.92 px。48 组新场景删两条边，分开更新发生概率与传递强度后 Brier .18166 → .12993，先撞者 83.33% → 97.22%。 | 受控条件下完整的知识获取、组合和修正。显式几何、力学算子和候选设计在实验中给定。不同场景的单独末端判断进步不等于学到通用组合规则。[组合](spectral-utilization/adaptation/dynamics/transfer/metric/composed-collision.md) · [开放库](spectral-utilization/adaptation/dynamics/transfer/metric/route-open-bank.md) · [独立 48 组](spectral-utilization/adaptation/dynamics/transfer/metric/route-witness-dynamics.md) |
| CoPhy 公开模拟衍生 | 71 布局的恢复系数二选一，L28 无示范、正确、错配分别 50.00%、69.72%、30.28%。用正确新观察修正错配到 71.83%，RGB 正确示范 100%。两段交互四选一 L28 36.27%，RGB 91.55%，L28 连续轨迹 RMSE 相对无示范反增 9.22 px。空间重采样和连续特征场未缩小主要差距。另 42 布局的连续编码实验中，原切分处的速度误差降低 6.28 px/s [3.72, 8.88]，四选一未增加。 | 视觉经验改变同查询预测的第二条模拟证据。RGB 明显占优，长轨迹和二／四选一区分报告。[CoPhy 官方发布](https://cophy.projet.liris.cnrs.fr/) · [恢复系数](spectral-utilization/adaptation/dynamics/transfer/metric/cophy-visual-restitution.md) · [两段组合](spectral-utilization/adaptation/dynamics/transfer/metric/cophy-visual-composition.md) · [运动场](spectral-utilization/adaptation/dynamics/transfer/metric/cophy-motion-field.md) |
| IntPhys 2 公开模拟衍生 | 关系图连续性 L8 56.67%、RGB 49.17%、L32 4.17%；持久性与不变性 L8 51.25%、RGB 42.92%、L32 10.00%。Solidity 的局部分组与关联修订使 L8 完整图 21.92% → 31.51% → 43.84%。同位置静态控制及 RGB 时序差分削弱单纯时序解释，主动查询净纠错未建立。 | 可作浅层表征和候选绑定的补充诊断。它是派生关系图任务，真实公开录像结论单独陈述。[图任务](../physical-latent-tta/continuity-witness/visual-graph/report.md) · [逐阶段修正](../physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/report.md) |
| 前置视觉 ICL、折纸、ARC/CVR/ComPhy | ARC-AGI-2 结构匹配干扰项下，V-JEPA 无示范四选一由 56.7% 到 29.3%。Wan 在原 ComPhy 派生的重排帧候选正确与打乱均为 75%。HowToChange 的 Qwen 正确视觉 28.9%、错配 31.3%。PurelandFold 13 条独立查询完整 DiT 折叠成功 0/13。 | 这些分支建立了强先验、错配示范、几何端点和数据来源的审计动机，未进入本线主结果。[早期完整归档](../Vision-to-Intelligence-overnight-2026-12-08.md) · [先验审计](../visual-knowledge-composition/prior-experience/results.md) |

## 四、论文可以怎么写

### 可做主结论

1. **测试时视觉示范能改善真实碰撞预测。** 固定同一个接触前查询，从另一段实际录像读取的受体响应，可改善群体先验下的短时和较远时点预测。两队列得到同方向结果，最终队列的独立评分器也复核了先验比较。主要数字用 83 条短期、54 条较远窗的共同输入比较，并披露 88/204 的前缀覆盖。错配应按类型分别列出。
2. **新到达的视觉观测可以修正已作出的预测。** 使用冻结 JEPA 形成的示范运动假设，将可见 RGB 位移作为新锚点。在相同观察预算下，修正优于静态保持及线性外推。可写成一种混合视觉推断闭环，报告冻结 backbone、旧定位校准、自动跟踪和外部动力学约束。
3. **可读信息、推理利用和最终决策是可分离的。** Physion++ 固定时钟和等范数干预给出表征可读性和输出敏感性的证据。同头／重拟合、原生／外部推演及错配干预显示这些性质可以分离。原生增益及其缺失都应写明具体队列和端点。

适合正文的英文表述：

> On held-out Physics 101 recordings, a frozen visual encoder selected and read motion from independently recorded demonstrations. Demonstration-conditioned forecasting reduced displacement error relative to a receiver-matched population prior. A subsequently observed position improved later forecasts when used to anchor the selected motion profile. The JEPA and RGB pipelines achieved similar aggregate accuracy on this protocol.

> On matched pre-contact Physion++ pairs, a frozen encoder exposed task-relevant information under a fixed observation clock. Equal-norm interventions changed the predictor's output margins, while end-task accuracy depended on the readout and on how the evidence was used.

### 适合作为补充或附录

- 受控同查询双世界的正确、错配、静态、倒序及等范数对照。给出任务标签依赖与干预的局部效应。
- 公开模拟的 CoPhy 纠错和自建多物体组合，实拍三体、弹簧、反弹、保龄球和积木的迁移结果及失败分母。
- RGB 与 JEPA 检索互换、位置读出、输入／输出干预、频带比较及评分器敏感性。把同一队列的重复实验明确标注为复跑、消融或事后诊断。
- WMReward 实现差异、离线改轴与留出不复现。可作为研究动机或复现附录。

### 现有证据覆盖不到的主张

| 主张 | 证据边界 |
| --- | --- |
| JEPA 普遍优于强 RGB，或者实拍的 32%／54% 是 JEPA 专属提升 | 完整 RGB 管线的配对区间包含零，部分任务 RGB 明显更强。实拍更新最有效的一臂使用 RGB 位置。 |
| 原生 JEPA 已能稳定读懂当前交互并利用正确示范纠错 | 公开模拟中的方向性操控成立，实拍原生分支未稳定区分正确与错配。不同读出头影响结论。 |
| 学到训练时从未见过的物理定律，或在任意物体、角度、接触机制间泛化 | 当前实验独立性指录像、校准物体或模拟种子。冻结模型的预训练覆盖未审计。主要实拍协议对固定机位、可跟踪和受体类别有要求。 |
| 高频偏置是推理失败的普遍原因，低通 Reward 已验证 | 频率结果依任务而变。DCT 分量反映 latent 网格，频谱加权重排未运行。 |
| 已在官方排行榜超过基线，或 WMReward 原论文有确定错误 | 真实数据来自官方归档，切点、任务和评分是衍生协议。MAGI 公开实现审计未重跑完整去噪，改轴排序提升未在留出复验。 |
| 当前实验已经确立方法新颖性 | 本报告核对实证主张。方法级的新颖性审查和正式投稿判断不在本次结题汇总内。 |

**适合用作论文主线的定位**是用真实视频显示视觉示范和后到视觉证据如何改变测试时预测，并用冻结表示、原生 Predictor、强 RGB 和外部推演定位差异。主表选 Physics 101 两批录像、两种评分器和等输入更新。机制主表选 Physion++ 固定时钟与等范数操控。其余数据用于解释何时可以迁移、何时只改善表征或几何而没有改善决策。
