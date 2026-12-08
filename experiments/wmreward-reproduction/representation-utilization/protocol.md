# Physion++ 表征充分性与推理利用实验协议

## 数据和目标

使用 Physion++ 官方刚体视频与逐帧模拟器标注。质量场景包括碰撞、多米诺和水中推动，弹性场景包括平台和墙面，摩擦场景包括平台和碰撞。布料未纳入这套基于刚体姿态的分析。官方 readout 有 252 条，测试有 512 条。按场景家族和模拟器 trial seed 检查，跨集合有五个键重合，排除对应的六条 readout，余下 246 条用于全部头的拟合。视频文件 SHA256 无跨集合重复。测试结构为官方 256 个双世界场景组，每组有一个最终接触和一个最终未接触试验。两集合共享场景家族，泛化范围是这些家族内的独立场景。

OCP 是整条试验的官方目标接触结果。窗口接触以 29 个原始时间点上的目标–区域碰撞为准。其他物体接触和两次碰撞谁先发生都由同一窗口碰撞 ID 得出。接触后目标速度变化是其他接触起点前后各两帧之间的速度向量差范数，也是交互状态变化的观测代理。速度、位置、方向和姿态来自官方模拟器标注。姿态以旋转矩阵前两列做回归，方向误差用于移动幅度足够的样本。当前协议用的是目标状态、接触和运动测量，尚无反事实因果机制标签。

[Physion++ 论文和数据定义](https://proceedings.neurips.cc/paper_files/paper/2023/file/d3e8011c912e651ab2a76e7935a1e464-Paper-Datasets_and_Benchmarks.pdf#page=14) · [数据清单](evidence/physionpp-manifest.json) · [文件及种子审计](evidence/data-audit.json)

## 从哪里读出

以官方切点 (c) 为基准，条件采样为 (c-32,c-28,dots,c-4)，未来采样为 (c,c+4,dots,c+28)。输入解码为 256×256，沿用 ImageNet 像素均值和标准差。冻结 V-JEPA 2 ViT-G，预测器只有条件 8 帧的 1,024 个视觉 token。未来观测的教师特征只向编码器提供未来 token，并使用与预测器目标相同的时间位置。保留编码器第 8、16、32、40 层。头的输入统一为 4 个时间块 × 2×2 空间池化格，每格做固定种子 96 维投影，共 1,536 维。报告里的结果依赖此池化与投影。

线性分类和回归分别使用 Logistic 与 Ridge。小型非线性头含一个 32 单元隐藏层。各头的标准化和拟合仅使用训练数据。主要对照含 RGB 时空池化、仅输入场景家族的读出、时空余弦变化直接量。原生余弦不使用降维后的 token。相同头迁移与在预测特征上同容量重拟合都保留。同一数据、同容量的重拟合允许区分读出失配和仍未恢复的信号。描述性区间以场景组 10,000 次 bootstrap 估计，含 95% CI，未对全部探索比较做多重校正。

预测评估包含两个不同量。Probe 的 OCP 配对胜率是在同组两条视频各自计算后，接触视频得分高于未接触视频的比例。原生余弦的同源选择率对每条历史固定两段未来候选，用同组另一世界的真实未来作对照，统计是否选回本世界记录的未来。余弦有两个目标编码口径，分别为只编码候选未来，以及编码同一目标历史与候选拼接后的完整窗口。该协议是 Physion++ 的视频续段诊断，官方 OCP 结果作为监督标签使用。匹配世界的其他物理属性或官方切点可能不同，物理合理性与同源识别是不同任务。

[官方 WMReward 余弦实现](https://github.com/facebookresearch/WMReward/blob/f2af53737f64f12915f249f3ad18012e6afea1ba/utils.py#L848-L850) · [基础提取实现](source/extract.py) · [全窗口余弦实现](source/native_context.py)

## 特征干预

整段 OCP 干预在相应输入特征的线性配对胜率 95% CI 下界高于 50% 时执行。真实未来的读出通过后，在预测器输出中仅替换训练拟合的 OCP 一维坐标，供体分别为本世界和另一世界的真实结果，保持两个候选不变。三条随机正交轴使用等范数改动。真实未来供体使该干预属于离线 oracle。全样本的条件 OCP 读出未达到门槛，未执行 OCP 输入坐标干预。

可见速度有独立门槛，要求 R² 超过场景对照，匹配组排序区间下界超过 50%。满足后从同组条件历史交换速度轴坐标。第一次实现直接把归一化后拟合的轴用于编码器原始输出，归一化坐标与原生预测器输入之间的尺度转换随后补齐并复跑。最终版本在归一化坐标计算替换量，再按 token 的原始标准差映射回预测器输入。对照为同范数、归一化坐标中正交于拟合轴的三条随机轴。速度输出效果分别用两个拟合时已固定的头读出。35 组 pilot 按场景内固定哈希、每家族最多八组抽取，复跑同时覆盖未进入 pilot 的其余 111 组。两组均由绝对真实条件速度差大于 0.0001 的测试配对组成。

[输出 OCP 干预](source/intervene.py) · [输入速度干预](source/speed_control.py)

## 本机复跑

以下命令依赖既有 WMReward 复现环境及已缓存的 Physion++ 发布数据。模型来自先前审计的 Meta 转换权重，V-JEPA 2 子模块为 `c2963a47433ecca0ad4f06ec28bcfa8cb5b5cefb`。具体文件哈希见 [运行资产](evidence/assets.sha256)。已有 raw 分片约 4.2 GB。完整 GPU 特征提取在 RTX 5090 FP32 上运行。

```bash
data=/tmp/stop-wm7/physionpp
ckpt=/tmp/stop-wmreward/vitg-snapshot/model.safetensors
runner=/tmp/stop-wmreward/run.sh
stash=evidence
mkdir -p "$stash"
bash "$runner" source/audit_data.py --root "$data" --output "$stash/data-audit.json"
bash "$runner" source/extract.py --root "$data" --checkpoint "$ckpt" --out "$stash"

source "$(cat /tmp/stop-vl-current)/env.sh"
export PYTHONPATH="/tmp/stop-wm8-deps:/tmp/stop-physical.igEhzs/extra:$PYTHONPATH"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3
"$trial_python" source/probe.py "$stash"
"$trial_python" source/context_pixels.py --root "$data" --evidence "$stash"
bash "$runner" source/observed_state.py --root "$data" --evidence "$stash"
bash "$runner" source/native_context.py --root "$data" --checkpoint "$ckpt" --evidence "$stash"
bash "$runner" source/intervene.py --root "$data" --checkpoint "$ckpt" --evidence "$stash"
bash "$runner" source/speed_control.py --root "$data" --checkpoint "$ckpt" --evidence "$stash"
bash "$runner" source/speed_control.py --root "$data" --checkpoint "$ckpt" --evidence "$stash" --remainder
"$trial_python" source/cases.py --root "$data" --evidence "$stash"
"$trial_python" source/summarize.py .
```

重新准备媒体后需先生成其中所用的 [种子与媒体 SHA 审计](source/audit_data.py) 或使用当前的 `evidence/data-audit.json`。代码及结果保存在项目目录中。临时环境与缓存的原始视频路径见上。
