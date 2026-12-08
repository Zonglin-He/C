# WMReward 原生排序复验协议

## P0 官方方法和数据

WMReward 的论文 Table 1 报告 MAGI-1 24B V2V 的原版 Physics-IQ 从 55.22 升至 60.34（BoN-16）。本文使用独立发布的 GeoPhys MAGI-1 24B V2V 候选，在共享候选上复验纯筛选。论文原始 16 条候选池没有在核查过的官方仓库、项目页及论文补充入口中找到。GeoPhys Table 2 在自己的 198 输入、16 候选设置中也报告了 WMReward 的 50.01 → 62.29。三个实验的候选预算和统计口径需要分别解读。

- [WMReward 论文与附录](https://arxiv.org/html/2601.10553)
- [WMReward 固定提交](https://github.com/facebookresearch/WMReward/tree/f2af53737f64f12915f249f3ad18012e6afea1ba)
- [V-JEPA 2 固定子模块](https://github.com/facebookresearch/vjepa2/tree/c2963a47433ecca0ad4f06ec28bcfa8cb5b5cefb)
- [Meta ViT-G 发布权重](https://huggingface.co/facebook/vjepa2-vitg-fpc64-256/tree/875c192b7b704b87d1e1d99345769632dd5f739a)
- [GeoPhys Table 2](https://arxiv.org/html/2606.20707#S4.SS3)
- [GeoPhys 固定候选视频与逐项 Q](https://huggingface.co/datasets/CInterno/GeoPhys-features/tree/6037c120791d6369170bb5034e622b19faf36f45/videos)
- [原版 Physics-IQ 指标代码](https://github.com/google-deepmind/physics-IQ-benchmark/tree/1f86fc8ef8e0d0a2973a927a165ea61f668f5549)

根据固定种子对场景名做 SHA-256 排序，抽取 8 个固体力学、6 个流体、5 个光学、3 个热学和 2 个磁学场景。每个物理场景取散列顺序第一的视角，使用编号 0–7 共 8 个候选。抽取规则先于任何本地 WMReward 结果，选择只看类别、场景、视角和编号。相同物理场景的其他视角不纳入推断。原始编码视频随证据保存，192 项对应的一一映射和 SHA-256 见 `evidence/pool.json` 与 `evidence/pool-audit.json`。

原版 WMReward 的公开单视频 CLI 将 120 帧均匀抽到 49 帧，按每窗 16 帧、前 8 帧为上下文、stride 8，在 256×256 上预测。两个视觉编码分支按官方 CLI 使用相同权重。每个目标 patch 的误差为 1 − cosine similarity，按时间窗和 patch 平均得到 surprise。报告沿用 CLI 的 similarity = 1 − surprise，选择最高分。记录原样捕获自官方 cosine 运算，平均应和原生结果一致。当前 argparse 默认 stride 是 8，工具函数的缺省值是 2。保留原始 120 帧的 24 FPS 支路使用同一规则进行 14 窗评分，和公开 CLI 的 5 窗结果分别报告。

ViT-G 主分支固定使用子模块的在线 encoder 与 predictor。Meta 转换版的下载校验 SHA-256 为 `f205e77aa2ade168db6b09d4bc420d156141f64ab964278a9c181a2bdf2a232b`。依据转换脚本逆映射名称、合并 Q/K/V，并严格核对键及形状。原始 Meta .pt 文件的两个在线 encoder 张量和一个 predictor 张量逐字节等于转换权重。检查保存在 `evidence/weight-identity-validated.json`。ViT-H 使用同一旧版 hub 装载口径的公开 H 权重。

## P1–P2 比较及诊断

主比较是 BoN-8 与同池均匀选择的配对 Q 差。编号 0 基线作为次要参照。N ∈ {1, 2, 4, 8} 的缩放曲线对 8 条候选的全部 N 元子集等权枚举。全部统计以 24 个独立物理场景等权，95% 区间为场景配对 bootstrap（20,000 次，种子 20261207）。编号更小的候选打破完全平局。Q 使用作者公开的 original Physics-IQ per-candidate score，以这 24 个场景的逐项平均作为 pilot 指标。作者发布的官方完整 benchmark 汇总和本实验逐项 Q 均值具有不同口径。

每个场景的离线 Oracle 取该池最高 Q。记录 Oracle − WMReward 差、Oracle 命中、同场景 Spearman、按类别的描述性统计，以及 Q ∈ {40, 50, 60, 70} 下的池内覆盖和排序漏选。Q 阈值只用于描述不同分数水平的覆盖。物理成功需要事件级可观察证据或真人盲评。人工审核包中把排序选中、编号 0 和 Oracle 的配对随机置换，评审记录事件是否出现、物理偏好和理由。

复核包括低覆盖 3 例、Oracle 差最大 5 例及双基线均改善且 Oracle 差最小的 3 例。病例图包含参考片段、候选和实际 patch surprise。局部热区表示预测差异，事件重要性需要结合视频检查。对运动的检查使用在统一尺寸、相同采样下的平均相邻 RGB 帧绝对差。用原版 Physics-IQ 的官方组件代码另算逐候选四项分数，并使用本批场景的两次独立真实录影归一化。空掩膜归因比较同时给出原版公式与近期 IQ* 公式。该归一化覆盖本批 24 场景，不直接对齐全榜的场景集合。

## 重跑

`source/pool.py` 重建固定候选清单与视频。输入是固定版本的 GeoPhys 元数据、Hugging Face 文件清单、两个官方 GitHub tree 记录以及原版 Physics-IQ descriptions CSV，保存在 `/tmp/stop-wmreward`。 `source/references.py` 下载真实参考片段。`source/native_reward.py` 直接调用官方 `compute_vjepa_loss_sliding_window`，也可通过 `--cli VIDEO` 执行官方命令行入口。`source/analyze.py` 生成逐候选 CSV、逐场景 CSV 和汇总 JSON。`source/cases.py` 生成可视化与真人盲评材料。依赖包括 CUDA PyTorch、torchvision、decord、safetensors、NumPy、SciPy、Pillow、einops 及官方脚本的 diffusers 依赖。

```bash
A=/tmp/stop-wmreward
P=/home/administ/stop/ccfa-workfiles/experiments/wmreward-reproduction
bash "$A/run.sh" "$P/source/native_reward.py" --model vitg \
  --checkpoint "$A/vitg-snapshot/model.safetensors" --out "$P/evidence"
bash "$A/run.sh" "$P/source/analyze.py" --out "$P/evidence" --tag vitg-cli49
bash "$A/run.sh" "$P/source/cases.py" --out "$P/evidence" --tag vitg-cli49
```
