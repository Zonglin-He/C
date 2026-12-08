# 冻结 JEPA 如何利用实拍反弹中的新增证据

2026-12-08 · Physics 101 实拍落体 · 冻结 V-JEPA 2 ViT-g

## 实验设置

复用 63 条已有实拍评估录像，覆盖七种物体和泡沫、玻璃、桌面。所有读出只使用金属和地毯的 37 条合格校准录像，并在每次适配时排除测试物体。泡沫等三种表面不参与读出拟合。这些测试录像曾用于上一轮外部轨迹修正。本轮首次对该组运行冻结 Predictor 并直接读出未来。任务为公开录像的衍生协议。[Physics 101 官方数据](https://phys101.csail.mit.edu/) · [原录像与筛选](physics101-held-surface.md)

各条件共享同一相对时钟。早截止观察到自动检测转向点的 +3 帧，晚截止到 +5 帧。两个截止点都重新从原始录像解码，逐条检查早前缀与晚前缀对应的前八帧完全一致。预测未来 +6 至 +11 帧，输出三组相邻两帧的平均位置。误差单位为接触前四帧的可见下落量。对象位置由前向 RGB 跟踪估计。显示的 95% 区间使用 10,000 次物体组配对重采样。七组的区间用于探索。

重复条件用两份 +3 帧填满 +4/+5 槽。真实前缀重新编码整段。末槽特征替换只把真实前缀的最后一个 tubelet 写回重复条件的 Encoder 输出，其余槽逐元素相同。负向、通道循环置换和空间位移只改同一槽，匹配原始特征差范数。加倍条件将原始特征差乘二。这里的末槽特征可以聚合其余已见帧的信息。Predictor 的查询索引始终相同。捕获阶段只收到可见像素，拟合阶段只读取旧表面的未来参考，先封存测试预测再评分。[协议](evidence/physics101-native-revision/protocol.json) · [可见截点和训练录像](evidence/physics101-native-revision/capture.json)

## Predictor 直读

| 可见证据与干预 | 同一 Encoder 定位头 MAE ↓ | Predictor 重拟合定位头 MAE ↓ |
| --- | ---: | ---: |
| 重复末帧 | .17793 | **.13888** |
| 两帧真实运动，重新编码前缀 | .15200 | .16030 |
| 只写入真实末槽 | **.14477** | .15498 |
| 等范数负向 | .20368 | .18177 |
| 等范数通道循环置换 | .17861 | .14932 |
| 等范数空间错位 | .25676 | .27179 |
| 加倍真实末槽增量 | .15687 | .16944 |

使用同一 Encoder 头，真实末槽相对重复末帧降低 .03316 [−.05791, −.01248]，相对等范数负向、通道置换与空间错位分别降低 .05890、.03384、.11199。全上下文改用真实视频的差为 −.02594 [−.05939, +.00037]。重拟合头下，真实末槽相对重复末帧的差变为 +.01610 [−.00048, +.03318]，且通道置换误差略低于真实末槽。两个头对末槽干预的收益差为 .04926 [.03223, .07521]。两个头的交互差同号出现在七种物体。重拟合头的重复条件绝对误差已经低于同一 Encoder 头的最佳干预。加倍未改善这次实拍预测。

RGB 的早、晚位移回归为 .11699 和 .09993，早、晚末帧持续为 .17284 和 .10140。它们使用可见轨迹和相同的独立校准划分。重拟合头在泡沫、玻璃、桌面上仅在玻璃出现轻微的真实末槽收益。按表面及逐对区间见结果表。[全条件误差](evidence/physics101-native-revision/evaluation.json) · [读出交互差](evidence/physics101-native-revision/readout-difference.json)

固定同一批特征和线性权重，把最大响应 patch 附近的局部重心改成全网格 softmax 重心。温度 .02 与 .05 时，同一 Encoder 头的真实末槽均继续受益，差值为 −.02472 与 −.01339。重拟合头的反应则从近零变为 −.01543 [−.02287, −.01003]，对应绝对 MAE 分别为 .10448 与 .31048。温度 .02 的重复条件为 .10410。读出函数足以改变是否观察到末槽收益，绝对误差仍需一起比较。[定位读出敏感性](evidence/physics101-native-revision/smooth-readout-evaluation.json)

## 表征的直接利用

另将 Encoder 的位置读出接到独立校准的线性位移映射。每条测试录像输出连续的未来坐标，不读取旧候选轨迹，也不从视频中检索答案。初步结果在相同晚前缀上读出两个或三个反弹坐标，仅改变给映射的坐标数量。三项 Encoder 坐标的 MAE .11449，晚截止的 RGB 坐标为 .09723，配对差区间 [−.00266, +.03268]。同样可见输入下，该 Encoder 路线相对重拟合的原生 Predictor 降低 .04580 [−.08652, −.00914]。这项对照针对当前定位头和读出映射，RGB 的点估计仍最低。[同前缀坐标对照](evidence/physics101-native-revision/observed-evaluation.json) · [配对区间](evidence/physics101-native-revision/observed-comparisons.json)

进一步从原录像只解码到 +3，封存早截止的 Encoder 特征。保持今后同一评分窗，直接外推的早截止 MAE 为 .16824，晚截止实帧为 .11449，差 −.05374 [−.08458, −.02392]。早截止用重复帧填齐并读出第三项坐标后，MAE 已达 .12010，因此真实运动相对等维重复对照的差为 −.00561 [−.03632, +.01875]。更多观测后的整体预测提高，但这条外推路径尚未分清真实新增运动与增加一个定位读出的增益。[严格早截止协议](evidence/physics101-native-revision/early-protocol.json) · [逐录像早晚对照](evidence/physics101-native-revision/early-evaluation.json)

## 复现

RTX 5090 上对全部 100 条原始录像运行冻结模型，耗时 68.7 秒，峰值分配显存 4.37 GiB。末槽等范数控制在计算精度下的最大绝对差为 0.000122。初次逐条推断中一个重复帧条件的位置比批处理差 .04837，记录在原始单条输出。项目局部定位头先取最大响应 patch 再在周围取重心，比较数值复跑时须固定批大小。入口将单条可见前缀复制四份以匹配 GPU 批处理形状，一条预先指定录像在两个截点重放后，各条件均与批量结果完全一致。[批量及干预代码](physics101_native_revision.py) · [原始视频入口](physics101_native_query.py) · [第一次单条输出](evidence/physics101-native-revision/runtime/query-3.json) · [固定批大小复核](evidence/physics101-native-revision/runtime/verification.json)

```bash
bash /tmp/stop-vti-control/run.sh physics101_native_revision.py capture
bash /tmp/stop-vti-control/run.sh physics101_native_revision.py predict
bash /tmp/stop-vti-control/run.sh physics101_native_revision.py score
bash /tmp/stop-vti-control/run.sh physics101_native_observed.py
bash /tmp/stop-vti-control/run.sh physics101_native_early.py capture
bash /tmp/stop-vti-control/run.sh physics101_native_early.py forecast
bash /tmp/stop-vti-control/run.sh physics101_native_early.py score
bash /tmp/stop-vti-control/run.sh physics101_native_readout_audit.py
```

本轮结果涉及短期实拍反弹及相机平面的自动位置参考。测试录像筛选要求未来能可靠跟踪，七种物体与当前表面划分限制了推广。干预的读出交互说明在解释 Predictor 效果时必须控制读出坐标。长期验证仍需不同的交互事件和独立录制批次。
