# VideoWorld 2 原生单步折叠正对照

## 数据与固定条件

从官方发布的 13 张示例初始图像中，按上一轮粗解码预览选定 `paper_airplane_supp_4`、`paper_airplane_supp_complex_8` 和 `paper_boat_59` 的第一个长段。优先选纸色可跟踪且首个操作完整的场景。三段原录像均通过 ZIP 成员 CRC 校验。用此前的 `paper_airplane_supp_complex_15` 作为补充参考，上一轮的渲染采用近似预处理和 12 FPS 导出。三个主要案例都统一走本轮原生预处理。每个场景只计一个视频。

公开 VideoWorld 2 dLDM 和 Cosmos DiT 2B 权重使用发布快照 `6d9e76c2353a97bc1b4687118f5a30a41198e1ad`，仓库 commit 为 `3dc3e563e201cebab0e947177e79117c885ec3ba`。依据发布脚本固定 480×832、16 FPS、93 帧、35 个去噪步、guidance 7、seed 0、1 张条件帧。ControlNet 权重系数为 0.5，从第 4 个 block 生效。图像转 uint8、BF16 归一化、粗解码、灰度提示与 code embedding 的操作顺序沿用发布实现。单卡 eager 推理用等效 PyTorch RMSNorm、RoPE，固定原检查点。[论文与训练消融](https://arxiv.org/html/2602.10102v1) · [公开推理核心](https://github.com/ByteDance-Seed/VideoWorld/blob/3dc3e563e201cebab0e947177e79117c885ec3ba/VideoWorld2/videoworld2/models/video2world_model.py) · [发布权重](https://huggingface.co/maverickrzw/VideoWorld2_dLDM_2B/tree/6d9e76c2353a97bc1b4687118f5a30a41198e1ad)

| 阶段 | 干预与进入条件 |
| --- | --- |
| V0 | 官方图像配官方完整首段的 92 个 codes。确认首个折叠动作能完成，再进入 V1。 |
| V1 | 在 V0 成功的案例中，保持官方初始图像和 DiT 配置，改用从同名真实视频起点在 16 FPS 网格采到的 93 帧重编码。 |
| V2 | 保持相同真实窗口的首尾及所有渲染参数，从原生 93 帧均匀重采样为 29 帧；只有 V1 保有成功才展开。时间窗一致，模型收到的 token 长度及示范取样密度一起变化。 |
| V3–V5 | 当前一阶段仍能执行时，依次检查独立来源的同视频重建、跨视频示范迁移、几何适配。 |
| P1–P2 | 同视频保持成功后再比较相似几何的跨视频、只变外观、只变几何以及已成功原子操作的组合。执行和迁移成立后再做此前未给出的新示范技能习得。 |

对齐用官方起始图像与同名原视频开始 0.5 秒内的图像残差，四个案例都对齐到 raw frame 0。原录像为 29.97 FPS，16 FPS 网格映射到原视频帧号用四舍五入，93 帧覆盖 raw 0–172。第一折的标注关键帧都位于窗口内。官方 bundle 给出了文件名、分段和 token，未公开每个 token 对应的原视频时刻或生成方式。因此可以配对同名场景、相同起点、93 帧和首折语义，官方 codes 与手工重编码之间的逐位置匹配仅作诊断。完整 AR 自主策略不在此公开验证范围。[起点对齐与源视频散列](evidence/native-windows.json) · [维护者对发布范围的答复](https://github.com/ByteDance-Seed/VideoWorld/issues/16)

## 首折判据

先以公开标注首折关键帧定义目标纸面。视觉判据是纸边实际移向目标侧、形成目标折边及半幅轮廓，且保持折后状态。转动折后纸张属于首折之后的运动。只有色块变窄、手挡住纸、纸张消失或端点相似均不计完成。匿名条带随机隐藏条件，包含真实录像与静态控制；形状判据单独计算。

几何判据使用从原始首帧中心估计的纸张色相，比较每帧可见最大同色连通区域与真实首折关键帧的掩码。纸面 IoU ≥ 0.60 且面积是目标的 0.72–1.28 倍的状态，须在统一原视频时间轴上连续保持至少 0.25 秒。对 93 帧相当于至少 4 个采样点，29 帧相当于至少 2 个采样点。另记录播放时长下统一要求 4 帧的敏感性读数。真实录像及其 29 帧采样应通过，静态对照应失败。对遮挡和场景内纸张平移保留视觉复查，归一化掩码无法验证内部拓扑。

正式结论按单个原视频计数。原生成功以可见首折与几何判据共同成立为准。条件名隐藏的视觉复查与独立人工盲评分别记录。出现首个语义成功下降的位置后，后续干预不继续扩展。

在 V1 复看中，绿纸折后的低饱和区域被 112 的原阈值遮掉。保留原指标，并对所有可用条件加算 96 和 80 两档饱和度敏感性。纸张色相、几何门槛、录像参考、静态对照均沿用原协议。绿纸的语义判断同时参考匿名运动与可见轮廓的复查结果。[纸张掩码错漏](evidence/green-mask-audit.jpg) · [饱和度敏感性](evidence/saturation-audit/mask-saturation-sensitivity.json)

## 编码实现审计

论文算法 1 的伪代码给出前缀特征查询。发布配置选用 `QFormerAdjacentFSingleQ`，该类在每个位置传给 Q-Former 的是相邻两个 encoder 特征切片。编码器使用时序卷积与因果处理，所以相邻 latent 仍可能含前史。离散 code 的直接注意力范围与整个像素感受野属于两个层次，解析结果不足以证明可以作为独立原子技能重排。[发布的 Q-Former](https://github.com/ByteDance-Seed/VideoWorld/blob/3dc3e563e201cebab0e947177e79117c885ec3ba/VideoWorld2/videoworld2/latent_dynamics/modules/qformer_ldm.py)
