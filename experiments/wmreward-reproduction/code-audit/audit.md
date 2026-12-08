# WMReward 公开实现审计

固定版本是 WMReward `f2af53737f64f12915f249f3ad18012e6afea1ba` 和 MAGI 子模块 `27e0a2ebc376039a548bb257dbef12e7c94bec02`。审计对象是公开实现。原论文生成候选和当时的完整运行配置尚未取得。上一轮的独立固定池 BoN 通过独立评分器完成，其余弦已沿特征维计算。

## 1. MAGI 引导和独立评分使用了两个不同的损失

预测与目标 shape 为 `[batch, token, feature]`。独立评分器沿 `dim=-1` 逐 token 比较特征方向，再对 token 平均。MAGI 的 `cross_chunk_guidance` 沿 `dim=1` 逐特征通道比较 token 上的响应，再对通道平均。两者归一化分母不同。此处 `dim=-1` 修复按公开独立评分器的目标对齐。独立评分器的代码仍可作为独立 BoN 复验基线。

固定 24 场景×8 实际 MAGI 视频，分别从原始发布的 3 秒条件片段和候选首秒提取 ViT-G 表征。对同一组特征执行公开函数里提取的两行损失，唯一改变为 cosine 的维度。原始 RGB 采用 24 FPS，重用 MAGI 的时序插值到 16 FPS，并沿用 48 帧上下文、16 帧目标的 causal mask。预测器每场景复用一次，逐场景在候选 0 上验证它与完整输入下的 masked prediction 对齐。该测试使用已经解码的候选和公开原始条件片段。物理标签是上一轮归档 Q 与采用相同两次真实录影归一化的 IQ*。

| 余弦计算 | 冻结候选中选中原版 Q | 冻结候选中选中 IQ* |
|---|---:|---:|
| 发布 MAGI 的 `dim=1` | 47.46 | 41.29 |
| 改为 scorer 的 `dim=-1` | 55.28 | 46.45 |
| 修复前后配对差，95% CI | **+7.83 [2.08, 14.78]** | **+5.16 [0.66, 11.77]** |

两种计算在 **11/24** 个场景选出不同候选，场景内两种分数排序的平均 Spearman 为 0.726。修复后相对同池随机的原版 Q 差为 +2.16，95% CI [−4.29, 7.66]。配对区间使用 24 个独立场景重采样。对候选 0 的目标表示回传，两种损失的梯度余弦平均仅 0.239。用五类各一个场景检查实际 ViT-G 到 RGB 的梯度，使用原条件最后一秒和候选首秒，两个梯度方向的余弦为 0.268–0.912。该测试回传到候选 RGB，尚无经 MAGI VAE 与去噪过程重跑的指标。

改选的 11 个场景中，10 个原版 Q 提高，1 个下降。最大改善是多米诺。发布版选候选 5（Q 25.19），紫色骨牌离开桌面快速弹起，其余大多直立。改轴选候选 7（Q 84.56），画面出现连续倒下，尽管速度和倒伏排列仍有差异。探索性地移除该病例，原版 Q 的配对差仍为 +5.59 [0.99, 11.06]，IQ* 为 +2.44 [0.03, 4.84]。

[多米诺 A/B 图](evidence/axis-domino.jpg) · [去除该例的敏感性](evidence/domino-leave-one-out.json)

[逐视频余弦分数](evidence/axis-72.jsonl) · [同池排序配对统计](evidence/axis-impact.json) · [RGB 梯度](evidence/rgb-gradients.json)

[独立评分器的余弦](https://github.com/facebookresearch/WMReward/blob/f2af53737f64f12915f249f3ad18012e6afea1ba/utils.py#L848-L850) · [MAGI 引导原行](https://github.com/YuanJianhao508/MAGI-1/blob/27e0a2ebc376039a548bb257dbef12e7c94bec02/inference/pipeline/video_generate_longcontext_skip_guidance.py#L852-L877) · [单行修复](patches/magi-guidance-axis.patch)

## 2. 生成包装器

| 问题 | 最小复现结果 | 本地修复 |
|---|---|---|
| 输出时间基准 | 原始 120 帧、24 FPS 的候选，走公开 `generate_videos` 和实际导出器后为原时长 3 倍。120 帧被写成 8 FPS、15 秒。 | 使用 MAGI runtime 的 24 FPS，得到 5 秒文件。 |
| 同机并行任务共享条件路径 | 两个 worker 分别写入红图与绿图，在可控调度下，原路径给红图 worker 读回了绿图。rejection 的文件名同样只含候选编号。 | 每次 I2V 调用使用独立临时目录。相同调度恢复各自的输入。 |
| `vanilla` 和 `rejection` 传入非零引导 | 三个模式都设置 `guidance_scale=.001`，MAGI 的 integrate 路径调用引导，符合上下文和步数条件时会修改 velocity。 | 仅 `guidance` 开启引导，后端在 scale 为 0 时提前返回。 |
| 命令行 seed 被覆盖 | 外层 seed 42 和 43 在相同 config seed 的构造逻辑后产生相同起始随机数。该试验比较不同启动，单进程连续生成候选会继续消耗 RNG。 | 构造完成后设置 CLI seed，并在 runtime config 保留。 |
| V2V 条件路径接错 | 公开 batch 包装器把普通视频输入取首帧送到 I2V。文件名包含 `5frame` 时，把帧列表交给 `Image.fromarray`，最小测试抛出异常。 | 视频输入走已有 `run_video_to_video`。图像输入走 I2V。 |
| 缺少 JEPA 模型时 fallback 缩进错误 | 候选文件存在时没有填入 loss，最终 `argmin([])` 报错。 | 在采样前验证三个评分模块，缺失时报告具体错误。 |

生成包装器验证替换了 24B 采样器，保留了包装器的参数、读取和导出路径。时间基准比较使用同一份真实 MAGI 候选作输入。条件竞争用两个同步 worker 复验。备选修复补丁保留在本地。

Physics-IQ 的评估器读取开头五秒。8 FPS 错误输出的前五秒读取的是源视频帧 0–39，最后一帧实际只到 **1.625 s**。在 8 FPS 对照中保留原时间轴时，最后采样帧来自 **4.875 s**。固定每场景候选 0、公开 8 FPS 参考和同一个 MSE 分量，正确计时的均值为 0.003013，错误计时为 0.003641，配对差 +0.000628，95% CI [−0.000135, 0.001682]。这一对照验证了评估窗口切错的后果，MSE 只是 IQ 的单项分量。

[实际导出文件 15 秒](evidence/fps-fixture/released.mp4) · [修复后 5 秒](evidence/fps-fixture/repaired.mp4) · [时间 A/B 逐场景](evidence/timing-impact.json)

[包装器发布代码](https://github.com/facebookresearch/WMReward/blob/f2af53737f64f12915f249f3ad18012e6afea1ba/generator_i2v_multinode.py) · [后端引导条件](https://github.com/YuanJianhao508/MAGI-1/blob/27e0a2ebc376039a548bb257dbef12e7c94bec02/inference/pipeline/video_generate_longcontext_skip_guidance.py#L718-L731) · [外壳 A/B 记录](evidence/wrapper-probes.json) · [外壳补丁](patches/wmreward-wrapper.patch) · [零引导后端补丁](patches/magi-skip-zero-guidance.patch)

## 3. 默认时间窗聚合会改变模型结论

独立 CLI 固定用 mean。生成脚本的 rejection 命令行默认使用 max 且 stride 为 4。公开 shell 将二者显式设置为 mean 和 stride 8，paper Appendix A 报告 stride 8。这里使用上一轮缓存，只切换 mean / max，保持 stride 与候选完全相同。差值采用 24 个场景配对 bootstrap，20,000 次。

| 权重与帧采样 | max 改选 | max − mean 的 Q 差，95% CI |
|---|---:|---:|
| ViT-G 49 帧 | 11/24 | −0.91 [−2.89, 0.72] |
| ViT-G 120 帧 | 11/24 | −4.06 [−13.91, 2.65] |
| ViT-H 49 帧 | 9/24 | −0.10 [−2.36, 1.95] |
| ViT-H 120 帧 | 15/24 | −6.48 [−12.69, −1.53] |

[生成脚本默认值](https://github.com/facebookresearch/WMReward/blob/f2af53737f64f12915f249f3ad18012e6afea1ba/generator_i2v_multinode.py#L607-L612) · [公开 shell 显式设置](https://github.com/facebookresearch/WMReward/blob/f2af53737f64f12915f249f3ad18012e6afea1ba/generation/generate_i2v_magi1_multinode.sh#L37-L81) · [逐场景切换影响](evidence/aggregation-impact.json)

## 4. MAGI 子模块的可选 SMC 分支

该分支确实会把同一噪声 `repeat` 给所有粒子。测试中设定四粒子，原版只有一份独立初始 latent，修复后有四份。另有一处是在评分函数内把刚评估候选写入下一次候选的上下文，真实源码与小张量 fixture 的合成测试里，调整相同候选的迭代顺序可使同一候选的 loss 改变 **0.244**。修复后相同候选的分数独立于遍历顺序，赢家提交之后才更新历史。SMC 的归一化还遗漏了除以 255，测试中标准化后的输入峰值达到 1125，修复后为 2.50。SMC 同样存在余弦维度差异。补丁针对发布入口的单任务调用，完整 MAGI 生成结果仍需验证。WMReward 论文 Table 6 的 SMC 对比使用 vLDM，当前证据的范围是公开 MAGI 子模块。

[公开 SMC 源码](https://github.com/YuanJianhao508/MAGI-1/blob/27e0a2ebc376039a548bb257dbef12e7c94bec02/inference/pipeline/video_generate_smc.py) · [论文 Table 6](https://arxiv.org/html/2601.10553) · [SMC A/B](evidence/smc-probes.json) · [SMC 补丁](patches/magi-smc-repair.patch)


## 5. 余弦轴修复的留出场景

在原始 24 个物理场景全部排除后，从同一公开候选库的剩余场景按固定散列种子选 24 个场景，每场景仍取前 8 个候选。初始池已覆盖公开库的全部热学、磁学物理场景，因此留出为 14 个固体力学、7 个流体和 3 个光学场景。权重、前 3 秒条件、首 1 秒候选、采样、评分和 bootstrap 完全沿用首次规则。留出实验的外部质量标签使用独立发布的逐候选原版 Q。

[留出清单](evidence/heldout/pool.json)

留出 24 个场景、192 条候选全部完成。原轴与修复轴在 **13/24** 个场景改选，场景内排序的平均 Spearman 为 **0.797**。原版 Q 从 56.97 到 56.43，配对差 **−0.54**，95% CI **[−8.57, 6.51]**。表示梯度方向差异在留出集复现，两种目标梯度的平均余弦仍约为 **0.239**。候选改选和梯度变化可重复，提高原版 Q 的平均收益在这批留出场景中未复现。

[留出逐候选打分](evidence/heldout/axis-72.jsonl) · [留出逐场景统计](evidence/heldout/axis-impact.json)

## 可支持的结论

同名 reward 在公开引导与独立评分路径中对应不同函数，修复影响候选排序和实际 ViT-G 对像素的梯度。包装器的计时、条件共享和模式错接由实际入口函数的受控测试确认。数值上的离线物理收益随场景子集变化。使用同一生成器、相同初始噪声和论文协议做完整去噪 A/B，才可判断修复后的生成质量与原论文结论。
