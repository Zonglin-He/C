# Vision to Intelligence — 实验结果归档

本仓库收录 Vision to Intelligence、冻结 JEPA 视觉推理及前期探索的已有实验结果。包括 220 份实验报告、审计和复现说明，以及 965 条结构化评估记录。

## 从哪里看

- [一夜实验与方法总报告](experiments/Vision-to-Intelligence-overnight-2026-12-08.md)涵盖用户方法、关键正负结果与分实验目录。
- [原始归档 ZIP](Vision-to-Intelligence-overnight-2026-12-08.zip)包含总报告及其当时直接引用的资料，共 193 个文件。解压后可以沿报告中的相对路径阅读。
- [Physion++ 接触前表征和频带](experiments/wmreward-reproduction/spectral-utilization/report.md)、[平台反弹与接触时钟](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/platform-clock.md)
- [GS Physics 实拍双视角](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-dense-hypothesis.md)、[遮挡球瓶与未来接收者](experiments/wmreward-reproduction/spectral-utilization/adaptation/dynamics/transfer/metric/gs-bowling-hidden-receiver.md)
- [IntPhys 2 示范修订](experiments/physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/experience/report.md)、[冻结 JEPA 的关系读出与干预](experiments/physical-latent-tta/continuity-witness/visual-graph/temporal-state/obstacle-motion/experience/latent-utilization/report.md)
- [报告与资料目录](experiments)保留本地实验的相对布局。原报告中指向运行缓存或外部原始数据的相对链接在本归档中可能无法打开。

## 结构化结果

[下载按方向分组的 JSONL/Gzip 数据](result-tables)，或查看[文件和记录索引](archive-index.json)。

每行记录包含源文件相对路径 `source`、记录类型 `view` 和该文件对应的结果数据 `data`。其中 526 条保留完整结果 JSON，439 条保存评估统计，省略了大型逐样本预测、输入和缓存数组。归档同时收录原总报告直接引用的结果文件及可共享 CSV。下载的源数据、视频、权重与运行缓存留在原实验环境。

公开数据上的衍生评估沿用原报告所列的任务、划分和口径。标为官方测试子集的结果以报告注明的指标计算。

