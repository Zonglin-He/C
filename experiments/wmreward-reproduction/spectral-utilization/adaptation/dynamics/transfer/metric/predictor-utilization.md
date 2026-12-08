# 冻结 Predictor 如何利用已观察的物理经历

这轮分开测试了两种利用方式。第一种把早期反弹作为局部视觉 token 送入冻结 Predictor，检验原生计算是否读懂正确经历。第二种从可见轨迹提取停止时间，把滑动的动力学和新场景的初始状态分开。原生模型能对插入的 token 作出响应，反弹的正确性尚未变成稳定的接触判别。滑动场景中，停止时间表示改善了部分接触配对。[上一轮的视觉 token 读出与独立复验](token-motion.md)

## 直接将反弹经历送入 Predictor

采用已有 Bouncy-Wall 的 24 组开发和 23 组留出双世界。第二次查询保持同一接触前时钟。用早期 L28 可见位置跟踪估计第一次碰墙时刻，从附近 8 帧编码四个 tubelet。每个 tubelet 保留物体附近 3×3 个 token。第一种机制把 36 个 token 加在原始查询之前。第二种在原有四个 tubelet 的局部区域加入同维、同幅度的特征差。Encoder 和 Predictor 权重均冻结。

追加同用一套时间索引和候选内容。正确与「仅换内容」条件使用相同空间位置。另有共同交换内容和坐标、倒序、重复查询末帧特征并保留空间位置，以及仅固定位置的控制。两种机制的最大 L2 匹配误差均为 1.53×10⁻⁵。预测先封存，之后才读取真实查询未来和接触标签。对冻结预测使用同一个物体位置读出及落点规则。[开发逐组预测和评价](evidence/predictor-context/development-eval.json) · [留出逐组预测和评价](evidence/predictor-context/holdout-eval.json)

| 输入条件 | 开发位置误差 | 留出位置误差 | 开发接触 | 留出接触 |
| --- | ---: | ---: | ---: | ---: |
| 原生 Predictor | 16.59 px | 16.25 px | 50.0% | 50.0% |
| 仅整体后移查询和预测索引 | 16.24 px | 16.08 px | 50.0% | 47.8% |
| 追加正确经历 | 15.87 px | 16.36 px | 50.0% | 52.2% |
| 追加错配内容、同一位置 | 15.90 px | 16.36 px | 50.0% | 52.2% |
| 追加倒序经历 | 15.98 px | 16.29 px | 50.0% | 47.8% |
| 追加重复内容、正确位置 | 15.82 px | 16.57 px | 50.0% | 52.2% |
| 原位置写入正确经历 | 16.80 px | 16.27 px | 50.0% | 47.8% |

留出中，追加正确经历与换内容的逐视频位置差为 −0.0015 px（95% CI [−0.043, 0.042]），都答对相同数量的接触。局部特征直接测量显示 Predictor 确实响应替换，但该响应没有形成稳定的运动优势。留出只有一组接触结果相反。原本基于 L28 轨迹的显式几何推演，在同一数据口径的两批有 72.9% 和 80.4% 的接触准确率。[开发决策](evidence/predictor-context/development-landing-eval.json) · [留出决策](evidence/predictor-context/holdout-landing-eval.json)

## 时间位移与 RoPE 实现

局部 token 的追加让整个查询和预测的时间编号后移四格。仅更改编号、不加入任何经历，就使冻结 Predictor 归一化输出的单元素最大差达到 4.74。与标准 RoPE 相比，V-JEPA 2 的兼容实现让旋转对的两维有不同角频率，导致共同的编号偏移不能从注意力内积消去。上游维护者已确认这个差异，并保留预训练兼容的实现。[V-JEPA 2 官方 PR 和维护者回复](https://github.com/facebookresearch/vjepa2/pull/15)

双精度的独立运算对照中，相同随机查询与键整体偏移四格，原始实现最大内积变化为 6.94，规范的成对扩展为 3.55×10⁻¹⁵。正确和错配经历的比较使用相同编号。追加与少 token 原生基线的比较需要控制编号差异。[旋转单测数值与实现指纹](evidence/predictor-context/rotary-unit-audit.json) · [实际 Predictor 时间位移响应](evidence/predictor-context/holdout.json)

保持原发布旋转算子、只把查询时间重设回原坐标后，来自纯编号位移的预测差在 94 个视频上均为零。此时追加早期经历的 23 对留出接触准确率为 56.5%，仅换经历内容也为 56.5%。因此，时间编号问题会干扰原生对照，这个修正仍未建立正确经历的额外判别价值。[开发时间锚定](evidence/predictor-context/anchor-development-eval.json) · [留出时间锚定](evidence/predictor-context/anchor-holdout-eval.json) · [留出落点核验](evidence/predictor-context/anchor-holdout-landing-eval.json)

直接在冻结 Predictor 中用同频率的成对旋转替换原实现，整模型的共同时间偏移差降至 2.61×10⁻⁵ 以下。更换算子也改变了预训练赋予 Predictor 的计算。留出的原生局部余弦误差由 0.5045 升到 0.6310，追加正确和错配经历的物体位置误差均约 19.15 px，真实未来的二选一准确率均为 91.3%。对照说明规范旋转恢复了预期的位移性质，对已有权重仍需考虑兼容性。固定查询时钟的版本保留了基线的数值行为。[开发成对旋转](evidence/predictor-context/paired-development-eval.json) · [留出成对旋转](evidence/predictor-context/paired-holdout-eval.json)

## 用同视频已看完的事件优化 Predictor 输入

在已发生的第一次反弹上取一段碰墙前输入和已观察的未来。冻结模型，在输入物体附近的四组 3×3 token 上做四个梯度步，每步限制扰动 RMS。用第一次反弹的局部真实视觉编码拟合特征差，再把同一个扰动放到第二次查询的物体附近。错配对照使用另一个世界所学到的扰动，另有对观察目标倒序的拟合和等范数正交控制。查询未来及接触标签不参与适配。

局部特征拟合在第一次反弹上降低了 0.241（开发）和 0.184（留出）的余弦损失。把这份扰动转移到第二次反弹后，留出物体区域的余弦误差从 0.5045 降至 0.4419，逐视频位置误差却从 16.25 升至 23.16 px，双世界真实未来的配对判别从 87.0% 降至 69.6%。以同一外推器计算绝对接触时，留出提高到 78.3%，配对世界的输入扰动达到 80.4%，倒序拟合达到 76.1%，开发集的正确输入适配为 47.9%。该留出接触提升缺少经历特异性。当前证据支持获得了通用视觉预测校正，需要进一步区分事件内容和外观。[开发特征拟合](evidence/predictor-context/fit-development-eval.json) · [留出特征拟合](evidence/predictor-context/fit-holdout-eval.json) · [留出接触](evidence/predictor-context/fit-holdout-landing-eval.json)

改为拟合第一次反弹的水平位置，正确输入在第二次反弹的留出位置误差为 18.00 px。用原有外推规则做接触，开发集由 50.0% 升至 64.6%，错配为 50.0%；留出为 71.7%，错配为 78.3%。该版本还把留出的真实未来配对判别从 87.0% 降至 56.5%。更贴近任务的早期监督会改变最终判断，但本轮尚未建立在不同组上选择正确经历的稳定能力。[开发水平拟合](evidence/predictor-context/horizontal-development-eval.json) · [留出水平拟合](evidence/predictor-context/horizontal-holdout-eval.json) · [开发落点](evidence/predictor-context/horizontal-development-landing-eval.json) · [留出落点](evidence/predictor-context/horizontal-holdout-landing-eval.json)

## 从反弹迁移到滑动摩擦

沿用 Physion++ Friction-Collision 的 26 组开发、8 组正负留出和 28 组同结果留出。早期滑动从各视频前 160 帧读取，每隔两帧采样。L16 用第一处可见光流位置初始化，并依据信号相似性跟踪。L28 probe 只用另 30 条视频的可见位置拟合。RGB patch 比较和原高分辨率跟踪共享起点、当前查询状态及几何判据。没有用接触标签或摩擦系数来训练读出。

| 早期证据及推演 | 开发接触 | 8 对留出接触 | 8 对正负排序 | 28 对同结果留出接触 |
| --- | ---: | ---: | ---: | ---: |
| 原 RGB 轨迹回放 | 63.5% | 68.8% | 100.0% | 51.8% |
| L16 轨迹回放 | 61.5% | 50.0% | 62.5% | 55.4% |
| L28 轨迹回放 | 57.7% | 56.3% | 87.5% | 50.0% |
| 固定停止时间 | 53.8% | 56.3% | 75.0% | 53.6% |
| 原 RGB，估计滑动时间 | 67.3% | 68.8% | 100.0% | 55.4% |
| L16，估计滑动时间 | 59.6% | **75.0%** | 100.0% | 51.8% |
| L16，使用配对世界的滑动时间 | 51.9% | 37.5% | 62.5% | 51.8% |
| L28，估计滑动时间 | **69.2%** | 68.8% | 100.0% | 57.1% |
| L28，使用配对世界的滑动时间 | 50.0% | 50.0% | 50.0% | 55.4% |

在 8 对留出，L28 读出的可见位置误差低于原 RGB 的 5.27 px，达到 4.09 px。其行程对真实摩擦系数的排序仍为 87.5%，接触却只有 56.3%。用早期转成独立的停止时间后，同一 L28 的接触提升到 68.8%。L16 在同一留出上相对直接回放提升 **25.0 pp**（[6.3, 43.8]），相对配对错配提升 **37.5 pp**（[12.5, 68.8]）。收益在开发和 28 对同结果留出上没有一致复现。原 RGB 的加速度迁移在 8 对也达到 75.0%。这些是对特定推演机制的证据，适用范围受小规模复用留出限制。[开发](evidence/friction-tokens/development-eval.json) · [8 对留出](evidence/friction-tokens/independent-eval.json) · [28 对同结果](evidence/friction-tokens/holdout-eval.json) · [开发参数迁移](evidence/friction-tokens/damping-development-eval.json) · [8 对参数迁移](evidence/friction-tokens/damping-independent-eval.json) · [28 对参数迁移](evidence/friction-tokens/damping-holdout-eval.json)
