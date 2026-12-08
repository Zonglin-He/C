# Vision to Intelligence

**冻结 JEPA 的测试时视觉推理实验。** 我们研究预训练视觉模型能从当前看到的画面中读出哪些物理信息，以及新的视觉证据能否改变模型对未来结果的判断。实验覆盖接触、反弹、遮挡和跨视频的状态关联。

## 方法

1. **读出视觉信息。** 固定视频截止时刻，从冻结的 V-JEPA 2 Encoder 和 Predictor 中读取物体位置、速度与接触线索。在独立场景上比较相同读出以及 RGB、光流对照。
2. **把可见证据送进推理。** 从已经观察到的反弹、运动或同步视角中提取特征残差。根据对象位置、运动轨迹和事件时钟对齐后，将证据送入冻结 Predictor，或加到其预测表征上。不同实验使用不同的对齐和注入位置，详见各自协议。
3. **检验有没有改对。** 保持查询、候选和读出规则一致，对比原生模型、错配证据、等范数扰动和静止锚点。分别报告预测误差、判别边际和最终排序。部分分支使用 JEPA 特征与显式动力学或关系图，单独记录。

[完整方法和实验总报告](experiments/Vision-to-Intelligence-overnight-2026-12-08.md)

[最新实验报告索引](experiments/latest-reports-2026-12-08.md)汇总本轮新增的 33 份报告。

## 公开数据上的主要结果

| 数据与任务 | 原生预测或基线 | 加入视觉证据 | 原报告 |
|---|---:|---:|---|
| Physion++ 平台反弹，53 对，接触配对排序 | 56.6% | **77.4%**，+20.8 个百分点，95% CI [5.7, 35.8] | [实验](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-clock.md) |
| Physion++ Bouncy-Wall，23 对留出，逐视频接触准确率 | 54.3% | **73.9%**，+19.6 个百分点，95% CI [4.3, 37.0] | [实验](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/bounce-adaptation.md) |
| GS Physics，131 场同步双视角，场景内首动排序 | 57.93% / 59.61% | **69.28% / 74.00%** | [实验](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md) |
| IntPhys 2 Solidity，73 场，完整关系图 | 八维读出 20.55%，原生 patch 36.99% | **36.99%** | [实验](experiments/physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/experience/latent-utilization/report.md) |
| Physics 101，63 条录像，L28 + 显式推演，未来位置 MAE ↓ | 短观察 0.11474 | **0.09247**，同协议 RGB 0.08994 | [实验](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/physics101-held-surface.md) |

- Physion++ 另取 62 条此前未用的视频，冻结 Predictor 的逐视频接触准确率为 59.7% → 62.9%，差值区间包含零。Bouncy-Wall 的 RGB 推演为 80.4%。 [独立复验](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-independent.md)
- GS Physics 两个视角共享录像。19 条官方测试子集的首动 AP 点估计分别下降 4.51 和 2.55 个百分点。在遮挡干预中，当前运动 AUROC 为 0.729 → 0.878，其他球瓶的未来排序只改对一对。 [遮挡实验](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-hidden-receiver.md)
- 表中的分数来自各实验定义的派生任务。任务、数据划分、样本单位及区间算法见各原报告。

## 浏览结果和复现

- [实验目录](experiments)保留原目录结构，收录 **253 份实验报告与说明**，涵盖主线结果、负结果、实现审计和复现说明。
- [结构化结果](result-tables)包含 **965 条评估记录**，按实验方向保存为压缩 JSONL。每行包含源文件相对路径 source、记录类型 view 与结果 data。其中 **526 条**保留完整评估 JSON，**439 条**为汇总。各方向数量见[归档索引](archive-index.json)。
- [Physion++ 读出与频带实验](experiments/wmreward-reproduction/spectral-utilization/protocol.md)、[GS Physics 实拍结果](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md)、[IntPhys 2 示范与修订](experiments/physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/experience/report.md)。

下载结果文件后，可以在仓库根目录用 Python 标准库读取。

~~~python
import gzip
import json

with gzip.open("result-tables/visual-relation-pilots.jsonl.gz", "rt", encoding="utf-8") as stream:
    for line in stream:
        result = json.loads(line)
        print(result["source"], result["view"])
~~~

评估协议中列明了各项实验使用的模型和数据来源。原始数据集、模型权重、视频和大型逐样本预测阵列由原实验环境管理。
