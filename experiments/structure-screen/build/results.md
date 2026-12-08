# Stereo、点云与视频测试时适应筛查

各表按样本计算平均值。早停最优点用留出真值事后读取，作为对照上限。原始 JSON 保留全部检查点、逐样本任务指标与更新损失。

## 实验设置

Stereo 用 MADNet 2 官方权重和 FULL 光度目标。MPI Sintel 取 8 个场景各 16 帧，更新与留出各 4 个场景。图像缩为一半，EPE 以缩放后像素计。排除遮挡与越界位置。匹配探针测四分之一特征网格上的绝对极线搜索，干预则在解码器当前的窗口坐标采样。低学习率为 2e-6，主设置为 1e-5。 [代码与权重](https://github.com/mattpoggi/fedstereo/tree/10bbb9a8d23f0a3cba36e201eaa7d2e87a8a20e3) · [MPI Sintel stereo](https://sintel.is.tuebingen.mpg.de/stereo)

点云用 MATE 联合训练权重及 ModelNet40 test0 shard。64 个候选更新样本中取前 20 个，另外 192 个拟合探针，128 个评估。密度删除、平面遮挡和高斯噪声由实验脚本生成。几何探针监督来自同一干净点云的 11 个全局形状统计。以 PyTorch 实现 FPS、kNN 和 Chamfer，并恢复发布实现中被注释的 masked neighborhood 重构目标。 [MATE 代码与权重](https://github.com/jmiemirza/MATE/tree/674194493d0710f3926fa814c5bac7bfa22dac97) · [ModelNet40 shard](https://share.phys.ethz.ch/~gseg/Predator/data/modelnet40_ply_hdf5_2048/ply_data_test0.h5)

视频用 Kinetics-400 预训练 R(2+1)D-18，对共享的 7 类 logits 计算预测熵并更新视觉 BatchNorm 仿射参数。探针、更新和留出分别为 84、62、61 段，按 UCF101 类别和原始 group 隔离。时序探针区分给定片段次序与其逆序，配对读出是给定次序的报告分数更高的比例。 [预训练权重](https://download.pytorch.org/models/r2plus1d_18-91a641e6.pth) · [UCF101 子集](https://huggingface.co/datasets/sayakpaul/ucf101-subset)

代码含样本选择和随机种子。运行使用 RTX 5090、PyTorch 2.15.0+cu132、torchvision 0.29.2+cu132。MATE 的完整 checkpoint 与实跑提取版逐一核对了 227 个张量。Stereo 两轮使用同一拆分，CUDA 反传存在小幅非确定性。

[Stereo 脚本](../source/stereo_screen.py) · [Sintel 下载脚本](../source/fetch_sintel.py) · [点云脚本](../source/point_screen.py) · [视频脚本](../source/video_screen.py)

## Stereo · MADNet 2 / MPI Sintel

[原始结果](stereo_madnet2_sintel.json)

### 原始点积对应与视差轨迹

| 条件 | 步数 | 光度损失 | EPE (px) | GT rank | GT margin | GT dot | Top-1 | Top-3 | Peak error (px) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | 0 | 0.349835 | 1.6263 | 7.07675 | 0.000594902 | 0.0546878 | 0.32939 | 0.573085 | 82.8139 |
| clean | 1 | 0.347259 | 1.62564 | 7.07113 | 0.000597953 | 0.0546892 | 0.329543 | 0.573272 | 82.7842 |
| clean | 5 | 0.339188 | 1.64412 | 7.0609 | 0.00060744 | 0.0546674 | 0.329809 | 0.573608 | 82.7476 |
| clean | 10 | 0.334101 | 1.65225 | 7.05009 | 0.000618641 | 0.0546327 | 0.330026 | 0.574275 | 82.7205 |
| clean | 20 | 0.330763 | 1.63279 | 7.04782 | 0.000634314 | 0.0545154 | 0.330469 | 0.574812 | 82.7877 |
| right_brightness | 0 | 0.786446 | 1.61479 | 7.84497 | -0.000296814 | 0.051889 | 0.312405 | 0.542672 | 88.6655 |
| right_brightness | 1 | 0.784854 | 1.61497 | 7.83122 | -0.000283892 | 0.0518614 | 0.312706 | 0.543186 | 88.5733 |
| right_brightness | 5 | 0.779917 | 1.63489 | 7.8164 | -0.000265229 | 0.0517819 | 0.313343 | 0.543939 | 88.4674 |
| right_brightness | 10 | 0.776157 | 1.64088 | 7.78794 | -0.000229568 | 0.0517166 | 0.314288 | 0.545464 | 88.2515 |
| right_brightness | 20 | 0.773878 | 1.62015 | 7.74665 | -0.000173332 | 0.0515961 | 0.315715 | 0.547583 | 87.9952 |
| right_gamma | 0 | 1.17033 | 1.60984 | 7.70364 | -0.00211739 | 0.0480896 | 0.303889 | 0.539308 | 82.9873 |
| right_gamma | 1 | 1.16948 | 1.61189 | 7.70229 | -0.0021175 | 0.0480986 | 0.303887 | 0.539392 | 83.0184 |
| right_gamma | 5 | 1.16679 | 1.63194 | 7.70306 | -0.00211795 | 0.0481104 | 0.303825 | 0.539362 | 83.1065 |
| right_gamma | 10 | 1.16416 | 1.62845 | 7.70376 | -0.00211638 | 0.0481361 | 0.303827 | 0.539284 | 83.1929 |
| right_gamma | 20 | 1.16208 | 1.61243 | 7.70684 | -0.00210941 | 0.0480992 | 0.303639 | 0.539108 | 83.3709 |
| right_noise | 0 | 1.75167 | 4.70634 | 16.7606 | -0.0127018 | 0.0362467 | 0.163727 | 0.320096 | 102.346 |
| right_noise | 1 | 1.7511 | 4.73823 | 16.7602 | -0.0127003 | 0.0362323 | 0.163717 | 0.32013 | 102.331 |
| right_noise | 5 | 1.75014 | 4.79123 | 16.7588 | -0.0127001 | 0.0362288 | 0.163792 | 0.320166 | 102.273 |
| right_noise | 10 | 1.74977 | 4.79764 | 16.7636 | -0.0126876 | 0.0361868 | 0.163727 | 0.320121 | 102.305 |
| right_noise | 20 | 1.7495 | 4.63719 | 16.7626 | -0.0126854 | 0.0362243 | 0.163705 | 0.320117 | 102.253 |
| symmetric_gamma | 0 | 0.272785 | 1.64049 | 7.31003 | -0.0012979 | 0.0472063 | 0.316293 | 0.55683 | 81.1443 |
| symmetric_gamma | 1 | 0.270918 | 1.64686 | 7.30659 | -0.00129263 | 0.0471795 | 0.316405 | 0.557008 | 81.1588 |
| symmetric_gamma | 5 | 0.264192 | 1.6639 | 7.29906 | -0.0012784 | 0.0471023 | 0.316719 | 0.557423 | 81.1197 |
| symmetric_gamma | 10 | 0.259492 | 1.66696 | 7.28844 | -0.00126016 | 0.0470181 | 0.317075 | 0.558088 | 81.0836 |
| symmetric_gamma | 20 | 0.256138 | 1.63905 | 7.27386 | -0.0012424 | 0.0468879 | 0.31738 | 0.558608 | 81.1035 |

### 余弦对应轨迹

| 条件 | 步数 | GT rank | GT margin | GT dot | Top-1 | Top-3 | Peak error (px) | 均匀随机 Top-3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | 0 | 3.67715 | 0.0189033 | 0.156702 | 0.782044 | 0.872838 | 9.44595 | 0.0775786 |
| clean | 1 | 3.67782 | 0.0188977 | 0.156705 | 0.782057 | 0.872795 | 9.44156 | 0.0775786 |
| clean | 5 | 3.677 | 0.0188909 | 0.156709 | 0.782092 | 0.872928 | 9.44398 | 0.0775786 |
| clean | 10 | 3.67704 | 0.018882 | 0.156716 | 0.782044 | 0.872924 | 9.45482 | 0.0775786 |
| clean | 20 | 3.67586 | 0.0188926 | 0.15672 | 0.782064 | 0.872908 | 9.45256 | 0.0775786 |
| right_brightness | 0 | 4.24077 | 0.0166999 | 0.151621 | 0.700024 | 0.825957 | 15.4516 | 0.0775786 |
| right_brightness | 1 | 4.23993 | 0.0167035 | 0.151632 | 0.700136 | 0.826137 | 15.4435 | 0.0775786 |
| right_brightness | 5 | 4.23864 | 0.0167131 | 0.151659 | 0.700332 | 0.826397 | 15.4153 | 0.0775786 |
| right_brightness | 10 | 4.23997 | 0.0167131 | 0.151703 | 0.700488 | 0.826625 | 15.406 | 0.0775786 |
| right_brightness | 20 | 4.23026 | 0.0167363 | 0.151768 | 0.701528 | 0.827559 | 15.3301 | 0.0775786 |
| right_gamma | 0 | 4.30045 | 0.0138042 | 0.148747 | 0.690527 | 0.82637 | 16.5742 | 0.0775786 |
| right_gamma | 1 | 4.30147 | 0.0137964 | 0.148751 | 0.690405 | 0.826247 | 16.5801 | 0.0775786 |
| right_gamma | 5 | 4.3005 | 0.0137823 | 0.148768 | 0.690461 | 0.826279 | 16.5818 | 0.0775786 |
| right_gamma | 10 | 4.30097 | 0.0137639 | 0.14879 | 0.690318 | 0.826117 | 16.5907 | 0.0775786 |
| right_gamma | 20 | 4.29493 | 0.0137575 | 0.148822 | 0.690988 | 0.826258 | 16.5417 | 0.0775786 |
| right_noise | 0 | 15.4156 | -0.0342257 | 0.079204 | 0.251541 | 0.393739 | 74.627 | 0.0775786 |
| right_noise | 1 | 15.4135 | -0.034208 | 0.0792705 | 0.25161 | 0.393759 | 74.5924 | 0.0775786 |
| right_noise | 5 | 15.4097 | -0.0341812 | 0.0793611 | 0.251659 | 0.393861 | 74.5716 | 0.0775786 |
| right_noise | 10 | 15.4129 | -0.0341661 | 0.0793878 | 0.251552 | 0.393833 | 74.5902 | 0.0775786 |
| right_noise | 20 | 15.412 | -0.034163 | 0.0793603 | 0.251628 | 0.393928 | 74.58 | 0.0775786 |
| symmetric_gamma | 0 | 3.64713 | 0.017768 | 0.158619 | 0.781742 | 0.872212 | 8.93736 | 0.0775786 |
| symmetric_gamma | 1 | 3.64723 | 0.0177694 | 0.158621 | 0.781802 | 0.872161 | 8.93169 | 0.0775786 |
| symmetric_gamma | 5 | 3.6469 | 0.01778 | 0.158619 | 0.781751 | 0.872171 | 8.9288 | 0.0775786 |
| symmetric_gamma | 10 | 3.64654 | 0.0177843 | 0.158624 | 0.781665 | 0.872243 | 8.93609 | 0.0775786 |
| symmetric_gamma | 20 | 3.64589 | 0.017786 | 0.158622 | 0.781752 | 0.872265 | 8.91581 | 0.0775786 |

### 20 步干预与基线

| 条件 | 对照 | EPE (px) |
| --- | --- | --- |
| clean | full | 1.63279 |
| clean | source_volume | 1.63857 |
| clean | volume_mix_0.5 | 1.63561 |
| clean | shuffled_source_volume | 182.413 |
| clean | shuffled_delta_norm_matched | 1.62673 |
| clean | source_where_peak_separates | 1.63609 |
| clean | adapted_volume_source_decoder | 1.62141 |
| clean | source_features_target_decoder | 1.64169 |
| clean | parameter_interpolation_0.5 | 1.61653 |
| clean | source | 1.6263 |
| clean | best_early_step_1 | 1.62564 |
| clean | lower_lr_20 | 1.62534 |
| right_brightness | full | 1.62015 |
| right_brightness | source_volume | 1.61907 |
| right_brightness | volume_mix_0.5 | 1.61974 |
| right_brightness | shuffled_source_volume | 180.592 |
| right_brightness | shuffled_delta_norm_matched | 1.61903 |
| right_brightness | source_where_peak_separates | 1.6225 |
| right_brightness | adapted_volume_source_decoder | 1.61436 |
| right_brightness | source_features_target_decoder | 1.62656 |
| right_brightness | parameter_interpolation_0.5 | 1.60313 |
| right_brightness | source | 1.61479 |
| right_brightness | best_early_step_0 | 1.61479 |
| right_brightness | lower_lr_20 | 1.61951 |
| right_gamma | full | 1.61243 |
| right_gamma | source_volume | 1.60996 |
| right_gamma | volume_mix_0.5 | 1.61126 |
| right_gamma | shuffled_source_volume | 183.456 |
| right_gamma | shuffled_delta_norm_matched | 1.61195 |
| right_gamma | source_where_peak_separates | 1.61033 |
| right_gamma | adapted_volume_source_decoder | 1.6117 |
| right_gamma | source_features_target_decoder | 1.61529 |
| right_gamma | parameter_interpolation_0.5 | 1.59611 |
| right_gamma | source | 1.60984 |
| right_gamma | best_early_step_0 | 1.60984 |
| right_gamma | lower_lr_20 | 1.6169 |
| right_noise | full | 4.63719 |
| right_noise | source_volume | 4.74908 |
| right_noise | volume_mix_0.5 | 4.69734 |
| right_noise | shuffled_source_volume | 182.434 |
| right_noise | shuffled_delta_norm_matched | 4.67507 |
| right_noise | source_where_peak_separates | 4.69111 |
| right_noise | adapted_volume_source_decoder | 4.59145 |
| right_noise | source_features_target_decoder | 4.5824 |
| right_noise | parameter_interpolation_0.5 | 4.66927 |
| right_noise | source | 4.70634 |
| right_noise | best_early_step_0 | 4.70634 |
| right_noise | lower_lr_20 | 4.67373 |
| symmetric_gamma | full | 1.63905 |
| symmetric_gamma | source_volume | 1.63575 |
| symmetric_gamma | volume_mix_0.5 | 1.63714 |
| symmetric_gamma | shuffled_source_volume | 192.004 |
| symmetric_gamma | shuffled_delta_norm_matched | 1.64356 |
| symmetric_gamma | source_where_peak_separates | 1.64082 |
| symmetric_gamma | adapted_volume_source_decoder | 1.64395 |
| symmetric_gamma | source_features_target_decoder | 1.63749 |
| symmetric_gamma | parameter_interpolation_0.5 | 1.62749 |
| symmetric_gamma | source | 1.64049 |
| symmetric_gamma | best_early_step_0 | 1.64049 |
| symmetric_gamma | lower_lr_20 | 1.64784 |

### 场景内配对变化（20 步减 0 步）

| 条件 | 场景 | 帧数 | ΔEPE (px) | ΔGT margin |
| --- | --- | --- | --- | --- |
| clean | ambush_4 | 16 | -0.206393 | -3.69829e-06 |
| clean | bandage_1 | 16 | -0.013665 | 0.000165507 |
| clean | mountain_1 | 16 | 0.227408 | -8.44024e-05 |
| clean | temple_3 | 16 | 0.0186295 | 8.02401e-05 |
| right_brightness | ambush_4 | 16 | -0.253351 | 7.42469e-05 |
| right_brightness | bandage_1 | 16 | -0.0088636 | 0.00022479 |
| right_brightness | mountain_1 | 16 | 0.249189 | -8.08511e-05 |
| right_brightness | temple_3 | 16 | 0.0344688 | 0.000275741 |
| right_gamma | ambush_4 | 16 | -0.208685 | -1.0421e-05 |
| right_gamma | bandage_1 | 16 | 0.00261299 | 9.11391e-05 |
| right_gamma | mountain_1 | 16 | 0.182206 | -3.77694e-05 |
| right_gamma | temple_3 | 16 | 0.0342474 | -1.10358e-05 |
| right_noise | ambush_4 | 16 | -0.061919 | 3.198e-05 |
| right_noise | bandage_1 | 16 | -0.0283958 | 1.65417e-05 |
| right_noise | mountain_1 | 16 | -0.170911 | 1.5591e-06 |
| right_noise | temple_3 | 16 | -0.0153946 | 1.54854e-05 |
| symmetric_gamma | ambush_4 | 16 | -0.181213 | 7.79635e-08 |
| symmetric_gamma | bandage_1 | 16 | -0.00989699 | 0.000121952 |
| symmetric_gamma | mountain_1 | 16 | 0.163102 | -9.27039e-05 |
| symmetric_gamma | temple_3 | 16 | 0.022248 | 0.00019268 |

## Stereo 初次运行（补充等幅对照前）

[原始结果](stereo_madnet2_sintel_initial.json)

### 原始点积对应与视差轨迹

| 条件 | 步数 | 光度损失 | EPE (px) | GT rank | GT margin | GT dot | Top-1 | Top-3 | Peak error (px) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | 0 | 0.349835 | 1.6263 | 7.07675 | 0.000594902 | 0.0546878 | 0.32939 | 0.573085 | 82.8139 |
| clean | 1 | 0.347258 | 1.6256 | 7.07109 | 0.000598011 | 0.0546894 | 0.329553 | 0.573276 | 82.7806 |
| clean | 5 | 0.339195 | 1.64391 | 7.06152 | 0.000607297 | 0.0546787 | 0.32978 | 0.573516 | 82.7366 |
| clean | 10 | 0.334096 | 1.65174 | 7.054 | 0.000616986 | 0.0546384 | 0.330019 | 0.574107 | 82.7182 |
| clean | 20 | 0.331045 | 1.63412 | 7.04609 | 0.000636153 | 0.054533 | 0.330588 | 0.574817 | 82.7647 |
| right_brightness | 0 | 0.786446 | 1.61479 | 7.84497 | -0.000296814 | 0.051889 | 0.312405 | 0.542672 | 88.6655 |
| right_brightness | 1 | 0.78485 | 1.61492 | 7.83122 | -0.0002839 | 0.0518615 | 0.312703 | 0.54318 | 88.5738 |
| right_brightness | 5 | 0.779922 | 1.6345 | 7.81553 | -0.000265315 | 0.0517827 | 0.313408 | 0.54401 | 88.4569 |
| right_brightness | 10 | 0.776235 | 1.6398 | 7.78954 | -0.000230397 | 0.0517218 | 0.314276 | 0.545479 | 88.2593 |
| right_brightness | 20 | 0.774271 | 1.62049 | 7.74507 | -0.000172103 | 0.0515939 | 0.315772 | 0.547721 | 87.9696 |
| right_gamma | 0 | 1.17033 | 1.60984 | 7.70364 | -0.00211739 | 0.0480896 | 0.303889 | 0.539308 | 82.9873 |
| right_gamma | 1 | 1.16948 | 1.61188 | 7.70229 | -0.0021175 | 0.0480986 | 0.303887 | 0.539392 | 83.0184 |
| right_gamma | 5 | 1.1668 | 1.63241 | 7.70258 | -0.00211772 | 0.0481081 | 0.303801 | 0.539371 | 83.1028 |
| right_gamma | 10 | 1.16418 | 1.62983 | 7.70292 | -0.00211536 | 0.0481254 | 0.303853 | 0.539331 | 83.1765 |
| right_gamma | 20 | 1.16204 | 1.61253 | 7.70541 | -0.00210661 | 0.0480968 | 0.303687 | 0.539095 | 83.3669 |
| right_noise | 0 | 1.75167 | 4.70634 | 16.7606 | -0.0127018 | 0.0362467 | 0.163727 | 0.320096 | 102.346 |
| right_noise | 1 | 1.7511 | 4.73833 | 16.7602 | -0.0127003 | 0.0362323 | 0.163717 | 0.32013 | 102.331 |
| right_noise | 5 | 1.75014 | 4.74374 | 16.7569 | -0.0127109 | 0.036251 | 0.163785 | 0.320195 | 102.257 |
| right_noise | 10 | 1.74987 | 4.5542 | 16.7538 | -0.0127273 | 0.0362889 | 0.163805 | 0.320274 | 102.203 |
| right_noise | 20 | 1.74926 | 4.7115 | 16.7514 | -0.0127364 | 0.0363048 | 0.163857 | 0.320401 | 102.181 |
| symmetric_gamma | 0 | 0.272785 | 1.64049 | 7.31003 | -0.0012979 | 0.0472063 | 0.316293 | 0.55683 | 81.1443 |
| symmetric_gamma | 1 | 0.270917 | 1.64689 | 7.3066 | -0.00129263 | 0.0471795 | 0.316405 | 0.557 | 81.1587 |
| symmetric_gamma | 5 | 0.264218 | 1.66386 | 7.299 | -0.00127827 | 0.0471047 | 0.316744 | 0.557401 | 81.1225 |
| symmetric_gamma | 10 | 0.259535 | 1.66679 | 7.28544 | -0.0012579 | 0.0470198 | 0.317143 | 0.558173 | 81.0762 |
| symmetric_gamma | 20 | 0.256121 | 1.6402 | 7.27218 | -0.00123948 | 0.0468767 | 0.317463 | 0.558732 | 81.0998 |

### 余弦对应轨迹

| 条件 | 步数 | GT rank | GT margin | GT dot | Top-1 | Top-3 | Peak error (px) | 均匀随机 Top-3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | 0 | 3.67715 | 0.0189033 | 0.156702 | 0.782044 | 0.872838 | 9.44595 | 0.0775786 |
| clean | 1 | 3.67782 | 0.0188976 | 0.156705 | 0.782059 | 0.872802 | 9.4393 | 0.0775786 |
| clean | 5 | 3.67718 | 0.0188863 | 0.156711 | 0.782139 | 0.872961 | 9.44895 | 0.0775786 |
| clean | 10 | 3.67707 | 0.0188788 | 0.156718 | 0.782007 | 0.872908 | 9.45397 | 0.0775786 |
| clean | 20 | 3.67553 | 0.0188906 | 0.156722 | 0.782058 | 0.872903 | 9.45293 | 0.0775786 |
| right_brightness | 0 | 4.24077 | 0.0166999 | 0.151621 | 0.700024 | 0.825957 | 15.4516 | 0.0775786 |
| right_brightness | 1 | 4.23997 | 0.0167035 | 0.151632 | 0.700139 | 0.826137 | 15.4433 | 0.0775786 |
| right_brightness | 5 | 4.23859 | 0.0167136 | 0.151659 | 0.70036 | 0.826356 | 15.4012 | 0.0775786 |
| right_brightness | 10 | 4.23896 | 0.0167147 | 0.151702 | 0.700597 | 0.826648 | 15.4096 | 0.0775786 |
| right_brightness | 20 | 4.23039 | 0.0167335 | 0.151773 | 0.701561 | 0.827606 | 15.3172 | 0.0775786 |
| right_gamma | 0 | 4.30045 | 0.0138042 | 0.148747 | 0.690527 | 0.82637 | 16.5742 | 0.0775786 |
| right_gamma | 1 | 4.30147 | 0.0137964 | 0.148751 | 0.690405 | 0.826247 | 16.5801 | 0.0775786 |
| right_gamma | 5 | 4.30057 | 0.013782 | 0.148766 | 0.690379 | 0.826284 | 16.5823 | 0.0775786 |
| right_gamma | 10 | 4.30091 | 0.0137663 | 0.148784 | 0.690181 | 0.826098 | 16.5913 | 0.0775786 |
| right_gamma | 20 | 4.29519 | 0.0137569 | 0.148816 | 0.690824 | 0.82624 | 16.5505 | 0.0775786 |
| right_noise | 0 | 15.4156 | -0.0342257 | 0.079204 | 0.251541 | 0.393739 | 74.627 | 0.0775786 |
| right_noise | 1 | 15.4135 | -0.034208 | 0.0792705 | 0.25161 | 0.393759 | 74.5924 | 0.0775786 |
| right_noise | 5 | 15.4081 | -0.0341827 | 0.0793735 | 0.251671 | 0.39388 | 74.5612 | 0.0775786 |
| right_noise | 10 | 15.4034 | -0.0341618 | 0.0794363 | 0.251713 | 0.394045 | 74.5383 | 0.0775786 |
| right_noise | 20 | 15.3945 | -0.03408 | 0.0797002 | 0.251767 | 0.39395 | 74.4281 | 0.0775786 |
| symmetric_gamma | 0 | 3.64713 | 0.017768 | 0.158619 | 0.781742 | 0.872212 | 8.93736 | 0.0775786 |
| symmetric_gamma | 1 | 3.64723 | 0.0177694 | 0.158621 | 0.781805 | 0.872161 | 8.93168 | 0.0775786 |
| symmetric_gamma | 5 | 3.64692 | 0.0177788 | 0.15862 | 0.781766 | 0.872173 | 8.92952 | 0.0775786 |
| symmetric_gamma | 10 | 3.64636 | 0.0177835 | 0.158627 | 0.781657 | 0.872254 | 8.93112 | 0.0775786 |
| symmetric_gamma | 20 | 3.64568 | 0.017789 | 0.158621 | 0.781737 | 0.872259 | 8.91527 | 0.0775786 |

### 20 步干预与基线

| 条件 | 对照 | EPE (px) |
| --- | --- | --- |
| clean | full | 1.63412 |
| clean | source_volume | 1.63968 |
| clean | volume_mix_0.5 | 1.63704 |
| clean | shuffled_source_volume | 181.365 |
| clean | source_where_peak_separates | 1.63794 |
| clean | adapted_volume_source_decoder | 1.6216 |
| clean | source_features_target_decoder | 1.64237 |
| clean | parameter_interpolation_0.5 | 1.61759 |
| clean | source | 1.6263 |
| clean | best_early_step_1 | 1.6256 |
| right_brightness | full | 1.62049 |
| right_brightness | source_volume | 1.62037 |
| right_brightness | volume_mix_0.5 | 1.62076 |
| right_brightness | shuffled_source_volume | 179.175 |
| right_brightness | source_where_peak_separates | 1.62316 |
| right_brightness | adapted_volume_source_decoder | 1.61341 |
| right_brightness | source_features_target_decoder | 1.62861 |
| right_brightness | parameter_interpolation_0.5 | 1.60314 |
| right_brightness | source | 1.61479 |
| right_brightness | best_early_step_0 | 1.61479 |
| right_brightness | lower_lr_20 | 1.61967 |
| right_gamma | full | 1.61253 |
| right_gamma | source_volume | 1.60967 |
| right_gamma | volume_mix_0.5 | 1.61127 |
| right_gamma | shuffled_source_volume | 183.362 |
| right_gamma | source_where_peak_separates | 1.61031 |
| right_gamma | adapted_volume_source_decoder | 1.61183 |
| right_gamma | source_features_target_decoder | 1.61522 |
| right_gamma | parameter_interpolation_0.5 | 1.59607 |
| right_gamma | source | 1.60984 |
| right_gamma | best_early_step_0 | 1.60984 |
| right_gamma | lower_lr_20 | 1.61713 |
| right_noise | full | 4.7115 |
| right_noise | source_volume | 4.737 |
| right_noise | volume_mix_0.5 | 4.72378 |
| right_noise | shuffled_source_volume | 182.036 |
| right_noise | source_where_peak_separates | 4.68446 |
| right_noise | adapted_volume_source_decoder | 4.68968 |
| right_noise | source_features_target_decoder | 4.53679 |
| right_noise | parameter_interpolation_0.5 | 4.68647 |
| right_noise | source | 4.70634 |
| right_noise | best_early_step_10 | 4.5542 |
| right_noise | lower_lr_20 | 4.72591 |
| symmetric_gamma | full | 1.6402 |
| symmetric_gamma | source_volume | 1.63722 |
| symmetric_gamma | volume_mix_0.5 | 1.63851 |
| symmetric_gamma | shuffled_source_volume | 191.169 |
| symmetric_gamma | source_where_peak_separates | 1.64211 |
| symmetric_gamma | adapted_volume_source_decoder | 1.64368 |
| symmetric_gamma | source_features_target_decoder | 1.63792 |
| symmetric_gamma | parameter_interpolation_0.5 | 1.62817 |
| symmetric_gamma | source | 1.64049 |
| symmetric_gamma | best_early_step_0 | 1.64049 |
| symmetric_gamma | lower_lr_20 | 1.64759 |

### 场景内配对变化（20 步减 0 步）

| 条件 | 场景 | 帧数 | ΔEPE (px) | ΔGT margin |
| --- | --- | --- | --- | --- |
| clean | ambush_4 | 16 | -0.202169 | -1.95158e-07 |
| clean | bandage_1 | 16 | -0.0135569 | 0.000163024 |
| clean | mountain_1 | 16 | 0.228043 | -7.37399e-05 |
| clean | temple_3 | 16 | 0.0189834 | 7.59143e-05 |
| right_brightness | ambush_4 | 16 | -0.251698 | 7.6374e-05 |
| right_brightness | bandage_1 | 16 | -0.0097472 | 0.000228599 |
| right_brightness | mountain_1 | 16 | 0.249458 | -8.65214e-05 |
| right_brightness | temple_3 | 16 | 0.034782 | 0.000280394 |
| right_gamma | ambush_4 | 16 | -0.208263 | -6.58898e-06 |
| right_gamma | bandage_1 | 16 | 0.0031376 | 9.53067e-05 |
| right_gamma | mountain_1 | 16 | 0.182298 | -3.80628e-05 |
| right_gamma | temple_3 | 16 | 0.0335942 | -7.5296e-06 |
| right_noise | ambush_4 | 16 | 0.312484 | -3.58204e-05 |
| right_noise | bandage_1 | 16 | -0.0551926 | 1.4831e-05 |
| right_noise | mountain_1 | 16 | -0.248373 | -5.17344e-05 |
| right_noise | temple_3 | 16 | 0.0117092 | -6.59418e-05 |
| symmetric_gamma | ambush_4 | 16 | -0.175249 | 2.98446e-06 |
| symmetric_gamma | bandage_1 | 16 | -0.0101298 | 0.000125929 |
| symmetric_gamma | mountain_1 | 16 | 0.162469 | -9.18211e-05 |
| symmetric_gamma | temple_3 | 16 | 0.0217313 | 0.000196572 |

## Point Cloud · MATE / ModelNet40

[原始结果](point_mate_modelnet.json)

干净点云零步准确率 92.188%，NLL 0.247246。

| 条件 | 步数 | 更新集重构 Chamfer L2 | 留出重构 Chamfer L2 | 固定探针 R² | 重拟合探针 R² | 准确率 | NLL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gaussian | 0 | 0.00669153 | 0.0057292 | 0.698661 | 0.698661 | 0.1875 | 5.04877 |
| gaussian | 1 | 0.0114464 | 0.00954688 | 0.694967 | 0.687693 | 0.21875 | 4.45704 |
| gaussian | 5 | 0.0108166 | 0.00974887 | 0.696956 | 0.684216 | 0.234375 | 4.32572 |
| gaussian | 10 | 0.0103091 | 0.0088709 | 0.6753 | 0.706946 | 0.234375 | 3.96465 |
| gaussian | 20 | 0.00916699 | 0.00809024 | 0.657978 | 0.71795 | 0.257812 | 3.91498 |
| density | 0 | 0.00390751 | 0.00351402 | 0.510884 | 0.510884 | 0.703125 | 1.01884 |
| density | 1 | 0.00864641 | 0.0077873 | 0.512655 | 0.504687 | 0.695312 | 1.06053 |
| density | 5 | 0.00848627 | 0.00803694 | 0.506037 | 0.517225 | 0.710938 | 1.00988 |
| density | 10 | 0.00727265 | 0.00665754 | 0.502326 | 0.502576 | 0.6875 | 1.09396 |
| density | 20 | 0.006466 | 0.00598009 | 0.504151 | 0.515095 | 0.679688 | 1.12503 |
| occlusion | 0 | 0.00341512 | 0.00272535 | 0.446887 | 0.446887 | 0.546875 | 1.92598 |
| occlusion | 1 | 0.00768799 | 0.00694066 | 0.446243 | 0.468254 | 0.570312 | 1.82472 |
| occlusion | 5 | 0.00645419 | 0.00558347 | 0.442073 | 0.464959 | 0.601562 | 1.7288 |
| occlusion | 10 | 0.00614049 | 0.00556952 | 0.439734 | 0.431537 | 0.585938 | 1.74526 |
| occlusion | 20 | 0.00604092 | 0.00562815 | 0.455224 | 0.453594 | 0.601562 | 1.59956 |

### 干预与基线

| 条件 | 对照 | 准确率 | NLL |
| --- | --- | --- | --- |
| gaussian | step_0 | 0.1875 | 5.04877 |
| gaussian | step_1 | 0.21875 | 4.45704 |
| gaussian | step_5 | 0.234375 | 4.32572 |
| gaussian | step_10 | 0.234375 | 3.96465 |
| gaussian | step_20 | 0.257812 | 3.91498 |
| gaussian | source_full_feature | 0.1875 | 5.04877 |
| gaussian | fixed_geometry_subspace | 0.25 | 3.98753 |
| gaussian | random_subspace_matched | 0.25 | 3.9318 |
| gaussian | shuffled_geometry_matched | 0.242188 | 3.98221 |
| gaussian | feature_interpolation_0.5 | 0.21875 | 4.399 |
| gaussian | parameter_interpolation_0.5 | 0.21875 | 4.38948 |
| density | step_0 | 0.703125 | 1.01884 |
| density | step_1 | 0.695312 | 1.06053 |
| density | step_5 | 0.710938 | 1.00988 |
| density | step_10 | 0.6875 | 1.09396 |
| density | step_20 | 0.679688 | 1.12503 |
| density | source_full_feature | 0.703125 | 1.01884 |
| density | fixed_geometry_subspace | 0.679688 | 1.11299 |
| density | random_subspace_matched | 0.679688 | 1.11972 |
| density | shuffled_geometry_matched | 0.695312 | 1.12098 |
| density | feature_interpolation_0.5 | 0.6875 | 1.04453 |
| density | parameter_interpolation_0.5 | 0.71875 | 1.04358 |
| occlusion | step_0 | 0.546875 | 1.92598 |
| occlusion | step_1 | 0.570312 | 1.82472 |
| occlusion | step_5 | 0.601562 | 1.7288 |
| occlusion | step_10 | 0.585938 | 1.74526 |
| occlusion | step_20 | 0.601562 | 1.59956 |
| occlusion | source_full_feature | 0.546875 | 1.92598 |
| occlusion | fixed_geometry_subspace | 0.601562 | 1.60668 |
| occlusion | random_subspace_matched | 0.601562 | 1.59528 |
| occlusion | shuffled_geometry_matched | 0.601562 | 1.59592 |
| occlusion | feature_interpolation_0.5 | 0.5625 | 1.73313 |
| occlusion | parameter_interpolation_0.5 | 0.578125 | 1.7387 |

## Video · R(2+1)D-18 / UCF101 子集

[原始结果](video_r2plus1d_ucf101.json)

| 条件 | 步数 | 预测熵 | 准确率 | NLL | 固定 Balanced Acc | 固定配对读出 | 重拟合 Balanced Acc | 重拟合配对读出 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | 0 | 0.126155 | 0.918033 | 0.166988 | 0.696721 | 0.737705 | 0.696721 | 0.737705 |
| clean | 1 | 0.10473 | 0.885246 | 0.329147 | 0.688525 | 0.737705 | 0.688525 | 0.737705 |
| clean | 5 | 0.104947 | 0.868852 | 0.274006 | 0.672131 | 0.737705 | 0.688525 | 0.704918 |
| clean | 10 | 0.121907 | 0.934426 | 0.203136 | 0.688525 | 0.721311 | 0.729508 | 0.737705 |
| clean | 20 | 0.105854 | 0.868852 | 0.508984 | 0.663934 | 0.754098 | 0.721311 | 0.737705 |
| block_shuffle | 0 | 0.126696 | 0.868852 | 0.333649 | 0.647541 | 0.737705 | 0.647541 | 0.737705 |
| block_shuffle | 1 | 0.115997 | 0.868852 | 0.421207 | 0.631148 | 0.721311 | 0.647541 | 0.754098 |
| block_shuffle | 5 | 0.142446 | 0.819672 | 0.484427 | 0.606557 | 0.688525 | 0.606557 | 0.688525 |
| block_shuffle | 10 | 0.144857 | 0.901639 | 0.346324 | 0.622951 | 0.672131 | 0.590164 | 0.704918 |
| block_shuffle | 20 | 0.114095 | 0.901639 | 0.241812 | 0.614754 | 0.688525 | 0.598361 | 0.688525 |
| frame_hold | 0 | 0.180402 | 0.868852 | 0.224841 | 0.721311 | 0.803279 | 0.721311 | 0.803279 |
| frame_hold | 1 | 0.186905 | 0.868852 | 0.261611 | 0.713115 | 0.786885 | 0.713115 | 0.803279 |
| frame_hold | 5 | 0.130264 | 0.836066 | 0.352106 | 0.713115 | 0.786885 | 0.737705 | 0.786885 |
| frame_hold | 10 | 0.156654 | 0.803279 | 0.620957 | 0.713115 | 0.737705 | 0.737705 | 0.737705 |
| frame_hold | 20 | 0.130089 | 0.934426 | 0.485725 | 0.713115 | 0.721311 | 0.696721 | 0.754098 |

### 干预与基线

| 条件 | 对照 | 预测熵 | 准确率 | NLL |
| --- | --- | --- | --- | --- |
| clean | step_0 | 0.126155 | 0.918033 | 0.166988 |
| clean | step_1 | 0.10473 | 0.885246 | 0.329147 |
| clean | step_5 | 0.104947 | 0.868852 | 0.274006 |
| clean | step_10 | 0.121907 | 0.934426 | 0.203136 |
| clean | step_20 | 0.105854 | 0.868852 | 0.508984 |
| clean | source_temporal | 0.113294 | 0.868852 | 0.419585 |
| clean | source_temporal_norm_matched | 0.110696 | 0.868852 | 0.408899 |
| clean | random_temporal_norm_matched | 0.131277 | 0.819672 | 0.715407 |
| clean | time_shuffled_source_temporal | 0.147056 | 0.852459 | 0.650495 |
| clean | source_feature_full | 0.0741557 | 0.918033 | 0.217108 |
| clean | feature_interpolation_0.5 | 0.0848996 | 0.901639 | 0.248173 |
| clean | parameter_interpolation_0.5 | 0.102536 | 0.918033 | 0.148975 |
| block_shuffle | step_0 | 0.126696 | 0.868852 | 0.333649 |
| block_shuffle | step_1 | 0.115997 | 0.868852 | 0.421207 |
| block_shuffle | step_5 | 0.142446 | 0.819672 | 0.484427 |
| block_shuffle | step_10 | 0.144857 | 0.901639 | 0.346324 |
| block_shuffle | step_20 | 0.114095 | 0.901639 | 0.241812 |
| block_shuffle | source_temporal | 0.106495 | 0.934426 | 0.222977 |
| block_shuffle | source_temporal_norm_matched | 0.102793 | 0.934426 | 0.21782 |
| block_shuffle | random_temporal_norm_matched | 0.160385 | 0.918033 | 0.316113 |
| block_shuffle | time_shuffled_source_temporal | 0.172013 | 0.934426 | 0.350008 |
| block_shuffle | source_feature_full | 0.0719694 | 0.95082 | 0.161886 |
| block_shuffle | feature_interpolation_0.5 | 0.074725 | 0.95082 | 0.174776 |
| block_shuffle | parameter_interpolation_0.5 | 0.101161 | 0.934426 | 0.197603 |
| frame_hold | step_0 | 0.180402 | 0.868852 | 0.224841 |
| frame_hold | step_1 | 0.186905 | 0.868852 | 0.261611 |
| frame_hold | step_5 | 0.130264 | 0.836066 | 0.352106 |
| frame_hold | step_10 | 0.156654 | 0.803279 | 0.620957 |
| frame_hold | step_20 | 0.130089 | 0.934426 | 0.485725 |
| frame_hold | source_temporal | 0.109047 | 0.934426 | 0.40122 |
| frame_hold | source_temporal_norm_matched | 0.104111 | 0.934426 | 0.389377 |
| frame_hold | random_temporal_norm_matched | 0.173271 | 0.803279 | 0.887039 |
| frame_hold | time_shuffled_source_temporal | 0.150371 | 0.868852 | 0.49978 |
| frame_hold | source_feature_full | 0.0832118 | 0.967213 | 0.129187 |
| frame_hold | feature_interpolation_0.5 | 0.0831939 | 0.95082 | 0.224911 |
| frame_hold | parameter_interpolation_0.5 | 0.113796 | 0.934426 | 0.12048 |
