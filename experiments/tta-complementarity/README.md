# 多模态测试时适应的互补性验证

`source/entropy_counterexample.py` 枚举带噪 XOR 的有限总体。两路表征固定，只有融合门控用预测熵更新。音频含有独立的捷径线索，正确率为 75%。实验改变该线索的 logit 幅度，保留类别及输入的联合分布。`build/entropy_counterexample.json` 记录各步的总体准确率、预测熵及标签与融合 logit 的互信息。

`source/read_pilot.py` 载入 [READ 官方实现和 CAV-MAE 权重](https://github.com/XLearning-SCU/2024-ICLR-READ/tree/2f11912fe6959535928ba5754ce4d5a2cb2661b7)。适应调用官方 READ 损失和参数配置。固定种子 4200 划分适应和评估样本，适应批大小为 64，Adam 学习率为 `1e-4`，循环使用适应批次。各轮使用相同的独立留出输入计算指标。适应从原始权重开始，音频按 READ 的五级高斯噪声配方加入标准差为 0.38 的噪声，视频保持干净。步数记录适应调用次数。官方混合精度的前 3 次调用没有更新投影权重，权重变化量见结果文件中的 `projection_delta_l2`。

VGGSound 片段来自 [mteb/VGGSound 测试集镜像](https://huggingface.co/datasets/mteb/VGGSound)，取测试集的固定前缀，用片段中间的一帧作为视频输入。`source/fetch_vggsound.py` 下载媒体，并按原始类别名称映射到 READ 检查点的类别索引。Kinetics50 样本从 READ 仓库链接的官方归档抽取，以音频归档中的顺序选取匹配样本。

## 指标

- 融合增益为融合 top-1 减去同一检查点的最佳单模态 top-1。单模态采用同一模型的缺模态读出。
- 同类配对干预在留出集中轮换同一类别中的音频或视频，报告置换输入与真实配对的平均 NLL 差。仅出现一次的类别保留原配对。
- 跨模态注意力干预在融合层同时屏蔽音频到视频与视频到音频的注意力连接，保留模态内注意力、残差、MLP 和联合输出的汇聚。报告该操作对 NLL 及 top-1 的影响。
- 将被适应的 Q、K、V 恢复为源检查点值用于验证可逆性。使用按留出片段配对的 5,000 次 bootstrap 估计同一适应轨迹上的增益变化区间。

## 运行

使用 Python、PyTorch、torchvision、torchaudio、NumPy、Pillow、timm 和 imageio-ffmpeg。用官方仓库中的 `class_labels_indices_vgg.csv` 下载并映射公开测试样本。第三方媒体和权重保存在单独的缓存目录。已记录的真实数据结果使用 RTX 5090 和官方 READ 混合精度。VGGSound 的冻结表征在 CPU 上预先计算，供 GPU 上的融合评估与适应复用。

```bash
python source/entropy_counterexample.py
python source/fetch_vggsound.py MEDIA_PATH READ_REPO/json_csv_files/class_labels_indices_vgg.csv
python source/read_pilot.py READ_REPO VGG_CHECKPOINT MEDIA_PATH build/read_vggsound_cuda.json --device cuda
python source/prepare_kinetics.py READ_REPO KINETICS_AUDIO_ARCHIVE KINETICS_FRAME_ARCHIVE KINETICS_MEDIA
python source/read_pilot.py READ_REPO KINETICS_CHECKPOINT KINETICS_MEDIA build/read_kinetics50_cuda.json --dataset kinetics50 --count 256 --device cuda
```

## 补充实验

`source/attention_transplant.py` 使用原版 READ 的更新，按 Adam 实际执行的次数记录 0、1、2、3、5、10、20 步。对两个数据集分别使用五个随机划分（4200–4204）和两种音频高斯噪声强度（标准差 0.18、0.38）。每次使用互斥的 128 对适应输入和留出输入。划分之间复用同一个样本池。结果记录每次调用、命中样本、逐样本准确率与 NLL、2,000 次划分内配对 bootstrap，以及用源模型分类间隔分层的子集对照。

注意力分解在同一融合层输入上计算两套 Q、K、V。S 表示源检查点，T 表示适应 20 个实际更新后的检查点，符号第一项选模态内贡献，第二项选跨模态贡献。Post-softmax 清零保留原始模态内权重。混合条件经过原模型的输出投影、残差、MLP 和分类头。控制包括定向移植、仅换注意力图、仅换 V、逐头移植（划分 4200）、注意力权重总量或激活范数匹配、只改幅值、随机向量、参数插值和 logit 集成。供体对照分别按真实标签、源模型预测标签和随机方式选取另一片段，匹配每个样本、查询位置和头的适应后跨模态激活范数。按真实标签选择供体只用于离线诊断。

`source/attention_extra_noise.py` 在保留视频缓存的同时重新编码音频。它也可在同一批片段上用独立高斯噪声定义源模型子集，再用原噪声的留出记录计算该子集上的变化。该分析保持底层片段和视频相同，改变音频噪声的独立随机数。

`source/xor_objectives.py` 在同一标量门控上比较熵最小化、官方 READ 损失公式、两个 READ 分量及监督交叉熵。分别优化精确总体和大小 64 的随机批次（五种随机种子）。解码器用独立的 1,024 个有标签样本拟合、4,096 个测试样本评估，重复三次，同时报告精确总体的 Bayes 解码率和精度、分箱敏感性。

```bash
python source/attention_extra_noise.py READ_REPO CHECKPOINT STD038_CACHE MEDIA STD018_CACHE --dataset DATASET --noise-std .18
python source/attention_transplant.py READ_REPO CHECKPOINT STD038_CACHE OUT038.json --dataset DATASET
python source/attention_transplant.py READ_REPO CHECKPOINT STD018_CACHE OUT018.json --dataset DATASET
python source/attention_extra_noise.py READ_REPO CHECKPOINT STD038_CACHE MEDIA CROSSFIT.json --dataset DATASET --noise-std .38 --noise-seed-base 14420 --crossfit-from OUT038.json
python source/xor_objectives.py build/xor_objectives.json
```
