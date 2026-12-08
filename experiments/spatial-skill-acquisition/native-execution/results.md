# VideoWorld 2 单步折叠执行复验

## V0｜官方 codes 的原生正对照

**3/3 个官方示例完成可见首折。** 复验固定公开 dLDM、Cosmos DiT 2B 和 480×832、93 帧、16 FPS、35 步的原生设置。只评分首个折叠动作，即使片段之后继续转动折后的纸张。首折判据由匿名时序画面与可见几何共同确认。下面的持有帧数是满足纸面 IoU ≥ .60、面积达到目标 0.72–1.28 倍的最长连续帧数，4 帧即达门槛。[实验协议](protocol.md) · [逐帧几何读数](evidence/review-v0/visible-geometry.json) · [视觉判读](evidence/semantic-review-v0.json)

| 原视频 | 首折外观 | 首折峰值 IoU | 终点 IoU | 持有帧数 | 首折 |
| --- | --- | ---: | ---: | ---: | --- |
| `paper_airplane_supp_4` | 红纸横向对折、压平，随后旋转 | .819 | .227 | 8 | 成功 |
| `paper_airplane_supp_complex_8` | 绿纸横折成窄条，随后提起转动 | .726 | .210 | 5 | 成功 |
| `paper_boat_59` | 红纸左半幅翻向右侧，形成竖矩形 | .774 | .380 | 8 | 成功 |

真实录像在三个主案例均通过几何判据，静态条件均失败。三个渲染均通过 93 帧与 16 FPS 导出检查；单段采样与解码平均 **199.2 秒**，峰值分配显存 **13.4 GiB**。三段末帧的 IoU 均低于 .60，首折在转动或移动折后纸张之前已经发生。上一轮用近似预处理运行的补充样本 `paper_airplane_supp_complex_15` 的峰值 IoU 为 .574，连续帧判据未通过，独立保留作协议背景。[红纸折叠](evidence/V0/paper_airplane_supp_4.mp4) · [绿纸折叠](evidence/V0/paper_airplane_supp_complex_8.mp4) · [纸船首折](evidence/V0/paper_boat_59.mp4) · [补充样本](evidence/supplemental-anchor.json)

## V1｜在同场景换成实拍重编码

官方图像与同名录像的 raw frame 0 一致到平均 RGB 像素差 0.0056–0.0080（归一化到 0–1）。16 FPS 网格覆盖 29.97 FPS 原视频的 raw 0–172，包含三个首折标注 raw 104、144、118。三场景自提 codes 与 92 个官方 codes 的逐位置匹配为 39、46、45 个，开头 4 个位置全部相同。公开包缺少生成这些 codes 时的逐帧采样或运行记录，来源审计能证实同名场景和动作窗口的视觉对应。[原始录像散列与采样帧号](evidence/native-windows.json) · [逐位置 code 审计](evidence/code-alignment-audit.json)

绿纸 V1 的匿名录像显示纸张已折成并保持窄条，原 112 的饱和度阈值在低饱和的纸面留下许多孔洞，合格持有帧只剩 1 帧。将饱和度阈值设为 96 与 80 后，V1 的持有帧为 10 与 16，峰值 IoU 为 .905 与 .909，静态对照两次仍失败。原阈值的失败单独留表。低饱和时的掩码变化有逐帧图像可核对。[绿纸的完整纸面与原掩码](evidence/green-mask-audit.jpg) · [敏感性结果](evidence/saturation-audit/mask-saturation-sensitivity.json)

| 原视频 | 原阈值峰值 IoU | 终点 IoU | 原阈值持有帧数 | 视觉与几何复查 |
| --- | ---: | ---: | ---: | --- |
| `paper_airplane_supp_4` | .855 | .235 | 6 | 成功 |
| `paper_airplane_supp_complex_8` | .700 | .165 | 1 | 成功，掩码敏感性复查 |
| `paper_boat_59` | .818 | .411 | 6 | 成功 |

V1 在三个原视频都重现了首折。原饱和度指标独立通过 2/3，第三例由上述客观掩码复查和可见动作确认。固定 93 帧时，从同场景实拍自行提取的 codes 可以支持单步执行。[V1 逐帧读数](evidence/review-v1/visible-geometry.json) · [条件隐藏视觉记录](evidence/semantic-review-v1.json) · [V1 评阅包](evidence/review-v1/)

## V2｜同一实拍时间窗改为 29 帧

保持同一实拍时间窗及 16 FPS 渲染设定，均匀取 29 张不同的原画面并重新编码。第一帧和最后一帧与 V1 完全相同，code 数量从 92 变为 28，模型输出时长由 5.75 秒变为 1.75 秒。几何判据换算到相同的原视频时间轴，保留统一要求 4 个播放帧的敏感性读数。纸船的 29 帧真实序列只有连续 3 个采样点，统一要求 4 个帧会误判该真值。93 帧各组仍使用原来的四帧门槛。[时间轴和阈值定义](protocol.md)

## 编码上下文与证据范围

对同一完整原录像，将前 29 帧独立编码，四个案例合计保留了 **110/112** 个对应位置 codes。将 frame 28–56 精确相同的像素窗口截出、从时间零重新编码，合计只保留 **7/112** 个对应位置 codes。这个对照同时重置 causal encoder 的预历史和起始时间位置；结果直接说明实际发布 codes 会随编码边界改变，无法把同一段画面的 codes 当作固定原子动作。公开配置的 Q-Former 直接访问两个相邻的因果 latent 特征。论文中的前缀伪代码与这份 checkpoint 的具体实现分别保留在协议引用中。[上下文重置审计](evidence/code-alignment-audit.json) · [Q-Former 源码](https://github.com/ByteDance-Seed/VideoWorld/blob/3dc3e563e201cebab0e947177e79117c885ec3ba/VideoWorld2/videoworld2/latent_dynamics/modules/qformer_ldm.py)

三例来自公开示例，按上一轮粗解码预览选择。Visual review 由我在条件名隐藏的画面上做，独立人工盲评尚缺。匿名视频可用相同首折规则独立复核。结果只评估可见单步执行。公开实现使用现成 codes，完整 AR 策略没有复现。[维护者对发布范围的说明](https://github.com/ByteDance-Seed/VideoWorld/issues/16) · [V0 评阅包](evidence/review-v0/) · [复现说明](reproduce.md)

《Decodable, Not Transferable》的 Table 3 比较了三种表示在游戏内及跨游戏的动作标签读出。本轮直接观察真实折纸视频中的执行、持有和因果编码边界。[原文 Table 3](https://arxiv.org/html/2612.06101v1)
