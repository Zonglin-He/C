# 接触前的 Physion++ 双世界读出

## 截断与数据拆分

沿用此前 Physion++ 七种刚体场景和已审计的 V-JEPA 2 ViT-G 权重。官方双世界配对同时包含最终接触和最终未接触两个结果。先要求两边官方预测切点及帧率相同，再要求逐帧记录与官方最终标签一致。用逐帧目标–区域碰撞记录与官方首次接触帧字段中较早者定义首次接触 (t_c)。每次配对输入的最后一帧是接触世界的 (t_c-d)，其中 (d) 为 4、16、32 或 64 帧。两边都使用同样的八帧，即输入末帧及向前每隔四帧的七帧。逐帧核查从视频起点至输入末帧，包含采样间隔内的原始帧。

固定的主测试队列由四个提前量均可用的双世界组成。严格队列进一步要求两边在所有输入结束前均无 `collisions.object_ids` 中的物体碰撞。环境碰撞字段和流体作用超出这一定义。敏感性分析分别统计每个提前量上所有可用配对，并用官方切点前 4、32 帧作为输入末帧。事件对齐采用已知结果确定同一个观测时刻，帧号和提前量均不进入模型或 Probe，它主要回答给定世界对和时刻时的可读性。

拟合沿用官方 readout 集，去掉与测试共享场景家族和 trial seed 的试验，另去掉标签与逐帧记录不一致的试验。readout 按各视频自己的官方切点和十个固定偏移取窗，即 −64、−48、−32、−16、−4、+8、+20、+32、+48、+64 帧。保留位于视频内且早于首次目标接触的窗。窗口不按标签另设时间。拟合时在场景家族和时间偏移内平衡正负类别的权重，并在此之前对同视频的重复视图作逆频次加权。仅用拟合队列估计特征均值和标准差。场景家族在拟合和测试中共享，trial seed 独立。

OCP 为官方定义的最终目标–区域接触。短期目标接触为输入结束后的 32 个原始帧内发生首次接触。另一项交互读出为未来 32 帧内目标与任意非区域物体首次碰撞，仅在此前无此类碰撞的风险集中计算。两种短期目标均要求完整未来标注。缺乏标签相反的世界对时保留样本支持数。

[Physion++ 数据与分阶段设计](https://proceedings.neurips.cc/paper_files/paper/2023/file/d3e8011c912e651ab2a76e7935a1e464-Paper-Datasets_and_Benchmarks.pdf#page=5) · [窗口计划](evidence/plan.json) · [逐视频碰撞时序](evidence/timelines.json) · [配对排除记录](evidence/pair-audit.json)

## 冻结模型与读出

每个分支只接收相同的八帧 256×256 前缀。RGB 对照用 16×16 的时空平均和帧差。较强对照加入低分辨率光流和亮度变化，并报告单末时间块的 RGB。沿用冻结的 V-JEPA 2 ViT-G。Encoder 用 L40 及辅助的 L32 特征。Predictor 使用同一个 L40 输出，外推后续八个时间位置，预测 token 无真实未来观测。模型仅接收统一的相对位置索引。用于读出的特征和上一轮一样，经 4×2×2 时空池化与固定种子的通道投影，得到 1,536 维。组合分支只拼接 Encoder 和 Predictor 特征，属于诊断 Probe。

主要读出是固定设置的 Logistic。另在 OCP 上比较 32 单元 MLP。所有权重基于官方 readout 拟合，保持同一个头跨四种提前量评估。对预测特征同时报告独立拟合头和直接沿用 Encoder 头。各配对以接触一侧分数较高为成功，平分记 0.5。像素哈希完全一致的输入记平分。区间以独立场景组 bootstrap 10,000 次计算。

输入干预的固定触发条件为可测试的 OCP 或目标–非区域物体接触任务上，L40 线性头在至少两个相邻提前量各有至少 40 组，Holm 校正单侧 (p<0.05)，同时 95% 区间下界高于 50%。校正覆盖达到样本门槛的任务和提前量。报告所有提前量的连续结果。

## 条件输入干预

通过门槛后，将各世界已观察到的 Encoder 特征沿训练得到的一维读出轴交换坐标。使用 token 原始尺度映射回预测器输入。三条正交于拟合轴的随机方向在原生输入空间中逐样本匹配改动范数。保持 token 预算、场景、时点、预测目标位置和模型权重固定。

效应量是接触世界相对于未接触世界的预测读出边际，在定向交换后相对等范数随机交换下降多少。主要估计来自在预测特征上独立拟合的头。另记录 Encoder 的操控检验、用同一个 Encoder 头得出的预测边际、冻结预测特征的变化量，以及修改前后的排序。从同一场景取多个提前量时，先在场景内平均再按场景重采样。共用以前的真实配对，干预效果用于机制定位。

在目标接触读出的干预门槛通过后，看到官方切点前四帧的 Encoder 结果，再补同一坐标轴的敏感性干预。此补充固定输入时钟，沿用既有头和等范数随机对照。

## 复跑

在上级 `representation-utilization` 目录中运行。文件和模型来自上一轮本机已缓存的数据和审计版本。

```bash
dataset=/tmp/stop-wm7/physionpp
checkpoint=/tmp/stop-wmreward/vitg-snapshot/model.safetensors
runner=/tmp/stop-wmreward/run.sh
workspace=precontact
evidence_dir="$workspace/evidence"
bash "$runner" "$workspace/source/plan.py" --baseline evidence --data "$dataset" --out "$evidence_dir"
bash "$runner" "$workspace/source/encode.py" --data "$dataset" --checkpoint "$checkpoint" --out "$evidence_dir"
source "$(cat /tmp/stop-vl-current)/env.sh"
export PYTHONPATH="/tmp/stop-wm8-deps:$PYTHONPATH"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3
"$trial_python" "$workspace/source/readout.py" "$evidence_dir"
bash "$runner" "$workspace/source/causal.py" --data "$dataset" --checkpoint "$checkpoint" --out "$evidence_dir"
bash "$runner" "$workspace/source/causal.py" --data "$dataset" --checkpoint "$checkpoint" --out "$evidence_dir" --official-check
"$trial_python" "$workspace/source/summarize.py" "$workspace"
```
