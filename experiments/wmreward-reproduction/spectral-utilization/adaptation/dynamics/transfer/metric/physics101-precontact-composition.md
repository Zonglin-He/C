# 接触前的视觉示范组合与反弹幅度推断

2026-12-08 · Physics 101 实拍落体 · 冻结 V-JEPA 2 ViT-g L28

## 协议

从已有的 Camera 1 归档中取 91 条新表面查询与 57 条旧表面录像，覆盖七个物体和五种表面。每个查询逐帧读取，看到连续三次向下运动且质心到达图像纵坐标 135–166 时停止。查询从 51 条可见轨迹生成，首轮 40 条有合格的金属参考示范，预测封存后 18 条有可用的首次反弹跟踪和接触前间隔。四帧锚点版改用终点度量所需的四帧前轨迹，重复锚点帧使 tubelet 读出对准相同参考时刻。该版封存了全部 51 条，最终可评分 23 条，涉及六个物体，两版共享同一批可见截止。未采用完整可见轨迹的案例不计入准确性分母。[Physics 101 官方数据](https://phys101.csail.mit.edu/) · [原始协议](evidence/physics101-precontact-composition/protocol.json) · [四帧锚点协议](evidence/physics101-precontact-composition/four-frame-anchor/protocol.json)

对目标物体 (o)、目标表面 (s) 和金属参考 (m)，分别观察目标物体在金属上的反弹，以及另一物体 (j) 在目标表面和金属上的反弹。用独立的冻结空间定位头提取示范的上升幅度，除以入射四帧可见下落量。每个参考对象每种表面只取第一条合格录像。预测取共同参考上的差分平均。

\[
\widehat r(o,s)=\mathrm{clip}\!\left(r(o,m)+
 \operatorname{mean}_{j}\big[r(j,s)-r(j,m)\big],0,1.5\right).
\]

两折按物体交换示范库和测试角色。每折的查询物体在目标表面上的录像只提供可见查询前缀，完整参考只在封存后用于评分。冻结模型和 RGB 两条路线共享配对、时钟和组合公式。原生 L28 查询回归使用另一折有完整示范的对象拟合。匹配协议给出每组示范的关联和目标表面。可选视觉选择器只看可见前缀，在另一批物体的库中检索目标示范。最终只输出连续幅度，无未来候选。此处的归一化位置是图像平面的量。[前向及预测代码](physics101_precontact_composition.py) · [四帧版本](physics101_composition_coverage.py) · [视觉选择器](physics101_composition_router.py)

## 结果

| 条件 | 首轮 18 条 MAE ↓ | 四帧锚点 23 条 MAE ↓ |
| --- | ---: | ---: |
| 仅查询，L28 岭回归 | .10395 | .09215 |
| L28 同物体金属参考 | .21100 | **.08769** |
| L28 正确表面组合 | .20673 | .08884 |
| L28 错表面组合 | .19440 | .09010 |
| L28 乱序示范组合 | .22194 | .07727 |
| L28 直接采用其他物体同表面幅度 | .18287 | .16940 |
| 完整 RGB 轨迹，同物体金属参考 | .08612 | .09079 |
| 完整 RGB 轨迹，正确表面组合 | **.07462** | .10452 |
| 完整 RGB 轨迹，错表面组合 | .08716 | .09991 |

上表使用逐帧核查后的修正真值。四帧锚点版 L28 正确组合相对错表面 MAE 差为 −.00127 [−.01396, +.01063]，相对同物体参考 [−.01615, +.02470]，相对仅查询 [−.10273, +.07070]。95% 区间按物体重采样，样本小。完整 RGB 也没有在两版中都获得正确表面的优势。首轮和复验保留所有自动结果、修正结果、RGB 等 tubelet 对照、反号、乱序和逐表面的结果。[初始自动结果](evidence/physics101-precontact-composition/evaluation.json) · [四帧自动结果](evidence/physics101-precontact-composition/four-frame-anchor/evaluation.json) · [首轮修正](evidence/physics101-precontact-composition/clock-audit.json) · [四帧修正](evidence/physics101-precontact-composition/four-frame-anchor/clock-audit.json)

四帧版中，冻结特征对绝对示范幅度与 RGB 轨迹的 Spearman 相关分别为 .975 和 .920，幅度 MAE .0204 和 .0324。对于 RGB 测得的表面效应绝对值至少 .03 的 17 个物体–表面对，L28 读出给出 15 个正确方向。首轮时该对照是 7/13。读出对已观察、较大表面效应的可靠性提升之后，跨物体的加法迁移仍未稳定超过基线。当前结果限制的是这套固定加法组合及其分母，不能据此判断表面作用一般可分解。[已观察示范读出](evidence/physics101-precontact-composition/four-frame-anchor/support-readout-audit.json) · [首轮读出核查](evidence/physics101-precontact-composition/support-readout-audit.json)

仅使用图像下部的 RGB 冻结距离检索，两个组分别取对表面 18/18 和 23/23，四帧版的 L28 幅度组合 MAE .11264。仅使用查询 L28 近邻检索时，四帧版取对 13/23，幅度 MAE .09143。本数据中视角、布景与表面有固定联系。像素检索命中只表明本组可用素材好分辨。[视觉检索逐例结果](evidence/physics101-precontact-composition/four-frame-anchor/router-evaluation.json)

## 时钟审核和复跑

自动规则有一条把第 18 帧的后续转向当作首次反弹。逐帧检查后使用第 11 帧的首次转向，归一化参考幅度由 .14819 改为 .28231。查询依旧在第 9 帧停止，修正只更新封存后评分。其余 22 条四帧版录像的自动转向均在查询后两帧。每物体一例的接触前图像检查覆盖整个首轮，其他记录仍是自动跟踪和转向。真实接触帧受运动模糊和帧率限制。[长间隔原始帧](evidence/physics101-precontact-composition/long-gap-check.jpg) · [接触前帧抽查](evidence/physics101-precontact-composition/contact-check.jpg)

RTX 5090 上，查询前缀采集与冻结前向耗时 50.9 秒，两折四帧示范采集耗时 40.8 和 43.6 秒，并行运行。独立从原录像运行一条测试查询，在 14 帧停止，两组示范输出与封存批量值完全一致。这条例子只验证实际输入与推断路径，未通过自动未来评分门槛。[原录像入口](physics101_composition_query.py) · [输入与输出](evidence/physics101-precontact-composition/runtime/output.json) · [复跑校验](evidence/physics101-precontact-composition/runtime/verification.json)

本轮建立了接触前实拍、无候选、可检查的视觉示范组合。冻结 L28 可读出的示范差异在跨物体后缺少对应的收益。当前环境仅含一个相机视角和有可追踪后续片段的小样本，错误关联与组合公式之外的物理因素均需在不同交互里进一步验证。
