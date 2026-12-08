# 冻结 V-JEPA 2 的频带读出、特征交换与 WMReward 分解

## 数据与读出

复用 Physion++ 刚体场景的官方 readout 与双世界测试切分。以官方切点前 4 帧为主条件，官方切点前 32 帧及四个事件提前量为辅助条件。沿用上一轮逐视频的先接触检查、共享 seed 排除和同切点配对。每个前缀有 8 个 256×256 画面，原始帧间隔为 4。Encoder 与 Predictor 均冻结。Predictor 从同一前缀预测之后 8 帧的表示。监督标签的位置和姿态来自前缀末帧，速度在前缀采样帧上平均，方向由净位移归一化。OCP 是最终目标–区域接触，短期 OCP 是未来 32 个原始帧内首次接触。

在 L8、L16、L24、L32、L40 和 Predictor 输出上沿用逐 token layer normalization，再在完整 (4\times16\times16\times1408) 网格做正交 DCT。空间频带按 (r=\sqrt{k_x^2+k_y^2}) 划分，分别是 DC、(0<r\le4)、(4<r\le9)、(r>9)。空间比较保留全部时间频率。时间频带为四个 tubelet 的 (k_t=0,1,2,3)，保留全部空间频率。每组划分独立覆盖完整谱。记录全网格空间和时间频带能量，Probe 降维发生在频带分解之后。

频带内用固定的正交投影压成 16 个频率坐标及 32 个通道，即 512 维。空间 DC 只有 4 个频率坐标。另把其他频带压至相同的 128 维，与空间 DC 对照。主比较使用独立训练集特征标准化和逐样本 L2 能量匹配，仿射标准化保留样本间幅度，用作敏感性比较。每个频带和层位上使用同参数 Logistic 或 Ridge。分类在拟合集的场景家族和偏移内平衡类别权重。回归用逆视频窗口数加权。结果使用独立场景配对，95% 区间按场景组重采样。辅助层位和非预注册频带差作为描述性结果。

L40 固定时钟前 4 帧的 OCP 低频–高频差是 H1 的主比较。在事件前 16 帧核查相同方向，并要求仿射标准化也同向。空间和时间各两种时钟的符号检验做 Holm 校正。协议中这个双时钟门槛用于选择是否进入 WMReward 重排，事件对齐与固定时钟共享同一批测试来源。

[Physion++ 论文](https://proceedings.neurips.cc/paper_files/paper/2023/file/d3e8011c912e651ab2a76e7935a1e464-Paper-Datasets_and_Benchmarks.pdf#page=5) · [上一轮窗口协议](../representation-utilization/precontact/protocol.md)

## 等范数输入干预

使用上一轮官方独立 readout 已拟合的全轴 OCP 线性头和预测特征读出头。把 Encoder 线性系数转换为完整时空网格，再按空间或时间频带投影。因为投影正交且完整，

\[
w^\top\Delta Z=\sum_b(P_bw)^\top(P_b\Delta Z).
\]

用固定时钟前 4 帧的 203 组和事件前 16 帧的 200 组独立场景做交换。全轴条件使用真实配对世界的原始坐标交换。频带条件用该频带真实坐标交换的方向，交换强度设为同一输入的全轴交换范数。这样跨频带控制幅度。各频带的随机对照在同带内正交于定向轴，映射到 Predictor 原生输入后逐样本匹配范数。每组从固定的三条随机轴中按场景哈希选一条。记录未等范数时各频带的真实坐标交换量、原始和重新归一化后编辑的谱纯度，以及线性加和残差和预测读出重放误差。

主要因果量是相对等范数随机交换，定向交换使预测 OCP 边际下降多少。还记录 Encoder 自身的操控检验、沿用原 Encoder 读出头的预测效应和排序变化。两种时钟上的低频–高频效果区间都排除零且同向时，视为该轴在 H2 上有重复证据。干预测试的是上一轮读出方向的各频带分量。频带独立 Probe 可以从同带读出其他方向，因此不能仅凭这一干预断言整个频带被采用或忽略。

关联对话审查后，用同维 Logistic 和单隐藏层 32 单元 MLP 补测五个相关频带的同头迁移和 Predictor 重拟合。Encoder 的训练标准化器随同头迁移，Predictor 重拟合独立使用 readout 标准化器。另以 403 组原有测试样本做自然幅度交换，保留本轮发现涉及的空间和时间高低频及 DC。随机对照由六条独立 readout 视频生成。每个差分来自同变体、同标签的一对视频，再在同一频带内正交化并逐样本匹配目标编辑范数。该对照提供来自真实训练视频的差异方向，有限的六条视频不能覆盖完整协方差。补充测试用于区分读出与传播解释，H3 的原有条件照常使用。

## 原生 WMReward

对锁定的 48 个 GeoPhys MAGI-1 场景共 384 条候选，使用独立公开评分器的 49 帧采样、16 帧窗口、8 帧上下文、步长 8 与 ViT-G。因此每条视频有 5 个窗口。使用与已跑通的公开实现相同的预处理、目标上下文、因果 mask 和余弦特征轴。先用官方实现逐值重放第一条候选，再和归档 FP32 结果及上一轮 384 条结果核对。

先在通道轴把每个未来 token 的预测和目标向量分别 L2 归一化，再对差向量的完整网格做正交 DCT。向量范数非零时，

\[
L_{\mathrm{native}}=\frac{1}{2N}\|\hat Z_{\mathrm{pred}}-\hat Z_{\mathrm{target}}\|_F^2
=\frac{1}{2N}\sum_b\|P_b(\hat Z_{\mathrm{pred}}-\hat Z_{\mathrm{target}})\|_F^2.
\]

此式分解已有的余弦损失。对每个频带分别重新归一化、对标量 patch 损失图做 DCT，都会改变这个等式。逐候选保存空间–时间联合单元、独立评估分数与原评分重放误差。描述性关联以场景内 Spearman 统计，再按场景等权平均。使用归档 Physics-IQ、本地重算项和 IQ*。真实候选人工盲评仍未回收。

两套数据的时间频率索引均基于四个 tubelet，原始视频的帧采样间隔不同，因此相同索引对应的实际频率不同。频带实验的结论限定在各自的窗口与采样率。

H1 与 H2 同一轴均过门槛时，比较全频、低通、高通、去高频、去 DC 和等维随机投影。随机投影用随机符号及排列后的正交 Hadamard 基，三个固定种子。实验使用锁定二值权重。候选排行和独立质量比较按初始 24、留出 24 与汇总三种口径报告。在门槛未通过时保留原生分解与描述性相关，不据此选择候选。

[WMReward 论文 §2.3](https://arxiv.org/html/2601.10553#S2.SS3) · [官方独立实现](https://github.com/facebookresearch/WMReward/blob/f2af53737f64f12915f249f3ad18012e6afea1ba/utils.py#L848-L850) · [既有 48 场景协议](../evidence-specificity/protocol.md) · [冻结权重 SHA](../representation-utilization/evidence/assets.sha256)

## 复跑命令

在上级 `wmreward-reproduction` 目录运行。依赖已缓存的 Physion++ 媒体、GeoPhys 候选和上一轮冻结模型运行环境。

```bash
dataset=/tmp/stop-wm7/physionpp
checkpoint=/tmp/stop-wmreward/vitg-snapshot/model.safetensors
runner=/tmp/stop-wmreward/run.sh
workspace=spectral-utilization
ev="$workspace/evidence"
mkdir -p "$ev"
bash "$runner" "$workspace/source/extract_spectral.py" --data "$dataset" --checkpoint "$checkpoint" --out "$ev"
bash "$runner" "$workspace/source/exchange_bands.py" --data "$dataset" --checkpoint "$checkpoint" --out "$ev"
bash "$runner" "$workspace/source/wm_decompose.py" --checkpoint "$checkpoint" --out "$ev"
bash "$runner" "$workspace/source/exchange_bands.py" --data "$dataset" --checkpoint "$checkpoint" --out "$ev" --natural
source "$(cat /tmp/stop-vl-current)/env.sh"
export PYTHONPATH="/tmp/stop-wm8-deps:$PYTHONPATH"
export OPENBLAS_NUM_THREADS=3 OMP_NUM_THREADS=3
"$trial_python" "$workspace/source/probe_bands.py" "$ev"
"$trial_python" "$workspace/source/readout_transfer.py" "$ev"
"$trial_python" "$workspace/source/wm_analyze.py" "$ev"
"$trial_python" "$workspace/source/tables.py" "$workspace"
```
