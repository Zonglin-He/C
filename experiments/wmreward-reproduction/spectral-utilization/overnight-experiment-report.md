# 一夜实验报告 · 让视觉经验参与冻结 JEPA 的测试时推理

**实验窗口**　2026 年 12 月 7 日深夜至 12 月 8 日 08:00（台北时间）。08:00 后完成的 IntPhys 2 实验另列为早晨续测，记录截至 08:35 的已保存结果。报告汇总现有实验，数值、协议和运行记录均沿用各实验的原始文件。

## 1. 目前做到哪一步

**最初的 Vision-Mediated Test-Time Inference 已经有可运行的受控原型。** 冻结 JEPA 读取视频示范，在新布局上预测另一场交互，再用新增的可见证据修正错误经验。两级碰撞实验里，读入两段正确示范后，最终到达准确率由 **69.0% 升至 84.6%**。先给错一段示范时，同一个位置锚点下，用真实运动修正响应使准确率从 **59.9% 升至 87.0%**。组合和更新由显式物理算子执行，颜色轨迹基线在同一任务上更强。 [两段经验的组合与修正](adaptation/dynamics/transfer/metric/composed-collision.md)

**冻结 Predictor 本身也能响应测试时视觉证据。** 在 192 个新种子的受控质量碰撞复验中，先配准、再分别编码示范与查询，接触标签发生反转的 171 个查询由 **50.00% 升至 57.31%**，配对增益 **7.31 个百分点 [4.73, 10.11]**。实拍保龄球的局部运动修正在两个同步视角都改善场景内首动排序。独立真实任务上的绝对决策和跨交互迁移仍缺乏一致增益。 [新种子复验](adaptation/dynamics/transfer/metric/mass-crossed-replication.md) · [实拍保龄球](adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md)

| 原始问题 | 已经建立的证据 | 仍待验证 |
| --- | --- | --- |
| 表征是否含有相关信息 | 可读出的速度、部分接触及相对运动信号依赖层位、频带和任务 | 新场景中的精确交互关系是否持续可读 |
| 原生预测是否利用这些信息 | 特定视觉轴的干预会改变预测边际，贴合查询的视觉经验能改变冻结模型的排序 | 信息在 Predictor 内是否被保留、重编码，或在最终决策中受到压制 |
| 能否在测试时重组并修正 | 受控模拟有跨布局的新种子复验，实拍有场景内排序的局部收益 | 自主组合规律，以及跨相机、物体和事件类别的统一决策收益 |

## 2. 已有方法与比较口径

| 方法 | 测试时如何工作 | 关键对照和作用 |
| --- | --- | --- |
| 冻结 Encoder 和原生 Predictor | 读出可见前缀或预测未来。Encoder、Predictor 各自拟合的头和共用头分开报告 | RGB＋光流、场景先验与固定容量读出，用于定位可读信息和头的失配 |
| 频带读出与天然／等范数交换 | 对完整 latent patch 网格做正交时空 DCT。把已拟合方向投影或提升到指定频带，再交换同场景配对世界的坐标 | 同带随机方向、经验方向、全轴正对照、等维和等能 Probe，分别度量读出和干预响应 |
| WMReward 频带分解 | 逐 token 归一化后，对预测与目标的差向量做 DCT。每个空间或时间划分各自加和为原生余弦损失 | 重放原生分数、逐带系数数目和独立质量关联，用于定位误差分布 |
| 视频内自监督回验 | 以先前可见帧预测故意留出的可见帧。拟合残差剂量、选择视觉支持片段或校准下一段 | 固定增益、等预算预测平均、倒序、错通道、错空间、匹配世界末端 |
| 显式视觉动力学 | 用 RGB 或冻结 token 读出几何、相对运动和接触时钟，从示范估计响应。用几何、两级传递或后验更新推演下一次交互 | 先验、正确／错配示范、只更新几何、时间乱序、同预算新观测 |
| 视觉经验配准与残差迁移 | 根据可见位置和入射方向对齐示范。分别编码后送入冻结 Predictor，或把示范的已观察运动差迁到查询未来 | 直接复用对齐后段、静止锚点、等范数错位置和错通道、真实时钟三选一 |
| 实拍局部残差与事件候选 | 用真实历史与静止历史的预测差校正未来。按接收物区域读出首动，或用交互图组织候选 | 原生、静止延续、错误接收物、等预算候选、跨视角和跨数据集复跑 |
| IntPhys 2 视觉关系图 | 对早晚视觉观测分别分组，再比较 18 个跨阶段关联假设。也测试主动选择证据与局部时序差分 | RGB、浅深层特征、灰度视角、同位置静态、错配时序、等预算错绑定 |

冻结模型主要为 V-JEPA 2 ViT-G，早晨的 IntPhys 2 使用冻结 ViT-H。方法中标为“只用视觉”的运行输入不含语言或物理标签。部分位置头、分类头和校准量在独立支持集上使用监督拟合。显式几何规则、候选构造和校准依赖在各原始报告中注明。配对胜率、逐视频二元准确率、跨场景 AP、Brier 和轨迹 MAE 衡量不同结果，分别列出。区间为原报告的 95% 区间，具体重采样单位和多重比较口径见各报告。 [频带协议](protocol.md) · [测试时适配协议](adaptation/protocol.md) · [动力学与实拍分支协议](adaptation/dynamics/transfer/metric/protocol.md)

## 3. 频带假设的结果

### 3.1 哪些频带含有任务信息

Physion++ 共提取 **4,588 个窗口**，包含 245 条官方 readout 视频的 2,154 个拟合窗口。主评估是官方切点前 4 帧的 **203 个同切点双世界**，事件前 16 帧的 200 对用于辅助诊断。提取 L8、L16、L24、L32、L40 及 Predictor 的完整 \(4\times16\times16\) token 网格，对空间 DC、低、中、高频和四个时间频率分别测量。空间与时间频率均指 latent 网格上的变化。 [全频带读出及逐组数据](report.md) · [全部结果表](full-results.md)

| L40、等维等能、最终接触 | 低频胜率 | 高频胜率 | 低频减高频，百分点 |
| --- | ---: | ---: | ---: |
| 空间，官方切点前 4 帧 | 60.6% | 51.2% | +9.4 [−0.5, +19.7] |
| 空间，事件前 16 帧 | 52.5% | 47.0% | +5.5 [−4.5, +15.5] |
| 时间，官方切点前 4 帧 | 51.7% | 46.3% | +5.4 [−3.9, +14.8] |
| 时间，事件前 16 帧 | 51.5% | 53.0% | −1.5 [−11.5, +8.5] |

速度的频带证据更清楚。固定时钟下，空间低频和高频的速度回归 \(R^2\) 为 **0.789** 和 **−0.285**。在速度确有差异的 139 对中，空间低频的顺序读出高 **19.4 个百分点 [7.9, 30.9]**。换时钟后区间跨零。低频优势需要按任务、层位和观测时刻限定。 [频带报告](report.md)

### 3.2 哪些信息影响 Predictor

在原有 203 对和事件前 16 帧的 200 对中，沿旧全谱读出轴投影得到的**时间 DC 分量**，在两个时钟下都改变了预测端接触判别边际。自然幅度相对等范数经验对照的效应分别为 **0.02233 [0.00514, 0.03920]** 和 **0.04137 [0.01812, 0.06489] logit**。原有事件前 16 帧的时间高频会改变 Encoder 边际，预测端变化很小。同头读取从 53.0% 降至 40.0%，重拟合后回到 55.0%。换小型 MLP 后是 50.5% → 40.0% → 56.0%。两个重拟合头的绝对区间仍涵盖机会水平。 [自然幅度交换及交叉读出](report.md)

新增 **28 个刚体双世界**采用固定时钟和独立拟合的高频轴。时间高频在 Encoder 端的干预效应为 **0.88764 [0.11554, 1.66057] logit**，完整预测头的响应为 **−0.00002 [−0.00029, 0.00022]**。同一高频轴在原有固定时钟和 96 个形变迁移对上的 Encoder 区间均跨零。这个结果支持继续检查具体方向的传播，对整个频带的利用还没有稳定结论。 [独立刚体和形变干预](adaptation/report.md)

### 3.3 WMReward 的误差分布

重放了 **48 个场景、384 条生成候选、1,920 个窗口**。频带和与原生余弦损失的最大误差为 **\(8.94\times10^{-8}\)**，原生候选选择与旧记录在 48 个场景全部一致。空间高频占残差损失 **45.1%**，占网格坐标 **71.5%**，平均每系数贡献约为均匀参考的 **0.63 倍**。时间 DC 占损失 **51.0%**、占坐标 **25.0%**。这里测得的是误差分布。由于同一轴的读出差与因果差未同时满足预定门槛，低通／高通等新权重的候选重排没有实验值。 [原生重放和频带分解](report.md#h3--原生-wmreward-的频带分解) · [逐候选分量](evidence/wm-bands.csv)

## 4. Physion++ 的测试时适配

### 4.1 用已观察视频选择证据和校准未来

幕布前片段在 123 对开发集上有预测价值。固定早段使接触配对胜率由 **48.8% 升到 62.6%**，相同帧倒放为 **65.0%**，固定静态帧为 56.1%，配对世界的固定早段为 49.6%。用留出的可见末端自动选支持，只有 **49.6%**。真实早段可以带来信息，顺序重要性和自动选段收益没有由这组实验建立。 [幕布前证据及等预算对照](adaptation/report.md)

前缀校准在 **660 段接触前视频**上复跑。先用已观察转移估计修正，再预测尚不可见的接触结果。两组观测预测 MSE 均下降，且超过空间错位、通道错位和反向对照。最终判断如下。 [前缀校准、逐世界分数和核验](adaptation/dynamics/transfer/metric/physion-prefix-calibration.md)

| 同一固定头 | 原有 203 个异标签对 | 独立 28 个异标签对 |
| --- | ---: | ---: |
| 留出可见段预测 MSE | 0.89912 → 0.89736 | 0.90571 → 0.90444 |
| 最终接触配对准确率 | 58.13% → 56.16% | 57.14% → 60.71% |
| 准确率配对差，百分点 | −1.97 [−5.42, +1.48] | +3.57 [0.00, +10.71] |

在原有 203 对中，交换目标物体和目标区 token，Encoder 判别边际向供体移动 **0.0669 logit**，预测端为 **0.0214 logit**。两条路线的直接差，以及角色交换相对背景移位、倒序的差，区间均跨零。角色交换对读出有影响，交互时序的特异贡献仍不明确。 [角色证据交换](adaptation/dynamics/transfer/metric/physion-prefix-calibration.md#角色交换改变了-encoder-分数经过-predictor-后的效应较弱)

### 4.2 几何、物性和接触时钟

- **接触时钟。** 官方切点前 4 帧的 32 帧短期目标有 54 个异标签对。L40 可见几何加匀速外推为 **38.9%**，冻结 Predictor 的轨迹加同时接触约束为 **55.6%**，完整视觉锚点仍为 55.6%，固定半幅为 **59.3%**。离线换成真实未来逐帧包络可达 **98.1%**。后者只用于定位轨迹与时钟瓶颈。 [几何与接触时钟](adaptation/contact-clock/report.md) · [归档留出复验](adaptation/contact-clock/replication.md)
- **摩擦与反弹。** 在 28 个摩擦物性留出对上，光流有序减速读出为 **76.8%**，同量乱序为 55.4%，无序运动总量为 82.1%。冻结 L40 直接替换光流后在有序分支为 **50.0%**。在 30 条后来加入的官方 readout 录像中，早段模板融合比固定阻尼降低 **3.71 [1.86, 5.96] 像素**轨迹误差，相对错配早段的区间跨零。反弹的相机射线复验也显示，正确视觉经历可优于等幅错配，相对原三维响应的收益未稳定复现。 [摩擦读出](adaptation/dynamics/report.md) · [第二次交互轨迹](adaptation/dynamics/transfer/report.md) · [反弹复验](adaptation/dynamics/transfer/metric/bounce-constrained-replay.md)
- **弹性平台和质量碰撞。** 测了相对净空、障碍分支、碰后响应、运动顺序、局部坐标和后验更新。多项诊断显示，角色位置、后段查询几何、碰撞是否发生和碰后响应需要分别核验。Mass-Collision 归档审计在 819 条记录中找到 7 组整段重复，固定视频、切点和角色图后有 4 个标签冲突组。原校准和试验列表之间没有相同整段 MP4 或相同末八帧，过滤相交的一条试验视频后，联合更新相对四帧先验的 Brier 差由 −0.02251 变为 **−0.02230 [−0.04101, −0.00442]**。 [平台联合事件](adaptation/dynamics/transfer/metric/platform-joint-event.md) · [质量碰撞及归档核查](adaptation/dynamics/transfer/metric/mass-relation-confirmation.md)

## 5. 受控模拟中跑通的获取、组合和修正

### 5.1 学到一次交互的响应，再推断另一布局

质量碰撞的确认实验在新数据生成前锁定模型和读出，使用 **192 个新种子、768 个世界**，其中 96 个种子联合偏移质量、几何、速度和视角。反事实查询逐像素相同，提供的视觉经历不同。冻结 Predictor 在结果反转查询上，联合编码由 **50.00%** 提高到配准拆分的 **57.31%**。自然视觉证据使判别边际朝正确方向移动的查询从 **86/171** 增至 **169/171**。两世界都答对的查询从 1 个增至 25 个。单世界固定读出的 Brier 从 **0.19988 降至 0.14930**。 [配准、拆分编码和单世界复跑](adaptation/dynamics/transfer/metric/mass-crossed-replication.md)

显式几何路线从可见位移估计第一次碰撞响应，结合新布局的行程与间距预测。正确示范将冻结 L28 的 Brier 从 **0.19980 降至 0.08432**，错配示范为 **0.37854**。目标接触尚未知时加入真实运动，错配初始经验的 Brier 降至 **0.20297**，同预算错配新增观测的结果为 **0.36288**。只用先验和正确后段观测可以达到 **0.13290**，说明新证据能部分撤回旧误差，同时原错误经验仍会影响最终判断。 [正确、错配及修正的原始比较](adaptation/dynamics/transfer/metric/mass-crossed-replication.md#新证据能修正多少错误经验)

### 5.2 两段经验的组合

从分别观测的 A→B 与 B→C 得到两个响应系数 \(\eta_1,\eta_2\)，在新的三物体布局中，用时间窗口内的可行行程 \(F\)、间距 \(g\) 和目标距离 \(d\) 构造显式到达余量。

\[
\max(\eta_1F-g,0)\eta_2-d
\]

| 冻结 L28 的条件 | 到达准确率 | Brier ↓ |
| --- | ---: | ---: |
| 只给查询 | 69.0% | 0.22462 |
| 只给第一段经验 | 78.4% | 0.15729 |
| 只给第二段经验 | 72.7% | 0.19311 |
| 两段正确经验，两级计算 | **84.6%** | **0.10908** |
| 两段正确经验，同系数一阶加法 | 84.6% | 0.10709 |
| 第一段错配后，只更新位置 | 59.9% | 0.33581 |
| 第一段错配后，真实运动修正响应 | **87.0%** | **0.10114** |

两级算子和加法在二元到达上相近。四世界位移交互效应的 MAE 为 **5.64 对 23.92 像素**，能区分两条路线对组合关系的拟合。修正条件在 384 个测试世界中改对 **115** 个、改错 **11** 个。同一两级计算使用颜色轨迹时准确率为 **98.7%**。这些结果验证了在测试时获取、组合和局部修正，动力学算子和可见几何校准仍是外部给定的。 [组合实验、消融及运行入口](adaptation/dynamics/transfer/metric/composed-collision.md)

### 5.3 路径判断、候选选择和真实时钟

- **路径归纳。** 系统从不指定路径的视觉示范找出碰撞边。给错示范时，跨布局的新观测使最终碰撞者准确率从 **3.1% 到 85.2%**，配对差 **+82.0 个百分点 [76.0, 87.5]**。这组最终到达的 Brier 增益仍不稳定，测试中改变路径而保持 C 的质量时，192 对中只有 8 对会翻转到达标签。 [路径归纳和指标敏感性](adaptation/dynamics/transfer/metric/route-induction.md)
- **候选未来选择。** 在另外 96 个互斥种子上，把对齐示范的运动差或预测残差加入查询未来，可将接触／绕过选择从 **50.0% 提高到 100%**。直接复用对齐的示范后段也达到 **100%**。等范数错位置、错通道接近机会水平，倒序残差仍有 95.8%。收益首先证明了对齐后视觉证据的传递，残差相对直接复用的额外贡献需要看更严格的时间指标。 [示范残差及等预算对照](adaptation/dynamics/transfer/metric/route-residual-transfer.md)
- **真实时钟。** 原始残差在真实、提前和延后三选一中只有 **18.8%**，机会水平 33.3%。用查询的可见距离与速度对时后，保持原生查询锚点的方案为 **35.4%**，静止查询锚点加对时运动为 **49.0%**。事件类型正确和命中事件实际发生时刻应分别评价。 [时钟对齐协议与逐场景结果](adaptation/dynamics/transfer/metric/route-event-clock.md)

## 6. 实拍迁移

| 数据和任务 | 实测结果 | 当前边界 |
| --- | --- | --- |
| Physics101，新表面上的反弹轨迹 | 63 条录像上，从截止 +3 延长至 +5 并用真实运动修正，L28 的三种表面等权 MAE 从 **0.11474 降到 0.09247**。相对重复帧差为 −0.01604 [−0.03500, −0.00014]，相对错配运动为 −0.08292 [−0.14848, −0.03870] | RGB 晚段修正为 0.08994。生成新轨迹相对直接重加权的差区间跨零。 [新表面](adaptation/dynamics/transfer/metric/physics101-held-surface.md) |
| Physics101 和 MORPHEUS，机制迁移 | 扩展到弹簧振动、实拍反弹、碰撞与不同落地表面。弹簧有 45 条全组录像。特定彩色子集里，真实后段比重复旧位移降低 **0.00568 [0.00152, 0.01295]** 的误差 | 观测读出改善依赖运动和物体子集。较长前缀在部分头上没有更低的未来误差。 [实拍弹簧](adaptation/dynamics/transfer/metric/physics101-spring-transfer.md) · [MORPHEUS 实拍运动](adaptation/dynamics/transfer/metric/morpheus-real-motion.md) |
| GS Physics，保龄球首动 | 131 条同一物理录像的两个同步视角，用真实与静止历史的完整预测差修正后，场景内配对从 **57.93% → 69.28%** 与 **59.61% → 74.00%**。相对仅用静止锚点，仍增加 **7.26** 和 **6.95** 个百分点 | 两个视角共用同一批物理录像。19 条官方测试录像的 AP 在两个视角分别下降 4.51 和 2.55 个百分点。 [保龄球残差实验](adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md) |
| GS Physics，多物体候选与事件对时 | 加入运动球瓶和一次传递路径，命中的首动事件从 **17 增至 28**。同预算 127 个候选，密集视觉假设命中 27，几何图命中 28，各自覆盖不同事件 | 126 个参考事件里仍有 78 个已检测、已跟踪，却没有进入交互图。全池对时 AP 相对原生为 **+1.71 个百分点 [−0.67, +4.05]**。 [中继预测](adaptation/dynamics/transfer/metric/gs-relay-forecast.md) · [真实事件时钟](adaptation/dynamics/transfer/metric/gs-event-clock.md) |
| GS Physics，实拍积木和跨任务 | 一个四帧相机分支的排序相对静止延续 **+12.81 个百分点 [4.65, 20.90]**。四视角合并后，31 个有效场景的差为 **+2.10 [−3.13, +6.85]** | 同视角八帧增益约 +0.19 个百分点。原样迁移 Physion++ 时，原有 203 对及独立 28 对也没有稳定接触收益。 [积木与 Physion++ 的统一迁移](adaptation/dynamics/transfer/metric/gs-cube-residual-transfer.md) |

这些实拍结果支持两种具体能力。新增可见运动能改善部分轨迹，保留完整动态残差能改善一类场景内事件排序。跨视角、跨场景和外部数据集的绝对判断仍需要各自独立评价。 [跨表面两段原片入口](adaptation/dynamics/transfer/metric/physics101-held-surface.md#原始录像推断接口) · [保龄球与积木的对照](adaptation/dynamics/transfer/metric/gs-cube-residual-transfer.md)

## 7. 08:00 后的衔接 · IntPhys 2

早晨续测切换到冻结 ViT-H。单视频视角配准和局部一对一匹配，在 240 个持久性／不变性配对上为 **52.92%**，原生滑窗回放为 **46.67%**，配对差区间跨零。相同配准的 RGB 为 **73.75%**，首尾 RGB 达 **78.75%**。逐视频任务有强外观线索。 [单视频相近视角实验](../../physical-latent-tta/viewpoint-witness/report.md)

随后把同场景四个早段和四个晚段独立打乱，构建 **18 个可行关系图**，同时估计两侧分组和跨阶段绑定。这是从官方视频构造的研究任务。L8 在连续性 60 场景的完整图达到 **56.67%**，RGB 为 49.17%，L32 为 4.17%。在持久性与不变性的 120 场景中，三者为 **51.25%、42.92%、10.00%**。正确绑定相对等预算错配分别提高 **15.83** 和 **11.25** 个百分点。加入主动查询或多轮确认后，平均净纠错尚未建立。 [关系图及等预算错绑定](../../physical-latent-tta/continuity-witness/visual-graph/report.md) · [主动查询](../../physical-latent-tta/continuity-witness/visual-graph/active-report.md)

在当时最新的 253 场景／1,012 段视频运行中，局部时序差分让 Solidity 的 L8 完整图由 **21.92% → 31.51%**，RGB 由 **20.55% → 36.30%**。控制相同 patch 位置后，L8 的晚段分组和静态同为 **67.12%**。RGB 时序差分比同位置静态高 **10.96 [2.74, 19.18] 个百分点**，相对错配时间的区间跨零。这次收益主要落在结果状态分组。分组正确后的跨阶段关联仍是主要误差来源。 [完整时序差分结果](../../physical-latent-tta/continuity-witness/visual-graph/temporal-state/report.md) · [给定分组的关系读出](../../physical-latent-tta/continuity-witness/visual-graph/discriminant-transport/report.md)

## 8. 已有证据支持的结论与待验证项

| 判断 | 状态及依据 |
| --- | --- |
| 视觉经验能在测试时改变对新场景的判断 | **在受控场景成立。** 有相同查询、不同示范、错配对照和互斥新种子的结果 |
| 新观测能纠正错误经验 | **在受控场景成立。** 固定位置锚点比较，真实新增运动优于错配运动，单世界视频入口复跑一致 |
| 冻结 Predictor 有可利用的运动信息 | **得到有限验证。** 原生模型对特定方向和配准示范有响应，实拍首动排序可局部改善 |
| JEPA 普遍过度利用高频、忽视低频 | **证据不足。** 速度、接触和时钟的频带分布不同，时间高频效应依赖方向和数据组 |
| 只用视频，跨真实任务稳定改进最终决策 | **仍待建立。** Physion++ 决策结果方向不一致，积木迁移不稳定，IntPhys 2 仍有强 RGB 对照及关系推断瓶颈 |

和原对话讨论后得到的三项关键核查中，同头与重拟合的交叉读出已有实测，自然幅度与等范数交换也已部分复验。原始 RGB 频率与 latent 网格频率之间的对应关系仍待验证。若研究主张推进到“信息低用”，需要在同一个独立任务上把读出、自然干预、输出变化与正确决策连起来，并与等预算对照比较。 [原对话的方法审查](chatgpt-conversation://6b161369-4668-83e8-b71c-10f8da696407)

## 9. 复跑入口与原始报告索引

| 用途 | 文件 |
| --- | --- |
| 频带诊断与原生 WMReward | [协议及命令](protocol.md) · [完整表格](full-results.md) · [读出与交换图](evidence/spectral-probes-exchange.png) · [WMReward 分解图](evidence/wm-decomposition.png) |
| Physion++ 单视频校准 | [单视频入口](adaptation/dynamics/transfer/metric/physion_visual_query.py) · [观测残差实现](adaptation/dynamics/transfer/metric/physion_prefix_calibration.py) |
| 受控视觉经验推断 | [单世界质量碰撞入口](adaptation/dynamics/transfer/metric/mass_visual_inference.py) · [两段经验组合入口](adaptation/dynamics/transfer/metric/composed_collision_query.py) · [事件时钟入口](adaptation/dynamics/transfer/metric/route_event_query.py) |
| IntPhys 2 关系验证 | [原视频关系图入口](../../physical-latent-tta/source/intphys_visual_graph_query.py) · [时序状态分组实现](../../physical-latent-tta/source/intphys_temporal_state.py) |

### 原始报告目录

以下按研究问题归档。多个报告复用同一数据池、种子和对照，组别或样本数应以各报告为准。

### 频带、视觉适配和接触时钟的总表与协议

- [冻结 V-JEPA 2 的频带读出、特征交换与 WMReward 分解](protocol.md)
- [频带读出、等范数交换和 WMReward · 全部结果](full-results.md)
- [JEPA 的频带读出与推理利用](report.md)
- [JEPA 频带传播与纯视觉测试时适配](adaptation/report.md)
- [用早期视觉状态转移校准冻结 JEPA](adaptation/dynamics/protocol.md)
- [用早期状态转移校准冻结 JEPA](adaptation/dynamics/report.md)
- [把早期视觉运动用于第二次物体交互](adaptation/dynamics/transfer/protocol.md)
- [从早段观察到第二次交互的轨迹预测](adaptation/dynamics/transfer/report.md)
- [从可见状态到交互预测](adaptation/dynamics/transfer/metric/report.md)
- [用已观察的视频片段修正未来 latent](adaptation/protocol.md)
- [从接触前表征到接触时刻推断](adaptation/contact-clock/report.md)
- [Physion++ 视觉锚点校正的归档复验](adaptation/contact-clock/replication.md)
- [从局部视觉证据修正接触预测的锚点](adaptation/contact-clock/local-anchor.md)
- [用同一可见前缀的历史状态校正接触锚点](adaptation/contact-clock/temporal-anchor.md)
- [相机射线及定位不确定性用于测试时接触推断](adaptation/contact-clock/ray-anchor.md)
- [将可见物体状态和早期运动用于第二次交互](adaptation/dynamics/transfer/metric/protocol.md)

### 物性、摩擦、反弹与接触锚点

- [用第一次反弹的视觉经验修正第二次推演](adaptation/dynamics/transfer/metric/bounce-adaptation.md)
- [滑动摩擦的新样本复验与动力学读出](adaptation/dynamics/transfer/metric/friction-replication.md)
- [从视觉减速曲线推断接触](adaptation/dynamics/transfer/metric/friction-profile-transfer.md)
- [摩擦接触推演中的状态与几何误差](adaptation/dynamics/transfer/metric/friction-bottlenecks.md)
- [用已观察反弹选择测试时推演模型](adaptation/dynamics/transfer/metric/elastic-selfcheck.md)
- [视频内定位细化的跨事件验证](adaptation/dynamics/transfer/metric/friction-template-transfer.md)
- [恢复查询状态后，滑动经历能否参与接触推演](adaptation/dynamics/transfer/metric/friction-query-state.md)
- [从穿线判据到整段接触扫掠](adaptation/dynamics/transfer/metric/bounce-swept-contact.md)
- [从可见地垫与反弹恢复三维状态](adaptation/dynamics/transfer/metric/bounce-metric-contact.md)
- [从反弹系数到碰壁出射速度](adaptation/dynamics/transfer/metric/bounce-phase-contact.md)
- [碰壁后的联合不确定性与接触推理](adaptation/dynamics/transfer/metric/bounce-uncertainty.md)
- [用相机射线重读反弹经历](adaptation/dynamics/transfer/metric/bounce-constrained-replay.md)
- [用可见后续帧核验反弹假设](adaptation/dynamics/transfer/metric/bounce-visual-witness.md)
- [冻结特征场能否改善反弹假设核验](adaptation/dynamics/transfer/metric/bounce-field-evidence.md)
- [跨阶段的视觉证据能否迁移到反弹？](adaptation/dynamics/transfer/metric/bounce-phase-window.md)
- [用接触前的视觉定位修正反弹假设](adaptation/dynamics/transfer/metric/bounce-anchor-revision.md)
- [用独立的后续观测核验反弹配准](adaptation/dynamics/transfer/metric/bounce-phase-state.md)
- [用冻结特征的相对位移推演物理响应](adaptation/dynamics/transfer/metric/relative-motion.md)

### 平台净空、运动顺序和碰后响应

- [校准视频时钟后的平台反弹推演](adaptation/dynamics/transfer/metric/platform-clock.md)
- [早期反弹经验如何改变平台场景的接触判断](adaptation/dynamics/transfer/metric/platform-transfer.md)
- [平台反弹的独立视频复验](adaptation/dynamics/transfer/metric/platform-independent.md)
- [冻结 JEPA 的物体证据搬运](adaptation/dynamics/transfer/metric/platform-relocate.md)
- [从碰撞前的视觉表征预测下层离地响应](adaptation/dynamics/transfer/metric/platform-impact.md)
- [用冻结 JEPA 读出的障碍几何改善接触推演](adaptation/dynamics/transfer/metric/platform-geometry.md)
- [用可见物理证据选择候选轨迹](adaptation/dynamics/transfer/metric/platform-hypotheses.md)
- [用时间顺序验证视觉物理候选](adaptation/dynamics/transfer/metric/platform-motion-order.md)
- [用时间有序的潜在候选补全可见帧](adaptation/dynamics/transfer/metric/platform-candidate-verification.md)
- [从已经观察的反弹修正下一次离地速度](adaptation/dynamics/transfer/metric/platform-release-adaptation.md)
- [从多次可见反弹更新物理候选](adaptation/dynamics/transfer/metric/platform-repeat-adaptation.md)
- [视觉证据与物理候选分布](adaptation/dynamics/transfer/metric/platform-joint-evidence.md)
- [分解反弹响应与障碍通过](adaptation/dynamics/transfer/metric/platform-response-transport.md)
- [障碍接触前的事件读出与碰后分支](adaptation/dynamics/transfer/metric/platform-gate-branches.md)
- [接触前推演到近障碍状态](adaptation/dynamics/transfer/metric/platform-near-gate-trajectory.md)
- [联合预测障碍接触时钟和相对净空](adaptation/dynamics/transfer/metric/platform-joint-event.md)
- [相对净空排序和事件时钟](adaptation/dynamics/transfer/metric/platform-relative-clearance.md)

### 质量碰撞、隐变量与新证据修正

- [从双物体碰撞中读取质量并迁移到后续判断](adaptation/dynamics/transfer/metric/mass-contact.md)
- [从可见碰撞回验物性并推演第二次接触](adaptation/dynamics/transfer/metric/mass-impulse-transfer.md)
- [接触前相对几何与视觉经历的利用](adaptation/dynamics/transfer/metric/mass-relative-geometry.md)
- [长时视觉证据能否改善接触决策](adaptation/dynamics/transfer/metric/mass-curve-confirmation.md)
- [从冻结视觉特征细化物体位移并推演接触](adaptation/dynamics/transfer/metric/mass-trajectory-readout.md)
- [从墙面反弹迁移到质量碰撞](adaptation/dynamics/transfer/metric/mass-field-transfer.md)
- [质量碰撞的起点候选修正](adaptation/dynamics/transfer/metric/mass-geometry-repair.md)
- [在原始视觉射线上核验质量碰撞状态](adaptation/dynamics/transfer/metric/mass-ray-state.md)
- [接触推演中响应与查询几何的独立作用](adaptation/dynamics/transfer/metric/mass-query-posterior.md)
- [用后续可见帧核验接触前假设](adaptation/dynamics/transfer/metric/mass-query-witness.md)
- [固定接触几何，交换首次视觉响应证据](adaptation/dynamics/transfer/metric/mass-source-evidence.md)
- [双世界中的响应证据、查询几何与排序](adaptation/dynamics/transfer/metric/mass-pair-contrast.md)
- [首次视觉经验的帧序进入了接触判断吗](adaptation/dynamics/transfer/metric/mass-input-order.md)
- [碰撞附近的帧序与跨阶段证据](adaptation/dynamics/transfer/metric/mass-impact-window.md)
- [碰撞前到稳定后的相对位移](adaptation/dynamics/transfer/metric/mass-span-motion.md)
- [用三物体关系更新接触前的查询几何](adaptation/dynamics/transfer/metric/mass-joint-query.md)
- [用接收物入画情况修正接触前几何](adaptation/dynamics/transfer/metric/mass-censored-query.md)
- [从连续视觉轨迹生成接收物的三维假设](adaptation/dynamics/transfer/metric/mass-receiver-ray-hypotheses.md)
- [从接收物轮廓到深度与接触推演](adaptation/dynamics/transfer/metric/mass-receiver-scale.md)
- [用接触前视觉恢复被撞物的三维位置](adaptation/dynamics/transfer/metric/mass-actor-origin.md)
- [用独立视觉片段核验接收物的联合状态](adaptation/dynamics/transfer/metric/mass-receiver-joint-witness.md)
- [用视觉观测修正决定接触的相对坐标](adaptation/dynamics/transfer/metric/mass-contact-coordinates.md)
- [Mass-Collision 归档筛查与未用视频复测](adaptation/dynamics/transfer/metric/mass-relation-confirmation.md)
- [从首次碰撞读出响应，再结合新布局预测接触](adaptation/dynamics/transfer/metric/mass-crossed-collision.md)
- [JEPA 视觉证据的输入与决策](adaptation/dynamics/transfer/metric/mass-crossed-utilization.md)
- [冻结视觉推断的独立复验与现场修正](adaptation/dynamics/transfer/metric/mass-crossed-replication.md)
- [用新增视觉运动检验旧经验的适用性](adaptation/dynamics/transfer/metric/mass-visual-reliability.md)

### 视觉表征、动力学和早期迁移诊断

- [由冻结 JEPA 的 token 提取反弹证据并推断接触](adaptation/dynamics/transfer/metric/token-motion.md)
- [冻结 Predictor 如何利用已观察的物理经历](adaptation/dynamics/transfer/metric/predictor-utilization.md)
- [用后续视觉证据校验运动假设](adaptation/dynamics/transfer/metric/visual-law-replay.md)
- [用可见运动修正冻结视觉状态](adaptation/dynamics/transfer/metric/visual-state-transport.md)
- [从速度修正到接触前推演](adaptation/dynamics/transfer/metric/visual-contact-transport.md)
- [从视觉证据后验到接触决策](adaptation/dynamics/transfer/metric/visual-evidence-posterior.md)
- [实拍视频中的共享动力学假设推断](adaptation/dynamics/transfer/metric/visual-dynamics-mixture.md)
- [用已观察视频核验动力学假设](adaptation/dynamics/transfer/metric/visual-dynamics-prefix-check.md)
- [用已观察的视觉转移校准冻结 JEPA](adaptation/dynamics/transfer/metric/physion-prefix-calibration.md)

### 多物体组合、路径与事件时钟

- [两段视觉经验的组合与局部修正](adaptation/dynamics/transfer/metric/composed-collision.md)
- [从视频推断碰撞路径，并用另一布局的观测修正](adaptation/dynamics/transfer/metric/route-induction.md)
- [同查询双世界中的原生 JEPA 视觉示范推断](adaptation/dynamics/transfer/metric/route-native-evidence.md)
- [用已观测示范的预测残差修正 JEPA 的未来表征](adaptation/dynamics/transfer/metric/route-residual-transfer.md)
- [把视觉示范的运动迁移到查询的事件时钟](adaptation/dynamics/transfer/metric/route-event-clock.md)

### 真实录像上的物理推断

- [真实视频中的运动读出与未来推断](adaptation/dynamics/transfer/metric/morpheus-real-motion.md)
- [用实时视觉观测修正跨表面的反弹推断](adaptation/dynamics/transfer/metric/physics101-surface-reasoning.md)
- [新表面上的视觉轨迹生成与修正](adaptation/dynamics/transfer/metric/physics101-held-surface.md)
- [实拍弹簧中视觉经验的获取与振动预测](adaptation/dynamics/transfer/metric/physics101-spring-transfer.md)
- [用静止反事实校正冻结 JEPA 的真实视频预测](adaptation/dynamics/transfer/metric/gs-counterfactual.md)
- [从实拍堆叠中的支撑关系检验视觉推理](adaptation/dynamics/transfer/metric/gs-cube-stacks.md)
- [原图中的对象发现、修正与运动预测](adaptation/dynamics/transfer/metric/gs-cube-rgb-only.md)
- [多视角原图里的对象同一性、三维位置和运动推断](adaptation/dynamics/transfer/metric/gs-cube-multiview.md)
- [跨视角证据在冻结 JEPA 预测中的利用与独立场景验证](adaptation/dynamics/transfer/metric/gs-cube-view-transport.md)
- [用已见时段回验跨视角的 JEPA 预测](adaptation/dynamics/transfer/metric/gs-cube-view-reliability.md)
- [实拍保龄球上的跨视角视觉回验](adaptation/dynamics/transfer/metric/gs-bowling-multiview.md)
- [保龄球的桌面坐标审计与三维交互预测](adaptation/dynamics/transfer/metric/gs-bowling-next-contact.md)
- [GS Physics 实拍保龄球中的视觉表征与后续运动预测](adaptation/dynamics/transfer/metric/gs-bowling-real.md)
- [从实拍双视角提取的交互特征是否改善冻结 JEPA](adaptation/dynamics/transfer/metric/gs-bowling-visual-readout.md)
- [已运动球瓶的重新定位和首动预测](adaptation/dynamics/transfer/metric/gs-bowling-relocalization.md)
- [定向编辑运动球瓶的可见表征](adaptation/dynamics/transfer/metric/gs-bowling-sender-intervention.md)
- [把视觉事件时钟迁移到 GS Physics 实拍保龄球](adaptation/dynamics/transfer/metric/gs-event-clock.md)
- [实拍保龄球的交互候选和时钟条件化首动预测](adaptation/dynamics/transfer/metric/gs-relay-forecast.md)
- [用视觉运动假设评价全部实拍接收者](adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md)
- [冻结 JEPA 动态残差的跨交互迁移](adaptation/dynamics/transfer/metric/gs-cube-residual-transfer.md)

### 早晨续测的 IntPhys 2 原始报告

- [从相近视角重建物体状态的视觉假设](../../physical-latent-tta/viewpoint-witness/report.md)
- [从视觉前后证据检验时空连续性](../../physical-latent-tta/continuity-witness/report.md)
- [从未配对的视觉证据构建情境与结果关系图](../../physical-latent-tta/continuity-witness/visual-graph/report.md)
- [按候选分歧选择视觉证据的测试时纠错](../../physical-latent-tta/continuity-witness/visual-graph/active-report.md)
- [复观测降低了预测误差，物理关联仍会退化](../../physical-latent-tta/continuity-witness/visual-graph/repeatability-report.md)
- [遮挡期间消失的视觉线索能否纠正关系图](../../physical-latent-tta/continuity-witness/visual-graph/occlusion/report.md)
- [中段视频能否纠正遮挡两端的物理关联](../../physical-latent-tta/continuity-witness/visual-graph/transition/report.md)
- [用可复测的视觉状态差异改写物理关联](../../physical-latent-tta/continuity-witness/visual-graph/discriminant-transport/report.md)
- [用局部视觉变化恢复物理结果分组](../../physical-latent-tta/continuity-witness/visual-graph/temporal-state/report.md)
