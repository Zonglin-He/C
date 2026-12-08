# Vision to Intelligence · 一夜实验与方法总报告

**归档范围**　2026 年 12 月 7 日 18:00 至 12 月 8 日 08:38，台北时间。包括晚间的视觉技能、视觉证据和 WMReward，深夜的 Physion++、受控动力学与实拍，以及早晨的 IntPhys 2 续测。正文整理关键比较，附录逐项链接原始分实验。多个对照与复跑共用数据池，样本数按各协议计算。文档以截止时已保存的结果为准。

## 1. 一页结论

| 核心问题 | 当晚最关键的实测 | 结论范围 |
| --- | --- | --- |
| **Representation**　模型学到了什么 | Physion++ 固定时钟 L40 接触读出 **60.6%**，RGB＋光流 **49.3%**。139 个有效速度配对上，空间低频相对高频 **+19.4 pp**。 | 某些速度与接触信号可读。读出依赖层、时钟与任务。低频对最终接触的优势未跨时钟成立。 |
| **Utilization**　推理用到了什么 | 等范数定向轴交换改变冻结 Predictor 的接触边际。192 个新模拟种子上，171 个结果翻转查询的原生排序由 **50.00% 提到 57.31%**。 | 边际响应能够复现，决策与可读性仍随任务、输入组织和读出头变化。 |
| **Adaptation**　视觉能否参与纠错 | 受控碰撞用两份视觉经验 **69.0% → 84.6%**，错误第一段经验后用新运动 **59.9% → 87.0%**。Solidity 的 L8 完整图经分组、关联两步修订 **21.92% → 31.51% → 43.84%**。 | 碰撞组合使用显式动力学和校准，RGB 同算子仍更强。Solidity 的收益有事件类别限制，简单像素对照也有效。 |
| **典型负结果** | ECPI 的候选距离缩小 **52.1%**，最终判别没有改善。IntPhys 2 主动查询同样出现留出预测误差下降、完整图退化。 | 观测拟合、预测边际、候选选择和构造正确关系图是独立终点。 |

当前最完整的原型能从观察中估计物理响应，在新布局组合，再根据尚未见到目标结果时的新观察改写响应。冻结 Predictor 的独立受控实验说明视觉经历也能直接影响模型内部输出和一部分决策。实拍和跨类别结果仍需分别看。 [受控复验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-crossed-replication.md) · [组合原型](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/composed-collision.md) · [Solidity 关联](physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/report.md)

## 2. 你的方法 · Vision-Mediated Test-Time Inference

### 2.1 核心命题

让**当前观察到的图像、视频和视觉表征直接承担测试时计算**。预训练提供世界先验，当前示范提供关于这个世界的新证据。系统要能在同一个查询和相同候选上，因看见不同证据而改变决定。VLM 可以用来计算，规则来源应是眼前的视觉示范。只输出选项而不显示文字推理，仍无法判断模型内部是否使用语言语义计算。

你的 **Representation–Inference Mismatch** 假设把实验分为三层。

1. **表征充分性。** 同场景、同切点、同候选，分开看 RGB、光流、Encoder 层和 Predictor。严格验证前缀未包含目标接触。探针衡量标签能否从指定表征读出，允许读出容量、输入截止与场景先验作为对照。
2. **推理利用。** 固定模型和候选，从真实两世界交换已验证的视觉方向。比较等范数随机轴、等量背景、错空间、错角色、倒序。报告输入端操控幅度、预测端边际、候选差异与最终选择，避免只以 MSE 判断利用。
3. **测试时适配。** 以视觉实例读出对象、响应、方向、距离与时钟，再在当前查询构造假设。利用新增画面验证既有解释，必要时改写特定状态或作用边。正确、错配、重复和无示范条件要共享候选、容量及可见时间格。

若 \(Z=E_\theta(X)\)，实际决策只访问 \(Z\)，理论上可写为

\[
R(g_\theta\circ E_\theta)-R^\ast(X)
= [R^\ast(Z)-R^\ast(X)]
+ [R(g_\theta\circ E_\theta)-R^\ast(Z)].
\]

两项依次为 **Representation Gap** 和 **Inference Gap**。实验用读出、因果干预、外部算子与配对决策提供局部证据，真实最优 Bayes 风险没有直接测量。

### 2.2 运行中的三个版本

| 版本 | 知识取得 | 假设与更新 | 已实现的范围 |
| --- | --- | --- | --- |
| **冻结 Predictor 的视觉条件化** | 从其他布局观察响应，按可见角色、位置和入射方向配准示范与查询，再分别编码并组织 tokens。 | 预测未来、比较候选，或只用已观察时间格回验残差幅度。新增视觉证据改变冻结模型的输入或未来表征。 | 受控质量碰撞、Physion++ 前缀、实拍保龄球及积木。部分读出头在独立支持数据上事先拟合。 |
| **显式视觉动力学** | RGB 或冻结 token 给位置和运动。从示范估计响应及可能接触的作用边。 | 把响应与新布局结合，按可见证据更新一条边或一个物性参数，再推断同一查询。 | 摩擦、反弹、平台、两级碰撞、路径归纳。半径、接触推进规则和测量校准由实验给定。 |
| **视觉关系图** | 早、晚各四条匿名视觉流，每侧两个状态，有三种二对二分区。 | 枚举 \(3\times3\times2=18\) 个完整图。第三与第四观察核验前两次的假设。按分组、跨段关联与完整图逐步评分。 | IntPhys 2 连续性、持久性、不变性、Solidity，支持分组和读取控制实验。 |

**原生路径的一个已执行更新**以可见静止延续作锚点，加入同一冻结 Predictor 对真实和静止历史的预测差。两路时钟、对象空间与权重相同。

\[
Z_{\rm corr}=E_\theta(Q,\operatorname{repeat}(q_T))
+[P_\theta(Q)-P_\theta(\operatorname{repeat}(q_T))].
\]

另一版本把对齐的示范运动残差注入查询。等范数错通道、错位置、错时间以及直接复用示范都用于判断增益来自哪里。

**组合原型的一个已执行更新**在 A→B 与 B→C 两个独立片段估计响应 \(\eta_1,\eta_2\)，在新布局读取初次接触后的可行行程 \(F\)、物间距 \(g\) 与目标距离 \(d\)，使用到达余量

\[
h=\max(\eta_1 F-g,0)\eta_2-d.
\]

错示范后，新增可见运动位于第一次和第二次接触之间。只修正有直接观测的一段，不使用目标接触结果。另一个实验从示范自行读出作用边，但推进律仍由实验提供。

**关系图的一个已执行更新**对分区 \(p=(ij|kl)\) 构造局部视觉差 \(D_p=(z_i+z_j-z_k-z_l)/2\)。在 Solidity 中，先用 \(D_p\) 的短时差分估计结果分组。随后固定分组，由早段有方向的背景外观差 \(a\) 和晚段可见变化 \(b\) 的乘积提供关联方向。观测之间不一致时保留原关联。相同改选门槛下单独替换速度公式、像素变化和区域，检验究竟是什么带来纠错。

以上是共享研究框架下的几条已运行路线。频带校准是诊断，其中一部分变成了原生条件化实验。单一端到端系统的通用收益仍待独立验证。 [频带与更新协议](wmreward-reproduction/spectral-utilization/adaptation/protocol.md) · [动态残差](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-residual-transfer.md) · [关系图](physical-latent-tta/continuity-witness/visual-graph/report.md)

## 3. 晚间的视觉技能、视觉 ICL 和视觉证据

| 试验 | 实测及诊断 | 原始证据 |
| --- | --- | --- |
| 冻结生成视觉推理 Maze | 数据、名单与工程检查有记录。截止时开发和确认结果行为空，正式泛化门槛未评估。 | [协议](visual-test-time-reasoning/maze/protocol.md) · [结果状态](visual-test-time-reasoning/maze/summary.json) |
| VideoWorld 2 首轮 | dLDM 解码 13 个官方首段以及 553/737 帧完整 code 串。一个高保真首段用时 198.4 秒。280 个实验生成中，折纸正确组合相对交换顺序 **+27.4 pp**，反向相对正向 **+26.6 pp**，掩码 IoU **.414→.716**。积木顺序 −1.8 pp。合并单操作正确示范 35.7%，乱序 36.0%。单任务四段，八段均在公开训练缓存列名。AR 策略未完成原生复现。 | [首轮](spatial-skill-acquisition/results.md) |
| 独立折纸适配与两步组合 | 13 个 PurelandFold 独立查询，原生 codes 在粗解码相对乱序 IoU +.101，完整 DiT 差 +.007，区间跨零。两组都 **0/13** 合格折叠。Open-loop、Sequential、State-adaptive 三种两步均 **0/5**。9→29 张实拍帧使粗解码 IoU **.352→.494**，几何成功仍为 0/13。 | [独立几何与完整 DiT](spatial-skill-acquisition/geometry-round2/results.md) |
| 原生单步折纸 | 官方 codes **3/3** 可见首折。同场景 93 帧重新编码后，原阈值 **2/3**，第三例经掩码敏感性和可见动作复查。重新编码前缀保留 **110/112** 个位置，截取同样中段重新开始只保留 **7/112**。时序编码上下文影响代码。 | [正对照、29 帧与编码边界](spatial-skill-acquisition/native-execution/results.md) |
| HowToChange，Qwen3-VL-8B、DINO 和 RGB | 128 查询，Qwen 零样本 **23.4%**，正确视觉 **28.9%**，错配 **31.3%**，文字 **32.0%**，latent 适配 **27.3%**。同题 R5 DINO 与正确视觉 Qwen 均 **37/128**。42 组固定查询双世界皆对为 DINO **2/42**、Qwen **1/42**、核岭 **0/42**。VisualCloze 只见接口和调度预检，完整生成及盲评无已保存成绩。 | [三个 Pilot 与对照](visual-relation-pilots/results.md) |
| Visual Witness · TempCloze 派生 | Progression 真实结尾 **25/32**、错结尾 **17/32**。锁定候选首尾后开发 **20/32 对 6/32**，确认集 **21/48 对 14/48**，四选一区间跨零，正确候选相对单干扰项胜率差 **+20.1 pp [5.6,34.7]**。Alignment 真实结尾为 **3/32**。 | [分任务和视频复核](visual-witness/results.md) |
| 视觉证据预算、重复与互补 | 4 区域主动 **34/48**，随机和高不确定性 **33/48**，准确率区间跨零。NLL .837 对 1.097 和 1.071。重复相同证据没有改选；加互补区域，独立相加 **30/48→35/48**，条件协方差 **34/48**。实际逐区调用比全读取更慢。Qwen 全结尾 Direct 和短 CoT 均 **17/48**。 | [同预算、NLL 和逐区重放](visual-witness/results.md) |
| ECPI 真实 W1 重新条件化 | 开发 96，独立确认 64。54/64 四个候选预测误差同时降低，距离 **.01067→.00511**。近间隔四选一 **31/64→31/64**，远间隔 **30/64→25/64**。错误候选的平均预测误差降幅更大。 | [ECPI](visual-witness/ecpi/results.md) |

夜间设计继承了前一轮先验审计。ARC-AGI-2 的严格结构匹配四选一使 V-JEPA 无示范 **56.7%→29.3%**，与官方网格生成口径分开。Wan 在物理双世界的正确示范可移动候选边际 **.00103 [.00024,.00183]**，同一直接首选仍固定。 [前置视觉先验核查](visual-knowledge-composition/prior-experience/results.md)

## 4. WMReward 复现、公开代码审计与交互干预

**独立固定池正对照。** 24 场景×8 个公开 GeoPhys MAGI-1 24B 候选，冻结 ViT-G 官方 49 帧接口的原版 Q **62.77**，同池随机 **53.12**，Oracle **72.22**，相对随机 **+9.64 [3.69,16.65]** 分。120 帧 ViT-G 62.78，49 帧／120 帧 ViT-H 63.15／61.89。候选来自独立公开池，未取得原论文完整候选与 MAGI 去噪 A/B。 [原始分数、预算和指标归一化](wmreward-reproduction/results.md) · [病例](wmreward-reproduction/case-audit.md)

**余弦轴与运行入口。** 冻结预测张量的三个维度分别是 batch、token、feature。独立评分器沿最后一个维度，MAGI 的引导代码沿第二个维度。仅改轴的离线开发结果 **Q 47.46→55.28，+7.83 [2.08,14.78]**，IQ* 41.29→46.45。留出 24 场景 **56.97→56.43，−.54 [−8.57,6.51]**，仍有 13/24 改选。相同 120 帧导出错误使 5 秒变 15 秒。并行文件冲突、模式仍调用引导、seed 覆盖、V2V 路由、评分 fallback，以及 SMC 粒子噪声共享、评分时提前更新候选历史和归一化问题都有最小复现。有稳定的行为差异，暂无生成质量和留出平均增益的定论。 [固定版本、补丁与真实梯度](wmreward-reproduction/code-audit/audit.md)

| 48 场景×8 候选同池比较 | 归档 Q | IQ* |
| --- | ---: | ---: |
| 同池均选 | 55.20 | 49.16 |
| WMReward | 63.14 | 52.27 |
| SPAR / SPAR-base | 58.90 / 62.13 | 49.28 / 51.30 |
| MTR 原尺寸 / 720×480 | 59.45 / 63.18 | 49.58 / 53.37 |
| GeoPhys / GeoPhys+ / GeoPhys++ | 64.07 / 64.85 / 63.46 | 55.04 / 55.16 / 54.03 |
| 池内 Oracle | 71.44 | 64.48 |

GeoPhys+ 的样本均分最高，较 WMReward 的 Q 差 **+1.71 [−.87,4.53]**，IQ* **+2.89 [−.07,6.43]**。描述阈值 Q≥60 下，29 个场景有达线候选，GeoPhys+ 漏选 4 个，19 个候选池不达线。液体溢出与气球爆裂的预期事件分别 **0/8**。正式独立人评尚未回收，阈值用于描述候选空间。

**Evidence-Contrastive Reward。** 固定候选时三类历史 token-wise Q 分别为真实 **55.85**、变速反事实 **57.74**、首尾固定乱序 **56.55**。错误历史会提高预测误差，历史差分对排序的增量未成立。与 GeoPhys+ 融合的 Q 差 **−1.65 [−3.77,.04]**。MTR 对纹理输入尺寸敏感。 [全部候选、Oracle 及案例](wmreward-reproduction/evidence-specificity/report.md)

**Interaction-Conditioned JEPA。** 五场景、各两候选，比较 Full、移除 A、背景、无关区域和打乱 A 时间。边际 \(M=L_B(Y^-)-L_B(Y^+)\)。等预算的 A 特异性均值 **−.00028**，只有两场为正。真实时序相对打乱平均 **+.00197**，五种条件正确排序始终 **3/5**。多米诺的 A 特异性 +.00404，有效的局部案例与全池瓶颈分开。 [P0 与盲评](wmreward-reproduction/interaction-verification/report.md) · [五场景 P1](wmreward-reproduction/interaction-verification/p1-results.md)

## 5. Physion++ · 接触前表征与频带利用

| 阶段 | 结果与严格对照 |
| --- | --- |
| 真实未来和模型预测 | 60 个异标签的近接触窗口，L32 **90.0%**、L40 **86.7%**、RGB **71.7%**。更广的最终接触设置，条件 L40 **54.3%**、真实未来 **64.8%**、预测沿用真未来头 **51.6%**、重拟合 **58.2%**。在预测输出换入离线真证据，余弦边际变化但 512 次排序无翻转。 [初始三阶段实验](wmreward-reproduction/representation-utilization/report.md) |
| 事件对齐的前接触 | 200 对，距首次接触 4／16／32／64 帧。L40 **65.5／60.5／53.0／54.0%**，RGB＋光流 **69.0／62.5／61.5／55.5%**，预测重拟合 **67.5／60.5／56.5／57.5%**。L32 的 32 帧探索性读出为 65.5%。另有 58 对输入前未发生任何已记录的物体碰撞。事件对齐的近窗多数位于官方切点或之后。 [窗口和场景隔离](wmreward-reproduction/representation-utilization/precontact/report.md) |
| 固定官方时钟 | 官方切点前 4 帧，203 对。RGB＋光流 **49.3%**，Encoder L40 **60.6%**，Predictor 重拟合 **51.2%**，沿用 Encoder 头 **58.1%**。L40 较 RGB＋光流 **+11.3 pp [2.0,20.7]**。 |
| 等范数输入交换 | 两个事件对齐时刻合并，预测重拟合头的定向交换相对随机使边际降低 **.0420 [.0294,.0550] logit**。固定时钟为 **.0135 [.0038,.0229]**，沿用 Encoder 头为 .0204。固定时钟的二选一点估计 51.2→52.7%。 [逐组干预](wmreward-reproduction/representation-utilization/precontact/report.md) |

### 5.1 H1 · 频带中可以读出哪些信息

冻结 ViT-G 的 L8、L16、L24、L32、L40 和 Predictor，在完整 \(4\times16\times16\) token 网格做空间与时间的正交 DCT。Probe 匹配维数、能量和容量。245 条独立 readout 视频的 2,154 个窗口用于拟合，共提取 4,588 个窗口。官方固定时钟中，空间低、高频对速度的 \(R^2\) 分别为 **.789 和 −.285**，139 个速度配对的低减高 **+19.4 pp [7.9,30.9]**。同一低高差在最终接触上没有跨时钟复现。

| L40 等维等能 · 最终接触 | 低频 | 高频 | 低减高（pp，95% CI） |
| --- | ---: | ---: | ---: |
| 空间，官方切点前 4 帧 | 60.6% | 51.2% | +9.4 [−0.5,19.7] |
| 空间，事件前 16 帧 | 52.5% | 47.0% | +5.5 [−4.5,15.5] |
| 时间，官方切点前 4 帧 | 51.7% | 46.3% | +5.4 [−3.9,14.8] |
| 时间，事件前 16 帧 | 51.5% | 53.0% | −1.5 [−11.5,8.5] |

固定时钟的时间 DC 能量从 Encoder **57.17%** 到 Predictor **98.89%**。高频能量小仍可读一部分速度。频率作用于 latent 网格，和原始视频频谱的对应尚未验证。 [全层全任务表](wmreward-reproduction/spectral-utilization/full-results.md)

### 5.2 H2 · 频带方向是否传到 Predictor

线性边际可以精确按带写为 \(\sum_b(P_bw)^\top(P_b\Delta Z)\)，逐场景加和误差约 \(1.43\times10^{-6}\)。非线性 Predictor 另用实际干预测量。旧全轴的时间 DC 自然幅度干预在两个时钟相对匹配对照分别为 **.02233 [.00514,.03920]** 与 **.04137 [.01812,.06489] logit**。事件前 16 帧的时间高频在 Encoder 有效，预测端弱。同头 **53.0→40.0%**，重拟合 **55.0%**；小 MLP **50.5→40.0→56.0%**。预测重拟合的绝对区间仍跨机会线。

28 个独立刚体双世界以独立频带轴复验。在 Encoder 得到 **.88764 [.11554,1.66057] logit**，在预测完整头为 **−.00002 [−.00029,.00022]**。同一高频轴在旧固定时钟与 96 形变对的 Encoder 区间跨零。结果支持检查特定方向的传播，尚不足以推到整个时间高频。 [频谱干预](wmreward-reproduction/spectral-utilization/report.md) · [刚体与形变结果](wmreward-reproduction/spectral-utilization/adaptation/report.md)

### 5.3 H3 · WMReward 原生损失

单 token 单位归一化后，余弦损失等于差向量平方的一半，空间或时间 DCT 各自精确加回。重放 **48 场景、384 条候选、1,920 个窗口**，加和最大误差 **\(8.94\times10^{-8}\)**，原生选择全数一致。空间高频占损失 **45.1%**、坐标 **71.5%**，平均每系数 **0.63 倍均匀参照**。时间 DC 占损失 **51.0%**，占坐标 **25.0%**。前两阶段的门槛未同时通过，低通、高通、去 DC 等重加权的正式候选决策没有实验值。 [原生重放](wmreward-reproduction/spectral-utilization/report.md) · [逐候选频带分量](wmreward-reproduction/spectral-utilization/evidence/wm-bands.csv)

## 6. 前缀适配、接触时钟与物性分支

| 实验线 | 已证实 | 未通过的关键比较 |
| --- | --- | --- |
| 幕布前经历与自动读取 | 123 对开发集，接触从 **48.8→62.6%**。倒放同帧 **65.0%**，静态 **56.1%**。 | 用可见末端回验自动选片 **49.6%**，相同预算的顺序优势未成立。 [视觉适配](wmreward-reproduction/spectral-utilization/adaptation/report.md) |
| 回验前缀预测 | 660 条接触前视频。原 203 对可见 MSE **.89912→.89736**，独立 28 对 **.90571→.90444**，均胜错位置／通道／时间。 | 接触 **58.13→56.16%**（−1.97 pp [−5.42,1.48]）与 **57.14→60.71%**（+3.57 pp [0,10.71]）。角色交换 Encoder／Predictor 边际约 .0669／.0214 logit，直接差区间跨零。 [前缀校准及复算](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physion-prefix-calibration.md) |
| 接触时钟与空间锚点 | 54 个短期异标签对。L40 几何＋匀速 **38.9%**，冻结预测＋同时接触 **55.6%**，视觉锚点 **55.6%**，固定半幅 **59.3%**。离线真未来包络 **98.1%**。 | 到达同一区域与同一时间接触需分别检查。报告同时比较局部锚点、历史位置与相机射线。 [时钟](wmreward-reproduction/spectral-utilization/adaptation/contact-clock/report.md) · [归档复验](wmreward-reproduction/spectral-utilization/adaptation/contact-clock/replication.md) |
| 摩擦与反弹 | 摩擦 28 对，光流有序 **76.8%**、乱序 **55.4%**、无序总运动量 **82.1%**，L40 替换为 **50.0%**。另外 30 条视频里轨迹误差比固定阻尼低 **3.71 [1.86,5.96] px**。初次墙面反弹 23 组位置误差 **16.05→9.50 px**，逐视频接触 **54.3→73.9%**。 | 部分读出相对错配有效，真实三维响应、接触几何、扫掠、短窗和晚窗时钟对照产生不同结论。 [动力学综述](wmreward-reproduction/spectral-utilization/adaptation/dynamics/report.md) · [反弹](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-adaptation.md) |
| 平台、离地与净空 | 修正原推演与视频时钟的 2.25 倍重力尺度差，逐视频 **52.8→60.4%**。严格 53 对某条件正确早段 **75.5%**、错配 **41.5%**；62 条新视频显式推演 **62.9 对 46.8%**，同机制 RGB 62.9%。 | 候选搬运、入射速度、旋转、障碍类型、有效净空、正反序和后验校准分别有表。真实事件头、留出的时间格和离线 Oracle 口径不能混用。 [时钟](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-clock.md) · [独立 62 条](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-independent.md) · [联合接触与净空](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-joint-event.md) |
| 质量与碰后响应 | 初期 28 对，L28 质量强弱 **96.4%**，原接触排序 **35.7%**。修正时钟与位置后同查询换示范方向 **71.4%**。另 138 条新视频，回验的 L28 质量排序 **73.5%**，RGB **47.1%**，旧 L28 **55.9%**。 | Mass-Collision 归档 819 条中 7 组整段重复，固定切点与角色后 4 组标签冲突。去掉一条相交试验视频后，联合更新相对先验的 Brier 差仍 **−.02230 [−.04101,−.00442]**。 [质量经验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-contact.md) · [归档核查](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-relation-confirmation.md) |

## 7. 受控模拟 · 获取、组合与新证据纠错

### 7.1 独立种子的原生利用

192 个新种子、768 个世界，其中 96 种子同时改变隐藏质量、布局、速度和视角。查询逐像素相同，示范来自另一布局。171 个翻转查询在冻结 Predictor 的联合编码与配准拆分编码之间 **50.00%→57.31%**，差 **+7.31 pp [4.73,10.11]**。普通及联合偏移分别 **50.58→57.56%** 和 **49.41→57.06%**。两世界皆对 **1→25**，正确方向的边际 **86/171→169/171**，原有单世界预测头的 Brier **.19988→.14930**。

同批显式动力学中，只有查询 **.19980**、正确示范 **.08432**、错示范 **.37854**。加入目标接触前的真实新运动，错经验 **.20297**，同预算错配新观察 **.36288**。先验配正确后段观测可达 .13290。新观测能修订旧经验，旧错经验仍能阻碍更新。 [原生复验与视觉修订](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-crossed-replication.md)

### 7.2 组合、路径与对时

| 冻结 L28 · 两段碰撞的 384 个世界 | 最终到达准确率 | Brier ↓ |
| --- | ---: | ---: |
| 查询 | 69.0% | .22462 |
| 仅第一段 | 78.4% | .15729 |
| 仅第二段 | 72.7% | .19311 |
| 两段正确，显式两级 | **84.6%** | .10908 |
| 同响应，简单一阶加法 | 84.6% | .10709 |
| 第一段错配后，只修位置 | 59.9% | .33581 |
| 第一段错配后，再用真运动改响应 | **87.0%** | **.10114** |

两级与加法在二元准确率相近，四世界位移交互 MAE 是 **5.64 对 23.92 px**。真运动触发改对 115 个、改错 11 个。RGB 颜色跟踪下相同两级算子达 **98.7%**。在路径归纳中，视觉示范自行提供可见接触和响应关系，另一布局中追加观测把错示范的最终碰撞者从 **3.1% 修到 85.2%**（+82.0 pp [76.0,87.5]）。只替换路径的 192 对中仅 8 对翻转到达标签，最终到达 Brier 没有稳定改善。 [两段组合](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/composed-collision.md) · [路径归纳](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-induction.md)

独立 96 个种子的接触／绕过判别，配准的视觉差或预测残差 **50.0→100.0%**，直接复用配准示范晚段也达 100.0%，等范数倒序 95.8%。但真实／提前／延后的时钟三选一随机水平 33.3%，早轮残差 **18.8%**。查询几何对时后、保留原生锚点 **35.4%**，静止查询锚点结合该对时 **49.0%**。后补的定义核查用示范与查询两侧统一的几何接触口径，得到 **70/96（72.9%）**。该补验与预定比较分开报告。 [原生示范](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-native-evidence.md) · [残差迁移](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-residual-transfer.md) · [事件时钟与定义核查](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-event-clock.md)

## 8. 实拍迁移

| 数据／问题 | 实测结果 | 限制 |
| --- | --- | --- |
| Physics101 新表面反弹 | 63 条录像，三种表面的 L28 未来位置 MAE **.11474→.09247**。相对重复帧 **−.01604 [−.03500,−.00014]**，相对错运动 **−.08292 [−.14848,−.03870]**。RGB .08994。 | 新轨迹生成与直接重加权的差区间跨零。 [新表面](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physics101-held-surface.md) |
| MORPHEUS 与 Physics101 弹簧 | MORPHEUS 对不同真实运动分别校验位置和位移。45 条弹簧视频的特定彩色子集，真实后段相对重复位移少 **.00568 [.00152,.01295]** 的误差。共享假设路线上比较固定先验、延长观测和时序扰动。 | 收益依物体、颜色、观测长度和测量方式。 [实拍运动](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/morpheus-real-motion.md) · [弹簧](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physics101-spring-transfer.md) · [共享假设](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/visual-dynamics-mixture.md) |
| GS Physics 保龄球 | 131 段原始录像两个同步视角，局部动态残差的场景内排序 **57.93→69.28%**、**59.61→74.00%**。相对静止锚点 **+7.26／+6.95 pp**。 | 两相机共用同批场景。19 条官方测试上的 AP 分别下降 4.51、2.55 pp。 [双视角原始结果](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md) |
| GS 多物体、时钟与覆盖 | 纳入已运动球瓶及中继，真实首动命中 **17→28**；同预算 127 个候选，密集视觉与几何图命中 27 和 28。全池时钟 AP 相对原生 **+1.71 pp [−.67,4.05]**。 | 126 个参考事件中，仍有 78 个已检测及跟踪却未进入候选图。 [中继预报](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-relay-forecast.md) |
| GS 积木、三维身份和残差迁移 | RGB 原图候选回投 F1 **+1.64 pp [.63,2.66]**。跨视角核实同一对象 **374/392**，三维位置误差中位 **9.9 mm**。某四帧相机的残差比静止排序 **+12.81 pp [4.65,20.90]**。 | 31 个有效场景四视角合并 **+2.10 [−3.13,6.85] pp**。八帧或迁移到 Physion++ 的接触收益未稳定复现。 [多视角](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-multiview.md) · [残差复跑](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-residual-transfer.md) |

## 9. 早晨续测 · IntPhys 2 视觉关系图

单视频可能／不可能配对和匿名四视频的完整图是两个不同评估。每侧的四条视觉证据有 3 种二对二分区。两侧分组有 2 种关联方向，共 18 个完整图候选。前几轮使用连续性 60、持久性与不变性 120 个场景，再加入 73 个 Solidity，共 **253 场景、1,012 段原片**。这条线使用冻结 V-JEPA 2 ViT-H。

| 实验 | 主要结果 | 对照与定位 |
| --- | --- | --- |
| 相近视角和局部匹配 | 240 个持久性／不变性配对，原生滑窗 **46.67%**，JEPA 一对一 **52.92%**，同法 RGB **73.75%**。首尾 RGB **78.75→56.25%**（去首尾）。 | 端点与视角构成强线索；配对增益和完整图准确率分开。 [视角与端点](physical-latent-tta/viewpoint-witness/report.md) |
| 连续性：局部轨迹与平衡交叉 | L8 轨迹外观 **53.33%**、绑定速度 **50.00%**、错配速度 **56.67%**；布局外观 **73.33%**、正确方向 **70.83%**、错误方向 **71.67%**。公共视角交叉保方向 **75.00%**，灰度视角 **53.33%**。 | 等证据的平衡比较消去两侧各自的加性代价；物理方向的多种对照区间跨零。 [轨迹与交叉配对](physical-latent-tta/continuity-witness/report.md) |
| 从匿名状态构造图 | 两组初始观测的 L8 完整图连续性 **56.67%**、持久性 **60.83%**、不变性 **41.67%**，后两项合并 **51.25%**。正确第二份证据比错绑高 **15.83／11.25 pp**。 | 真实分组下关联方向两批均约 73.33%。第三组确认的净收益区间跨零。 [关系图](physical-latent-tta/continuity-witness/visual-graph/report.md) |
| 16 次主动视觉匹配 | 跨阶段主动查询相对初始 **−5.00／+1.67 pp**，多类主动 **−6.67／−1.67 pp**。同样查询用直接代价更新，两批均 **55.00%**。 | 随机、灰度优先、错绑、离线查询上限和原片按需重放均已核对。 [主动查询](physical-latent-tta/continuity-witness/visual-graph/active-report.md) |
| 重复观察、误差与等幅 | 第四组可见 MSE 下降约 **.1810／.2508**。16 匹配主动规则使完整图 **56.67→40.00%**、**54.17→43.33%**。给定正确分组时，两候选等幅使离线方向准确率从 **20.00% 到 58.33%**、从 **31.67% 到 50.83%**。两批沿用相同的 16 次查询后，完整图准确率均为 **50.00%**。 | 原规则允许一候选幅值接近零，弱证据下平方误差偏好零幅度。等幅纠偏有效，仍低于不更新的初始读出。 [重复观测与幅值审计](physical-latent-tta/continuity-witness/visual-graph/repeatability-report.md) |
| 遮挡选区与去均值 | 720 原片 2,160 张中间画面，24 等预算位置具有独立缺失／回现信号。L8 完整更新 **56.67→46.67%**、**51.25→37.50%**，第四组确认后 **54.17%／45.00%**。 | 持久性与不变性 RGB 去均值相对空间滚动 **+5.83 pp [.83,11.25]**，相对初始区间跨零。可检测遮挡与可用关联证据分开。 [遮挡条件](physical-latent-tta/continuity-witness/visual-graph/occlusion/report.md) |
| 匿名中段与端点绑定 | 720 视频的 10,080 张真实帧。中段运动权重区分可能／不可能的 AUROC **.517/.521**；顺序中段双端确认完整图 **51.67%／35.83%**。后者相对初始 −15.42 pp。 | 离线只保留真可能片段，给定分组方向分别 **+10.00／+13.33 pp**。同时给定真端点则为 100%，可以拆分片段筛选与端点归属。 [过渡路径](physical-latent-tta/continuity-witness/visual-graph/transition/report.md) |
| 支持画面的判别方向 | 给定正确分组，L8 固定时钟在连续性 **61.67→81.67%**，持久性／不变性 **57.50→70.83%**。锁定到 Solidity 73 场景是 **67.12→56.16%**。 | 初始 L8 两侧皆分对仅 38/60、72/120。RGB 第四组复核 **42.92→52.92%**，固定时钟区间跨零，Solidity 未复现。 [校准时钟与跨类别](physical-latent-tta/continuity-witness/visual-graph/discriminant-transport/report.md) |
| 用局部时序差分修订分组 | Solidity 晚段 L8 **50.68→67.12%**、RGB **41.10→76.71%**；完整图 **21.92→31.51%**／**20.55→36.30%**。RGB 同窗口同位置静态为 65.75%，差 **+10.96 pp [2.74,19.18]**；L8 同位置静态也是 67.12%。 | 时间错配保留多半收益。65 个剔除设计例的场景仍有完整图 +12.31／+15.38 pp。两侧都分对后，旧关联约 50%。 [253 场景全结果](physical-latent-tta/continuity-witness/visual-graph/temporal-state/report.md) |
| 固定时序分组后修订关联 | Solidity L8 **31.51→43.84%**，配对 **+12.33 pp [2.74,21.92]**，改对 11、改错 2。65 场景 **35.38→46.15%**，**+10.77 pp [1.54,21.54]**。交换早段证据方向后下降 **20.00 pp [7.69,32.31]**。 | 同覆盖的 L8 反转入射速度／像素变化均 **46.58%**，仅速度幅度 **47.95%**。RGB 同覆盖像素变化 **47.95%**。匀速外推没有独立增量证据。相同规则在其他 180 场景的净增益区间均跨零。 [主报告](physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/report.md) · [全部匹配覆盖率](physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/matched-evaluation.json) |

Solidity 的三阶段结果复用了同一批场景。分组与关联分别有配对统计。相对原始完整图的总变化可描述，不能把阶段区间拼作一个独立测试。原片核验方面，特征清单写入失败后重新解码 **11,520** 张画面逐像素核对，并重算 **288** 张冻结特征，逐项一致。关联实验的另一原片重放 104 帧一致，封存证据最大差为零。 [缓存与 GPU 重放](physical-latent-tta/continuity-witness/visual-graph/temporal-state/transfer-cache/gpu-replay.json) · [关联重放](physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/raw-replay.json)

## 10. 方法结论与主张边界

- **已有独立正证据。** 冻结模型可以使用视觉示范改变受控查询，且从已见的单次交互取得的信号能在新布局中组合。局部新增观察可以纠正错误经验。完整的显式版本含测量头、几何和动力学规则。
- **已经定位到的失配。** 相同知识可以在 Encoder 可读、在预测端同头变弱、重拟合后部分恢复。另一些试验呈现候选预测收缩或可见误差下降而选择变差，分别对应条件化、读出、候选状态构造与后验决策。
- **准确区分潜在替代解释。** 结构匹配会减弱 ARC 派生候选先验。实拍可见轨迹与隐含物性需要分别验证。Solidity 的同覆盖像素对照复现甚至超过局部匀速偏离。对当前证据可使用的描述是视觉线索能修正这一类别的分组和关联。
- **仍缺的证据。** 通用跨域增益、原生模型自行学出可组合物理规则、学习训练之外的操作技能、全套真人盲评及完整论文级新颖性均没有在这个窗口建立。实拍的场景内排序与官方 AP 需各自报告。

报告中的 pp 为百分点。Q、IQ* 为质量分数，Brier、MSE、MAE、NLL 越低越好。区间沿用各原报告的场景、视频、种子或环境簇配对口径。未写独立区间的观察只说明该次点估计。

## 11. 可复跑入口

| 任务 | 源码与完整协议 |
| --- | --- |
| 频带 Probe、物理方向干预、原生 WMReward | [协议和命令](wmreward-reproduction/spectral-utilization/protocol.md) · [全结果](wmreward-reproduction/spectral-utilization/full-results.md) |
| Physion++ 单视频证据更新、质量碰撞 | [Physion++ 单视频](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physion_visual_query.py) · [质量碰撞单世界](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass_visual_inference.py) |
| 两段组合、路径构造与事件时钟 | [两段经验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/composed_collision_query.py) · [路径归纳](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route_induction.py) · [原视频对时](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route_event_query.py) |
| 匿名视觉图、分组及关联 | [原片关系图](physical-latent-tta/source/intphys_visual_graph_query.py) · [时序状态](physical-latent-tta/source/intphys_temporal_state.py) · [局部证据关联](physical-latent-tta/source/intphys_obstacle_motion.py) · [同覆盖迁移](physical-latent-tta/source/intphys_obstacle_transfer.py) |
| 同目录原始汇总 | [已有夜间报告和原始索引](wmreward-reproduction/spectral-utilization/overnight-experiment-report.md) |

## 附录 · 当晚实验档案

下表按报告落盘时间排序。每行指向完整条件、配对结果和原始证据。摘录保留原报告的测量口径，可能来自一个代表性子比较。正文用于综合判断。协议和复现入口单列，避免将同一运行重复计为实验。

### A. 晚间视觉技能、视觉规则与证据

| 台北时间 | 分实验 | 原报告结果摘录 |
| --- | --- | --- |
| 12-07 18:51 | [从视觉示范获取空间技能：VideoWorld 2 首轮](spatial-skill-acquisition/results.md) | E4 正确顺序相对交换顺序为 +12.8 个百分点，探索性配对 95% CI [2.1, 23.9]。 |
| 12-07 19:05 | [独立折纸数据上的几何适配与视觉技能组合](spatial-skill-acquisition/geometry-round2/results.md) | 13 个查询来自不同原视频，配对区间在查询视频层面重采样。 |
| 12-07 19:31 | [VideoWorld 2 单步折叠执行复验](spatial-skill-acquisition/native-execution/results.md) | 第一帧和最后一帧与 V1 完全相同，code 数量从 92 变为 28，模型输出时长由 5.75 秒变为 1.75 秒。 |
| 12-07 20:06 | [HowToChange 真实物体变化 pilot](visual-relation-pilots/results.md) | 确认集中正确视觉示范相对零示范为 +5.5 pp，配对 95% CI [−3.1, +14.1]，相对错误示范为 −2.3 pp，95% CI [−9.4, +4.7]。 |
| 12-07 20:50 | [Visual Witness Inference 实验结果](visual-witness/results.md) | Progression 的真实结尾对交换结尾提升 25.0 pp，95% 配对 CI [+3.1, +46.9]，满足预设 P0 门槛。 |
| 12-07 21:00 | [ECPI · 真实结尾证据重新条件化](visual-witness/ecpi/results.md) | 近间隔主比较中，真实 W1 相对静态的四选一差为 0.0 pp，95% CI [−7.9, +7.8]，配对胜率差为 +0.5 pp [−4.7, +5.7]。 |

### B. WMReward、Physion++ 表征和频谱

| 台北时间 | 分实验 | 原报告结果摘录 |
| --- | --- | --- |
| 12-07 21:57 | [WMReward 实验结果](wmreward-reproduction/results.md) | 本地归一化原版分数与独立归档的逐候选平均绝对差为 1.05，场景内 Spearman 平均 0.978。 |
| 12-07 21:57 | [WMReward 视频病例复核](wmreward-reproduction/case-audit.md) | 前 8 个采样点供编码器作上下文，并且末尾几帧也可能因完整窗口要求而落在预测区间外。 |
| 12-07 22:10 | [WMReward 公开实现审计](wmreward-reproduction/code-audit/audit.md) | 修复后相对同池随机的原版 Q 差为 +2.16，95% CI [−4.29, 7.66]。 |
| 12-07 22:36 | [WMReward 固定候选池复验与视觉证据诊断](wmreward-reproduction/evidence-specificity/report.md) | Token-wise 下，真实历史相对速度反事实为 −1.88 分，配对 95% CI [−5.16, −0.02]，43/48 场景同选、5/48 降低。 |
| 12-07 22:50 | [匿名采样帧巡检](wmreward-reproduction/interaction-verification/evidence/visual-screen.md) | 完整条件和读数见原报告。 |
| 12-07 23:07 | [Interaction-Conditioned JEPA · 五场景 P1](wmreward-reproduction/interaction-verification/p1-results.md) | 相对移除 A，Full 把正、错候选误差平均降低 0.00243 和 0.00178。 |
| 12-07 23:07 | [WMReward 固定候选池的事件级核查](wmreward-reproduction/interaction-verification/report.md) | 完整条件和读数见原报告。 |
| 12-07 23:21 | [冻结 JEPA 的表征充分性与推理利用](wmreward-reproduction/representation-utilization/report.md) | 仅保留官方切点相同的 206 组后，线性结果依次为 66.0%、51.9%、57.8%。 |
| 12-07 23:31 | [冻结 JEPA 的接触前表征与利用](wmreward-reproduction/representation-utilization/precontact/report.md) | 两处与 RGB 加光流的配对差分别为 −3.5 和 −2.0 个百分点，区间均覆盖零。 |
| 12-07 23:54 | [JEPA 的频带读出与推理利用](wmreward-reproduction/spectral-utilization/report.md) | 姿态的空间 DC 总体 R² 为 0.201，姿态确有差异的配对排序为 50.0%。 |

### C. 视觉适配、接触时钟、模拟与实拍动力学

| 台北时间 | 分实验 | 原报告结果摘录 |
| --- | --- | --- |
| 12-08 00:07 | [JEPA 频带传播与纯视觉测试时适配](wmreward-reproduction/spectral-utilization/adaptation/report.md) | 相对原始预测、等预算平均和倒放对照，回验选择的胜率差依次为 0.81 [-5.69, 7.32]、-7.32 [-15.45, 1.63] 和 -4.07 [-8.94, 0.81] 个百分点。 |
| 12-08 00:18 | [用早期状态转移校准冻结 JEPA](wmreward-reproduction/spectral-utilization/adaptation/dynamics/report.md) | 最大逐 token 时间均值偏差 7.63e-06，正交对照的最大扰动范数绝对差 3.81e-06。 |
| 12-08 00:24 | [从早段观察到第二次交互的轨迹预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/report.md) | 8 对留出上的绝对判断仍为 50%，配对排序的提高没有同步变成固定阈值下的识别收益。 |
| 12-08 00:39 | [用第一次反弹的视觉经验修正第二次推演](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-adaptation.md) | 同切点 12 对中后一差为 1.08 px，区间 [−0.06, 2.49]。 |
| 12-08 00:39 | [从可见状态到交互预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/report.md) | 相对图像平面轨迹，8 组正负配对上的绝对收益为 +18.8 pp（95% 配对 bootstrap CI [6.3, 37.5]）。 |
| 12-08 00:46 | [由冻结 JEPA 的 token 提取反弹证据并推断接触](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/token-motion.md) | 其中 L28 驱动的修正相对本支原生预测提高 26.1 pp（95% CI [8.7, 43.5]），相对等范数正交方向提高 23.9 pp（[8.7, 41.3]），与错配支持的差为 −2.2 pp（[−6.5, 0.0]）。 |
| 12-08 00:52 | [冻结 Predictor 如何利用已观察的物理经历](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/predictor-utilization.md) | 留出中，追加正确经历与换内容的逐视频位置差为 −0.0015 px（95% CI [−0.043, 0.042]），都答对相同数量的接触。 |
| 12-08 00:57 | [滑动摩擦的新样本复验与动力学读出](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/friction-replication.md) | 主要 L16 端点相对固定基线的变化为 −11.1 pp（95% CI [−38.9, 11.1]）和 −7.1 pp（[−21.4, 0.0]）。 |
| 12-08 01:00 | [从视觉减速曲线推断接触](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/friction-profile-transfer.md) | 逐视频准确率上，L28 距离曲线换成错配后有 2/18 条改变决定，净变化为 0 pp。 |
| 12-08 01:03 | [摩擦接触推演中的状态与几何误差](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/friction-bottlenecks.md) | 双世界上联合替换的配对收益为 +11.1 pp（95% CI [0.0, +27.8]）。 |
| 12-08 01:06 | [用已观察反弹选择测试时推演模型](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/elastic-selfcheck.md) | 与始终使用匀速模型相比，三批接触变化为 +2.1、0.0、+4.2 pp，区间均含零。 |
| 12-08 01:13 | [校准视频时钟后的平台反弹推演](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-clock.md) | 另 10 对没有组内正负分歧，L28 逐次反弹的正确、错配与固定准确率为 95%、90%、90%，该批可用于时钟检查，接触结果受布局捷径影响。 |
| 12-08 01:13 | [早期反弹经验如何改变平台场景的接触判断](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-transfer.md) | 在 53 组同切点、接触结果相反的双世界中，由冻结 V-JEPA 2 L28 读出的早期反弹曲线，使接触配对排序达到 75.5%。 |
| 12-08 01:18 | [从双物体碰撞中读取质量并迁移到后续判断](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-contact.md) | 离线将实际可见的查询位置及尺寸替入，保留初版 L28 经历，接触准确率从 50.0% 变为 62.5%。 |
| 12-08 01:22 | [平台反弹的独立视频复验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-independent.md) | 在 62 条此前未用的公开 readout 视频上，修正物体跟踪后，同一查询使用自己的早期反弹，显式推演的接触准确率为 62.9%，使用错配经历为 46.8%，配对差 +16.1 个百分点（95% CI [4.8, 29.0]）。 |
| 12-08 01:27 | [冻结 JEPA 的物体证据搬运](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-relocate.md) | 严格双世界上的正式配对排序从 56.6% 变为 62.3%，直接差为 +5.7 pp [−1.9, 15.1]。 |
| 12-08 01:32 | [从碰撞前的视觉表征预测下层离地响应](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-impact.md) | 晚切点上，正确 Predictor 接触状态相对错配的接触准确率差为 +3.9 [-0.8, +8.6] 和 +8.1 [+0.0, +17.7] 个百分点。 |
| 12-08 01:37 | [用冻结 JEPA 读出的障碍几何改善接触推演](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-geometry.md) | 例如 128 条上，错误布局干预让同一路径的接触判断从 70.3% 到 57.8%，先前 62 条上反而从 61.3% 到 71.0%，配对区间跨零。 |
| 12-08 01:41 | [用可见物理证据选择候选轨迹](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-hypotheses.md) | 在最新 62 条上，L28 条件分布的 Brier 为 0.205，锁定的等分先验为 0.224，配对差 −0.0188，95% CI [−0.0469, 0.0087]。 |
| 12-08 01:46 | [用时间顺序验证视觉物理候选](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-motion-order.md) | 两者直接配对差为 41.1 个百分点 [34.7, 47.5]。 |
| 12-08 01:53 | [用时间有序的潜在候选补全可见帧](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-candidate-verification.md) | 四倍增益得到 0.1683，准确率由 69.4% 到 75.8%，对应准确率差 +6.5 pp [−3.2, +16.1]。 |
| 12-08 01:57 | [从已经观察的反弹修正下一次离地速度](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-release-adaptation.md) | 固定时钟下 L28 先后差相对只用几何的材料排序差为 −1.0 pp [−7.0, +5.0]，相对等范数错配为 −3.5 pp [−9.5, +2.5]。 |
| 12-08 02:02 | [从多次可见反弹更新物理候选](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-repeat-adaptation.md) | 在此前最近的 92 条中，正确后段比错配在材料排序和离地 CRPS 上的直接差为 +22.2 pp [4.4, 40.0] 和 −0.000681 [−0.001313, −0.000208]。 |
| 12-08 02:09 | [视觉证据与物理候选分布](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-joint-evidence.md) | 全体候选都给出同一接触结论的比例从 19.7% 降至 2.7%。 |
| 12-08 02:13 | [分解反弹响应与障碍通过](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-response-transport.md) | 在最新 88 条上，同时代入真实入射和响应，将准确率从 61.4% 提高到 67.0%，Brier 却从 0.26995 增至 0.27884。 |
| 12-08 02:19 | [障碍接触前的事件读出与碰后分支](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-gate-branches.md) | 正确增量相对同量级错配使障碍排序提高 +9.6 pp [1.1, 18.1]，相对原 Predictor 提高 +7.4 pp [0.0, 14.9]，相对 RGB 的差值为 +3.2 pp [−6.4, 11.7]。 |
| 12-08 02:22 | [接触前推演到近障碍状态](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-near-gate-trajectory.md) | 三时间间隔 Predictor 相对等范数错配的配对差为 0.0 pp [−14.3, +14.3]，相对单间隔为 +7.1 pp [−1.8, +17.9]。 |
| 12-08 02:27 | [联合预测障碍接触时钟和相对净空](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-joint-event.md) | 只用预测的两轴净空和布局做条件读出，最终 Encoder 的碰后配对仍为 46.4%。 |
| 12-08 02:31 | [相对净空排序和事件时钟](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-relative-clearance.md) | 对每对视频，在两者均尚未撞障碍的最后共同相对时间重新读取模拟器真值，吻合率为 95.2% [91.7%, 98.2%] 和 80.0% [67.5%, 92.5%]，对应 168 和 40 个可区分配对。 |
| 12-08 02:37 | [从可见碰撞回验物性并推演第二次接触](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-impulse-transfer.md) | 在 138 条此前未使用的公开视频上，冻结 V-JEPA 2 L28 经测试时运动回验后，质量高低配对排序为 73.5%。 |
| 12-08 02:42 | [接触前相对几何与视觉经历的利用](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-relative-geometry.md) | 仅按接触结果相反的 34 对比较，L28 回验相对固定冲量为 +8.8 个百分点［−14.7，32.4］。 |
| 12-08 02:46 | [长时视觉证据能否改善接触决策](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-curve-confirmation.md) | 接触排序为 64.3%，固定冲量为 50.0%，但概率误差 Brier 为 0.2328，高于固定冲量的 0.2152。 |
| 12-08 02:50 | [从冻结视觉特征细化物体位移并推演接触](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-trajectory-readout.md) | 以第一阶段头 7 帧为运动原点，比较实际第一次碰撞后 17、25、33 帧，69 对上目标位移误差从 10.74 降至 7.33 px，差 −3.41 px［−4.62，−2.25］。 |
| 12-08 02:54 | [视频内定位细化的跨事件验证](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/friction-template-transfer.md) | 用同一已观测片段的后段重新识别目标并沿时序回溯，在 104 条归档视频上把位移误差从 90.87 降到 16.54 px。 |
| 12-08 02:59 | [恢复查询状态后，滑动经历能否参与接触推演](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/friction-query-state.md) | 新批原 L28 查询的配对排序为 83.3%，加入经历后为 75.0%，逐视频准确率从 68% 到 70%。 |
| 12-08 03:02 | [用后续视觉证据校验运动假设](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/visual-law-replay.md) | L28 的正确核验相对前段初选差为 +0.07 px，95% CI [−0.41, +0.57]。 |
| 12-08 03:06 | [用可见运动修正冻结视觉状态](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/visual-state-transport.md) | 预测与真实双世界位移差方向的一致性从 66.1% 变为 65.5%，差值区间含零。 |
| 12-08 03:11 | [从速度修正到接触前推演](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/visual-contact-transport.md) | 反弹旧集合正确流相对原速度差为 −.0428 [−.0694, −.0215]，逐组准确率从 48.9% 到 53.2%，差值区间包含零。 |
| 12-08 03:14 | [从穿线判据到整段接触扫掠](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-swept-contact.md) | 新增集合中使用原水平速度时，正确经历将纵向轨迹误差从 43.90 降到 29.40 px，配对下降 14.50 px [7.90, 20.77]。 |
| 12-08 03:17 | [可见反弹信息的特异性检验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-metric-contact/confirmation/rebound-controls.md) | 完整条件和读数见原报告。 |
| 12-08 03:21 | [从可见地垫与反弹恢复三维状态](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-metric-contact.md) | 固定的先前观察中位反弹与原固定先验同为 0.3715，因此这两个固定对照在本批结果相同。 |
| 12-08 03:24 | [从反弹系数到碰壁出射速度](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-phase-contact.md) | 只换出射速度的直接 Brier 改善为 .1444，95% CI [.0553, .2391]。 |
| 12-08 03:30 | [碰壁后的联合不确定性与接触推理](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-uncertainty.md) | 80% 区间在三轴位置上的实际组覆盖分别为 72.1%、79.9%、72.3%，三轴速度为 75.3%、66.4%、70.3%。 |
| 12-08 03:34 | [用相机射线重读反弹经历](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-constrained-replay.md) | 95% 区间分别为 [−.0476, +.0265] 和 [−.0483, +.0272]，差值取新减旧。 |
| 12-08 03:38 | [用可见后续帧核验反弹假设](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-visual-witness.md) | 21 条种子留出上，核验更新相对仅提议的 Brier 差为 −.0128 [−.0278, −.0015]，整段更新的差为 −.0465 [−.0883, −.0076]。 |
| 12-08 03:41 | [冻结特征场能否改善反弹假设核验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-field-evidence.md) | 64 条开发视频中，空间场相对等宽单点的 Brier 差为 −.0304 [−.0593, −.0093]，KL 匹配后差收窄至 −.0089 [−.0168, −.0022]。 |
| 12-08 03:45 | [从墙面反弹迁移到质量碰撞](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-field-transfer.md) | 在 82 条上，冻结起点加完整场使冲量 MAE 相对固定值下降 .0869 [.0107, .1629]，接触 Brier 差为 +.0349 [−.0092, +.0776]。 |
| 12-08 03:50 | [质量碰撞的起点候选修正](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-geometry-repair.md) | 原方法的初始投影位置误差为 48.1 px，冻结单起点为 23.0 px，模板细化为 22.5 px。 |
| 12-08 03:58 | [在原始视觉射线上核验质量碰撞状态](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-ray-state.md) | 对所有 19 条的所有起点验证了几何精确性，最大回投误差为 5.7×10⁻¹⁴ px。 |
| 12-08 04:01 | [从视觉证据后验到接触决策](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/visual-evidence-posterior.md) | 重复计权使质量碰撞的 80% 后验区间覆盖从 54.4% 降到 49.7%，配对差 −4.7 个百分点 [−9.3, −0.2]。 |
| 12-08 04:03 | [接触推演中响应与查询几何的独立作用](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-query-posterior.md) | 种子加权的名义 80% 后验区间覆盖率为 54.4% [48.1%, 60.8%]。 |
| 12-08 04:07 | [用后续可见帧核验接触前假设](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-query-witness.md) | 后段冻结定位的逐片平均位置误差中位数为 9.07 px（224×224 像素坐标）。 |
| 12-08 04:11 | [固定接触几何，交换首次视觉响应证据](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-source-evidence.md) | 313 条开发档案有 57 对，原强度下 L28 / 同网格 RGB 的胜率为 71.9% / 54.4%，在等强度下为 64.9% / 57.9%，配对差区间跨零。 |
| 12-08 04:13 | [双世界中的响应证据、查询几何与排序](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-pair-contrast.md) | 共享几何时，正确 L28 相对等幅交换的排序差在开发和复验分别为 +29.8 pp [16.7, 75.0] 和 +35.3 pp [0.0, 71.4]。 |
| 12-08 04:18 | [首次视觉经验的帧序进入了接触判断吗](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-input-order.md) | 开发与另一批的排序分别基于 15 和 34 个结局相反的对，保守区间按所有共享种子的连通分量算。 |
| 12-08 04:22 | [碰撞附近的帧序与跨阶段证据](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-impact-window.md) | 原强度复验中，固定跨阶段组合排序答对 27/34（79.4%），纯晚段为 25/34（73.5%）。 |
| 12-08 04:25 | [跨阶段的视觉证据能否迁移到反弹？](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-phase-window.md) | 只看 64 条种子隔离视频，固定先验的跨窗相对晚窗在后续响应 CRPS 上为 +.00088 [−.00212, +.00396]，Brier −.00270 [−.01918, +.01266]。 |
| 12-08 04:28 | [用接触前的视觉定位修正反弹假设](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-anchor-revision.md) | 首次响应最大后验候选的绝对误差有 176 例下降、212 例上升，其余相同或无首次响应标注。 |
| 12-08 04:30 | [用独立的后续观测核验反弹配准](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-phase-state.md) | 自适应相对共享偏移将独立核验中心误差降低 2.405 px [1.854, 3.058]，相对等权降低 .596 px [.407, .818]。 |
| 12-08 04:34 | [用冻结特征的相对位移推演物理响应](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/relative-motion.md) | 等强度位移重建误差相对绝对路径在反弹与质量碰撞分别降低 .054 px [.034, .077] 和 .045 px [.014, .080]。 |
| 12-08 04:37 | [碰撞前到稳定后的相对位移](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-span-motion.md) | 按视频计算的有向配对位移范数中位数，在跨阶段为 10.64 px，短窗口为 1.97 px，纯晚窗为 0.026 px。 |
| 12-08 04:42 | [用三物体关系更新接触前的查询几何](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-joint-query.md) | 布局准确率由 91.05% 降至 83.95%，配对差 −7.11 pp [−11.70, −3.00]。 |
| 12-08 04:46 | [用接收物入画情况修正接触前几何](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-censored-query.md) | 在独立 139 条新种子的四加四比较，L28 相对提议差为 −.00979 [−.02441, +.00469]。 |
| 12-08 04:51 | [从连续视觉轨迹生成接收物的三维假设](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-receiver-ray-hypotheses.md) | L28 核验相对同一候选先验使 Brier 上升 0.06689，按种子配对的 95% CI 为 [0.03281, 0.10197]。 |
| 12-08 04:57 | [从接收物轮廓到深度与接触推演](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-receiver-scale.md) | 可读轮廓样本中，绝对深度误差从只用中心的 0.30913 降至 0.27539，配对差 −0.03375，95% CI [−0.06630, +0.00017]。 |
| 12-08 05:00 | [用接触前视觉恢复被撞物的三维位置](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-actor-origin.md) | 固定 L28 中心查询几何，正确首次交互证据相对等 KL 的错配证据使全池 Brier 下降 0.02786 [0.01487, 0.04212]。 |
| 12-08 05:05 | [用独立视觉片段核验接收物的联合状态](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-receiver-joint-witness.md) | L28 加宽度相对同一候选先验的全池 Brier 差为 +0.04069，95% CI [0.00908, 0.07321]。 |
| 12-08 05:07 | [用视觉观测修正决定接触的相对坐标](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-contact-coordinates.md) | 在 104 条校准种子不重合的场景中，相对直接读出的下降为 0.04069 [0.01093, 0.06883]。 |
| 12-08 05:15 | [Mass-Collision 归档筛查与未用视频复测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-relation-confirmation.md) | 全池联合更新相对四帧先验的配对 Brier 差为 −0.03848，95% CI [−0.20194, +0.11507]，相对八帧直接的差为 −0.06255 [−0.18673, +0.03238]。 |
| 12-08 05:19 | [从首次碰撞读出响应，再结合新布局预测接触](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-crossed-collision.md) | 原生 Predictor 加入正确经验后，平均候选余弦误差边际改善 +0.0000438 [0.0000222, 0.0000657]，准确率只比等长静态对照提高 +0.54 pp [0.00, 1.72]。 |
| 12-08 05:27 | [JEPA 视觉证据的输入与决策](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-crossed-utilization.md) | 配准加拆分相对原镜头联合编码提高 3.80 个百分点，95% CI [+1.01, +6.99]。 |
| 12-08 05:33 | [冻结视觉推断的独立复验与现场修正](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-crossed-replication.md) | 冻结预测读出在新种子上的配对方向为 170/171。 |
| 12-08 05:37 | [用新增视觉运动检验旧经验的适用性](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/mass-visual-reliability.md) | 各条件与不同匹配比例的结果均已记录，95% 区间按种子成组抽样。 |
| 12-08 05:41 | [真实视频中的运动读出与未来推断](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/morpheus-real-motion.md) | 完整条件和读数见原报告。 |
| 12-08 05:44 | [用实时视觉观测修正跨表面的反弹推断](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physics101-surface-reasoning.md) | 冻结 L28 的新增位移相对跟踪读出误差为 5.48 像素。 |
| 12-08 05:47 | [新表面上的视觉轨迹生成与修正](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physics101-held-surface.md) | 重复帧对照额外编码两份第 3 帧，错配对照则把第三项换成同一物体在另一表面的真实可见位移。 |
| 12-08 05:51 | [实拍弹簧中视觉经验的获取与振动预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physics101-spring-transfer.md) | 原位置头相对自动跟踪的位移 MAE 为 9.81 像素，而可见轨迹围绕各自平均位置的偏差中位数为 4.19 像素。 |
| 12-08 05:54 | [实拍视频中的共享动力学假设推断](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/visual-dynamics-mixture.md) | L28 可见位置的平均测量误差为 3.70 像素。 |
| 12-08 05:57 | [用已观察视频核验动力学假设](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/visual-dynamics-prefix-check.md) | 主要评价未来纵向位置 MAE、同一观测下的配对差及按物体分组的 95% bootstrap 区间。 |
| 12-08 06:03 | [从接触前表征到接触时刻推断](wmreward-reproduction/spectral-utilization/adaptation/contact-clock/report.md) | 换成最新八帧估计速度，真实几何的短期胜率为 60.2%，该探索性结果的区间为 [50.0%, 70.4%]。 |
| 12-08 06:06 | [Physion++ 视觉锚点校正的归档复验](wmreward-reproduction/spectral-utilization/adaptation/contact-clock/replication.md) | 真实当前锚点在相同原生位移下改善了排序，较视觉锚点的配对收益 +25.0 pp [2.1, 47.9]。 |
| 12-08 06:10 | [从局部视觉证据修正接触预测的锚点](wmreward-reproduction/spectral-utilization/adaptation/contact-clock/local-anchor.md) | 等权平均热图的三维 MAE 为 .7707、胜率 58.3%，相对纯 L40 为 +2.1 pp [−4.2, +8.4]。 |
| 12-08 06:14 | [用同一可见前缀的历史状态校正接触锚点](wmreward-reproduction/spectral-utilization/adaptation/contact-clock/temporal-anchor.md) | 正确时序相对逆序的胜率差为 +8.3 pp [0.0, 18.8] 和 +1.9 pp [0.0, 5.6]，Brier 反而较高。 |
| 12-08 06:14 | [相机射线及定位不确定性用于测试时接触推断](wmreward-reproduction/spectral-utilization/adaptation/contact-clock/ray-anchor.md) | 完整软约束相对局部锚点的排序增益为 +14.6 pp [2.1, 29.2]，三维 MAE 差 −.0404 [−.0719, −.0088]，Brier 差 −.0143 [−.0334, .0029]。 |
| 12-08 06:18 | [两段视觉经验的组合与局部修正](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/composed-collision.md) | 冻结 L28 的两级计算相对仅查询的 Brier 差为 −.11554，95% CI [−.13754, −.09320]。 |
| 12-08 06:22 | [从视频推断碰撞路径，并用另一布局的观测修正](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-induction.md) | 冻结 L28 从孤立示范判断 AB 边是否有效的准确率为 93.75%，95% CI [90.10%, 96.88%]。 |
| 12-08 06:35 | [用静止反事实校正冻结 JEPA 的真实视频预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-counterfactual.md) | 原生未来概率相对初始几何的 Brier 差为 +.02557，95% CI [+.00421, +.04681]。 |
| 12-08 06:41 | [从实拍堆叠中的支撑关系检验视觉推理](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-stacks.md) | 第 3 帧截止时，加入原生未来以后，组合相对几何加当前观测的 Brier 差为 −.00574，95% CI [−.01147, −.00037]，属于附加配对分析。 |
| 12-08 06:45 | [原图中的对象发现、修正与运动预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-rgb-only.md) | 在第 3 帧截止、使用回投候选时，当前视觉读出相对二维几何的事件 AP 差为 +.0874，95% CI [.0037, .1610]。 |
| 12-08 06:49 | [多视角原图里的对象同一性、三维位置和运动推断](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-multiview.md) | 对已经建立对应的对象进行等权预测融合，原视角的 JEPA Predictor AP 从 .338 降到 .310，差值 −2.86 pp，场景配对 95% CI [−7.56, +2.68]。 |
| 12-08 06:52 | [跨视角证据在冻结 JEPA 预测中的利用与独立场景验证](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-view-transport.md) | 独立组的 66.0° → 102.7° 方向是探索性例外，两个差值的未校正区间分别为 [+.03, +4.37] 和 [+.29, +6.51]，其目标视角基线 AP 为 4.85%。 |
| 12-08 06:56 | [用已见时段回验跨视角的 JEPA 预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-view-reliability.md) | 在短片组，回验选对 13/16 个冲突配对，来自 5 个物理场景，按场景平均为 80.8%。 |
| 12-08 07:00 | [实拍保龄球上的跨视角视觉回验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-multiview.md) | 在 RGB 主方向，112.33° 组的场景内配对判别率相对单视角为 +0.38 pp，95% CI [−6.34, +7.20]，相对错配可靠度为 −0.22 pp，[−6.10, +5.37]。 |
| 12-08 07:03 | [保龄球的桌面坐标审计与三维交互预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-next-contact.md) | 相对反向球瓶的差值为 −.78 pp，[−6.30, +4.17]。 |
| 12-08 07:03 | [GS Physics 实拍保龄球中的视觉表征与后续运动预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-real.md) | L28 匹配邻居相对几何赋权的 Brier 差为 −.00023，95% CI [−.00328, +.00260]。 |
| 12-08 07:06 | [从实拍双视角提取的交互特征是否改善冻结 JEPA](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-visual-readout.md) | 留出组辅助视角的前向头，整体 AP 相对原生 JEPA 上升 3.71 pp，95% CI [+.65, +8.52]。 |
| 12-08 07:09 | [已运动球瓶的重新定位和首动预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-relocalization.md) | 留出组已运动球瓶中，30 mm 内的有效覆盖从 8.72% 提升到双视角的 33.49%，再到带单视角补点的 41.74%。 |
| 12-08 07:13 | [定向编辑运动球瓶的可见表征](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-sender-intervention.md) | 留出组的辅助相机中，放大运动球瓶相对原生的场景内判别率提高 2.12 pp，95% 场景配对区间 [+.35, +4.49]。 |
| 12-08 07:18 | [同查询双世界中的原生 JEPA 视觉示范推断](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-native-evidence.md) | 场景是配对 bootstrap 的抽样单位，以下区间均为 95%。 |
| 12-08 07:22 | [用已观测示范的预测残差修正 JEPA 的未来表征](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-residual-transfer.md) | 显式图像合成在同样两种偏移下达到 57/96，95% CI [49.0%, 68.8%]，相对同一评分下直接复用高 40.63 个百分点 [31.25, 50.00]。 |
| 12-08 07:30 | [把视觉示范的运动迁移到查询的事件时钟](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/route-event-clock.md) | 整体上，对时示范运动提高原生未来的正确时钟 13.54 pp，95% 配对 CI [1.04, 25.00]。 |
| 12-08 07:35 | [把视觉事件时钟迁移到 GS Physics 实拍保龄球](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-event-clock.md) | 固定单示范时，对时相对未对时修正 5 条、退化 0 条，差值 +50 pp，场景 bootstrap 95% CI [20, 80]，精确双侧配对检验 $p=.0625$。 |
| 12-08 07:39 | [实拍保龄球的交互候选和时钟条件化首动预测](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-relay-forecast.md) | 多物体对时相对原生的 AP 增量为 +1.71 pp，场景配对 95% CI [−0.67, 4.05]，场景内配对判别为 +1.70 pp [−2.10, 5.74]。 |
| 12-08 07:45 | [用视觉运动假设评价全部实拍接收者](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md) | 视觉模板相对等范数错通道的 AP 提升 6.16 pp，95% 场景配对区间 [3.42, 10.62]。 |
| 12-08 07:54 | [冻结 JEPA 动态残差的跨交互迁移](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-cube-residual-transfer.md) | 四帧下积木读出头的排序点估计在四个相机都提高，幅度为 1.79–13.28 pp，四个配对区间均跨零。 |
| 12-08 07:59 | [用已观察的视觉转移校准冻结 JEPA](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physion-prefix-calibration.md) | 按原生误差换算，约为 0.20% 和 0.14%。 |

### D. 早晨的 IntPhys 2

| 台北时间 | 分实验 | 原报告结果摘录 |
| --- | --- | --- |
| 12-08 08:04 | [从相近视角重建物体状态的视觉假设](physical-latent-tta/viewpoint-witness/report.md) | 改按 56 个共享渲染环境重采样，相对原生差值的 95% 区间为 [−0.86, +13.84] 个百分点。 |
| 12-08 08:09 | [从视觉前后证据检验时空连续性](physical-latent-tta/continuity-witness/report.md) | 相对同帧、同约束的 RGB 68.33% 为 +6.67 [−11.67, +25.00]，相对等图像预算的错误方向 71.67% 为 +3.33 [−6.67, +13.33]。 |
| 12-08 08:12 | [从未配对的视觉证据构建情境与结果关系图](physical-latent-tta/continuity-witness/visual-graph/report.md) | 只在第三组支持时确认修改，准确率为 60.00% 和 54.17%，均比初始结果高 1.67 个百分点，配对区间分别为 [−5.00, +8.33] 和 [−3.33, +6.67]。 |
| 12-08 08:14 | [按候选分歧选择视觉证据的测试时纠错](physical-latent-tta/continuity-witness/visual-graph/active-report.md) | 跨段主动查询相对初始，在连续性为 −5.00 个百分点 [−13.33, +1.67]，在另外两类为 +1.67 [−3.33, +6.67]。 |
| 12-08 08:18 | [复观测降低了预测误差，物理关联仍会退化](physical-latent-tta/continuity-witness/visual-graph/repeatability-report.md) | 持久性与不变性为 54.17% → 43.33%，误差 1.0976 → 1.0501，对应差值 −10.83 个百分点 [−18.33, −3.33] 和 −0.0476 [−0.0770, −0.0228]。 |
| 12-08 08:23 | [遮挡期间消失的视觉线索能否纠正关系图](physical-latent-tta/continuity-witness/visual-graph/occlusion/report.md) | 两批联合更新相对初始判断的配对差分别为 −10.00 个百分点 [−23.33, +3.33] 与 −13.75 [−23.33, −4.17]。 |
| 12-08 08:26 | [中段视频能否纠正遮挡两端的物理关联](physical-latent-tta/continuity-witness/visual-graph/transition/report.md) | 区间为 10,000 次配对重采样的未校正 95% 区间。 |
| 12-08 08:30 | [用可复测的视觉状态差异改写物理关联](physical-latent-tta/continuity-witness/visual-graph/discriminant-transport/report.md) | 给定正确分组后，从两组支持画面估计视觉判别方向，再读出固定时刻的画面，L8 的关联方向准确率在连续性为 81.67%，在持久性与不变性为 70.83%。 |
| 12-08 08:34 | [用局部视觉变化恢复物理结果分组](physical-latent-tta/continuity-witness/visual-graph/temporal-state/report.md) | 在 Solidity 的 73 个场景中，用局部时序差分重新分组，L8 的晚段分组准确率从 50.68% 提高到 67.12%，完整关系图从 21.92% 提高到 31.51%。 |
| 12-08 08:37 | [用早段障碍物线索与晚段视觉变化重新判断关联](physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/report.md) | Solidity 上固定上一轮的自动分组，只重做早晚关联，L8 完整图从 31.51% 到 43.84%，配对差 +12.33 个百分点 [2.74, 21.92]。 |

### E. 协议、全量表和复现说明

**晚间视觉技能、视觉规则与证据**

- 12-07 18:05 · [VPRL visual test-time reasoning on Maze（maze）](visual-test-time-reasoning/maze/protocol.md)
- 12-07 18:06 · [Reproduce the Maze runs（maze）](visual-test-time-reasoning/maze/reproduce.md)
- 12-07 18:48 · [Reproduce the freeze-and-transfer comparison（spatial-skill-acquisition）](spatial-skill-acquisition/reproduce.md)
- 12-07 18:51 · [VideoWorld 2 test-time spatial skills（spatial-skill-acquisition）](spatial-skill-acquisition/protocol.md)
- 12-07 19:01 · [复现实验（geometry-round2）](spatial-skill-acquisition/geometry-round2/reproduce.md)
- 12-07 19:02 · [Geometry-conditioned visual skill adaptation（geometry-round2）](spatial-skill-acquisition/geometry-round2/protocol.md)
- 12-07 19:17 · [复现原生协议（native-execution）](spatial-skill-acquisition/native-execution/reproduce.md)
- 12-07 19:28 · [VideoWorld 2 原生单步折叠正对照（native-execution）](spatial-skill-acquisition/native-execution/protocol.md)
- 12-07 19:45 · [HowToChange 跨对象视觉变化 pilot（visual-relation-pilots）](visual-relation-pilots/protocol.md)
- 12-07 20:06 · [复现共享实验（visual-relation-pilots）](visual-relation-pilots/reproduce.md)
- 12-07 20:39 · [Visual Witness Inference 实验协议（visual-witness）](visual-witness/protocol.md)
- 12-07 20:49 · [Visual Witness 复跑（visual-witness）](visual-witness/reproduce.md)
- 12-07 20:56 · [ECPI · Evidence-Conditioned Predictive Inference（ecpi）](visual-witness/ecpi/protocol.md)
- 12-07 21:00 · [ECPI 复跑（ecpi）](visual-witness/ecpi/reproduce.md)

**WMReward、Physion++ 表征和频谱**

- 12-07 21:23 · [WMReward 原生排序复验协议（wmreward-reproduction）](wmreward-reproduction/protocol.md)
- 12-07 22:32 · [WMReward 固定候选池的视觉证据实验（evidence-specificity）](wmreward-reproduction/evidence-specificity/protocol.md)
- 12-07 22:35 · [固定候选池的完整结果表（evidence-specificity）](wmreward-reproduction/evidence-specificity/full-results.md)
- 12-07 23:07 · [Interaction-Conditioned JEPA 的五场景 P1](wmreward-reproduction/interaction-verification/p1-protocol.md)
- 12-07 23:20 · [Physion++ 表征充分性与推理利用实验协议（representation-utilization）](wmreward-reproduction/representation-utilization/protocol.md)
- 12-07 23:21 · [JEPA 表征与推理逐项结果（representation-utilization）](wmreward-reproduction/representation-utilization/full-results.md)
- 12-07 23:29 · [接触前的 Physion++ 双世界读出（precontact）](wmreward-reproduction/representation-utilization/precontact/protocol.md)
- 12-07 23:31 · [接触前的双世界读出 · 完整结果（precontact）](wmreward-reproduction/representation-utilization/precontact/full-results.md)
- 12-07 23:52 · [冻结 V-JEPA 2 的频带读出、特征交换与 WMReward 分解（spectral-utilization）](wmreward-reproduction/spectral-utilization/protocol.md)
- 12-07 23:53 · [频带读出、等范数交换和 WMReward · 全部结果（spectral-utilization）](wmreward-reproduction/spectral-utilization/full-results.md)
- 12-08 08:36 · [一夜实验报告 · 让视觉经验参与冻结 JEPA 的测试时推理](wmreward-reproduction/spectral-utilization/overnight-experiment-report.md)

**视觉适配、接触时钟、模拟与实拍动力学**

- 12-08 00:17 · [用早期视觉状态转移校准冻结 JEPA（dynamics）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/protocol.md)
- 12-08 00:24 · [把早期视觉运动用于第二次物体交互（transfer）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/protocol.md)
- 12-08 03:04 · [视觉位移修正的留出检验（fresh）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/visual-state-transport/fresh/protocol.md)
- 12-08 03:13 · [视觉扫掠接触的归档复验（confirmation）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-swept-contact/confirmation/protocol.md)
- 12-08 03:16 · [通过可见几何恢复三维状态（confirmation）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-metric-contact/confirmation/protocol.md)
- 12-08 03:19 · [校准三维轨迹的独立反弹迁移复验（calibrated-confirmation）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-metric-contact/calibrated-confirmation/protocol.md)
- 12-08 03:24 · [碰壁出射速度的独立验证（confirmation）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-phase-contact/confirmation/protocol.md)
- 12-08 03:27 · [碰壁后联合不确定性的独立复验（confirmation）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-uncertainty/confirmation/protocol.md)
- 12-08 03:28 · [不变几何分布与证据更新的第二批复验（replication）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-uncertainty/replication/protocol.md)
- 12-08 03:32 · [相机射线约束反弹迁移复验（confirmation）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-constrained-replay/confirmation/protocol.md)
- 12-08 03:36 · [以可见证据核验反弹假设（bounce-visual-witness）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-visual-witness/protocol.md)
- 12-08 03:39 · [反弹假设的冻结特征场证据（bounce-field-evidence）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-field-evidence/protocol.md)
- 12-08 03:45 · [质量碰撞的视觉证据迁移（mass-field-transfer）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/mass-field-transfer/protocol.md)
- 12-08 03:48 · [从冻结视觉证据恢复首次碰撞的源状态（mass-geometry-repair）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/mass-geometry-repair/protocol.md)
- 12-08 03:52 · [质量碰撞的视觉射线状态推演（mass-ray-state）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/mass-ray-state/protocol.md)
- 12-08 04:16 · [首次交互的输入帧序干预（mass-input-order）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/mass-input-order/protocol.md)
- 12-08 04:20 · [首次碰撞附近的视觉证据与测试时片段选择（mass-impact-window）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/mass-impact-window/protocol.md)
- 12-08 04:32 · [新视频上的预定复验](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/evidence/bounce-relative-motion/fresh-protocol.md)
- 12-08 06:00 · [用已观察的视频片段修正未来 latent（adaptation）](wmreward-reproduction/spectral-utilization/adaptation/protocol.md)
- 12-08 06:45 · [将可见物体状态和早期运动用于第二次交互（metric）](wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/protocol.md)

共定位到 **132 份结果与审计记录**、**45 份协议、全表及复现说明**。同一原视频、场景、候选池或种子可被多个对照复用。
