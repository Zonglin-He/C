# HowToChange 跨对象视觉变化 pilot

## 共享数据

使用 VidOSC 的 HowToChange 人工时序标注，按 OSC、原视频 ID 和片段文件名对齐作者关联的 WhereToChange 公开实拍节选。对 630 个去重片段检查每秒原视频帧的对象状态掩码。其公开截取窗口与 HowToChange 时间轴可能有偏移，故用发布帧自带的 actionable/transformed 掩码确定真实起止状态，按 CRC 校验每个 ZIP 文件成员。使用发布图像的全图像素缩放填充，掩码及标签不进入模型。四候选是公开数据的衍生评价。[HowToChange 作者仓库](https://github.com/facebookresearch/VidOSC) · [WhereToChange 作者仓库](https://github.com/priyankamandikal/spoc)

| 变化 | 具备有序起止实拍状态的片段 |
| --- | ---: |
| 剥皮 | 73 |
| 切片 | 118 |
| 压碎 | 11 |
| 融化 | 16 |
| 切块 | 151 |
| 刨丝 | 42 |
| 磨碎或擦碎（grating） | 40 |

剥皮、切片、切块与刨丝进入主评估。压碎和融化保留在数据筛查记录，这两个类别无法以当前规模同时保留八个支持片段和满足独立留出的类别下限。对象以官方 noun 类别为单位全局分组。共享清单包含 **55 个支持片段、16 个实现验证、32 个开发、128 个确认**，每个原始视频只出现一次。Diffusion 的 16 个开发及 48 个确认 episode 是相同清单中的固定子集。正确与错误支持都从另一个对象组抽取，按查询起始 RGB 接近程度排序，1/2/4/8 是同一顺序的嵌套子集。模型不读取对象名、动作名或查询终点。[状态筛查](evidence/state-scan.json) · [固定对象划分](evidence/split.json)

每个 episode 含同视频真实终点、时间不同的未变化状态、另一真实动作的结束状态，以及同片段部分变化状态或另一个真实错误动作。错误动作候选优先同一官方对象类别，并按起始 RGB 接近程度选择。候选位置随机固定。评估区分所有候选与恰好能匹配同对象的子集。

## Pilot A

冻结 DINOv2 ViT-L/14，使用 224 像素输入的 CLS 及四乘四局部特征。Frozen 使用原始状态相似度。kNN、Mean 与 R4 分别使用最近示范、平均及状态相似度加权的变化向量。R5 保留局部相对位置匹配与支持集加权线性适配，将原合成网格对象权重换成从真实影像的 patch 特征提取的权重。Kernel Ridge 对单位归一化特征拟合状态依赖的变化向量，RGB 控制使用同一核与模型族。用 32 个开发 episode 选择全局或局部特征及核参数，分别锁定每个 K 的最强基线。主比较锁定 K=8。所有预测在读取查询候选与真实终点误差前完成。对照为正确、反向、错误、无示范。以原视频配对重采样，同时给出对象级聚类区间。[DINOv2 发布](https://github.com/facebookresearch/dinov2)

## Pilot B

采用 VisualClozePipeline-384 的完整权重，30 步，正式种子固定 0、17、37。首先复现 10 个官方示例的 384 生成阶段，再使用固定通用布局语言复跑同样的输入。该布局语言不含物体或变化词。之后在共享实拍数据做视觉正对照，再进入完整对比。[VisualCloze 论文](https://openaccess.thecvf.com/content/ICCV2025/html/Li_VisualCloze_A_Universal_Image_Generation_Framework_via_Visual_In-Context_Learning_ICCV_2025_paper.html) · [Diffusers 接口](https://huggingface.co/docs/diffusers/api/pipelines/visualcloze) · [完整权重](https://huggingface.co/VisualCloze/VisualClozePipeline-384)

No Demo、Single Demo、Native ICL、Wrong Demo 使用同一官方生成入口。两个独立示范分支有一致的目标位置编码、噪声、时间步和目标状态。融合只替换目标区域的速度，其他区域用各自分支的速度。Adaptive 的分支权重由支持间留一预测的速度误差确定，每个方向使用三个噪声水平。Best-of-Two 使用相同单示范网格、两次独立完整生成，并用支持变化方向与查询外观的一致性选取。该选择不读取真实查询未来。记录生成 NFE、分支的图像和文本 token、支持校准 NFE、耗时及显存。Native ICL 的图像 token 数与两分支不同，保留真实计算量。

两名评阅者分别对匿名结果判断状态变化和查询身份保持，分歧复核。评阅者可看到同一任务的正确实拍示范、查询起点和输出，条件及真实查询终点均隐藏。任一判断为否，联合成功为否。不同种子的结果按原视频聚合后再做配对比较。官方演示、接口验证和正式语义得分分别记录。

## Pilot C

冻结本地 Qwen3-VL-8B-Instruct，采用相同的 16/32/128 及四个真实候选。所有视觉试验使用固定通用说明，模型从 A/B/C/D 对应 token 的 logits 作受限选择。候选图参与模型判别，无需输出自然语言解释。零示范仅含查询和候选。正确、错误视觉 ICL 各使用两组连续的视觉前后示范，错误示范来自单一其他变化。Text ICL 使用同一个冻结模型给支持前后帧写的一句话描述，只在文本对照中使用。

Hidden-state 实验在 decoder 第 21 层读取两个正确视觉支持的末位置隐状态，减去由两个起始图各自重复得到的等长度静态支持隐状态。向各查询末位置加上该方向，幅度为原隐状态范数的 0.12 倍。参数全冻结，配置固定，查询条件中只保留查询图和候选图。不同视觉分支带来的文本语义计算仍属于基础模型能力范围。

反事实在 128 个确认案例中按相同官方对象类别、不同动作配对。先在对象组中最大限度配对未使用的独立视频，再按起始影像 RGB 相近程度配合。取一条起始图和统一的四候选，每个规则的目标分别为两个真实终点。两条正式条件仅交替两组视觉示范，图像和候选位置整组保持。两种错误示范来自其余两个动作。备选终点属于同对象类别的另一实拍实例，因此正确反事实基于类别层面的可见变换。报告两条件都答对、任意翻转和正确目标方向的 logit 边际变化。所有方法可见相同的固定候选。相同候选静态得分的零示范对照可分辨只因答案先验产生的表现。[Qwen3-VL-8B-Instruct](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) · [Watch and Learn](https://arxiv.org/html/2610.30913v1)
