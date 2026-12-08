# 复现共享实验

本次运行目录为 `/tmp/stop-change-pilot`。本目录的 `evidence` 保存冻结名单、每张 JPEG 文件的来源与散列、模型输出和统计。复现使用 Python 3.12、PyTorch CUDA、Transformers 4.57.6、Diffusers 0.36.0、Accelerate、NumPy、Pillow 和 Requests。VisualCloze 的 CPU/GPU 分配和 T5 分词另外使用 psutil、sentencepiece 和 protobuf。

## 共享数据

在 `/tmp/stop-change-pilot` 保存 HowToChange 的 `data_files/howtochange_eval.csv` 为 `annotations`，`data_files/osc_split.csv` 为 `osc_split`。Archive 程序只取 WhereToChange 公开 ZIP 的目录及所需成员，并核验成员的 CRC。图像数据在相同路径下供三个 pilot 使用。 [数据来源](protocol.md)

```bash
root="$PWD"
assets=/tmp/stop-change-pilot
export PYTHONPATH="$root/source:$PYTHONPATH"
python -m archive "$assets/wtc-index.json"
python -m shared_data scan --assets "$assets" --out "$root/evidence"
python -m split "$root/evidence"
python -m shared_data frames --assets "$assets" --out "$root/evidence"
python -m episodes --assets "$assets" --out "$root/evidence"
```

## 模型与评分

DINO 权重使用 `facebook/dinov2-large` 的 `47b73eefe95e8d44ec3623f8890bd894b6ea2d6c`。VisualCloze 使用 `VisualCloze/VisualClozePipeline-384` 的 `59c469d2772d927ffe55f3543c4d3bd556fd46a4`，并从作者仓库获取官方图片和提示生成脚本。Qwen3-VL-8B-Instruct 使用本机 `0c351dd01ed87e9c1b53cbc748cba10e6187ff3b` 完整快照。计算代码可读本地 snapshot，避免每次试验重新下载。

```bash
python -m dino_pilot --rgb-only --assets "$assets" --out "$root/evidence"
python -m dino_pilot --assets "$assets" --out "$root/evidence" --weights "$assets/dino-snapshot"
python -m vlm_pilot --assets "$assets" --out "$root/evidence" --weights "$local_qwen_snapshot"
python -m compare_pilots "$root/evidence"
python -m diffusion_pilot official-semantic --assets "$assets" --out "$root/evidence" \
  --weights "$assets/visualcloze-snapshot" --repo "$assets/VisualCloze"
```

VisualCloze 官方语义复验后，`official-visual` 用相同的示例及布局文本验证无语义提示基线。共享实拍正对照使用 `native-visual`，门槛达成后使用 `full-visual --cohort dev` 和 `full-visual --cohort test`。各阶段题目与候选立场均由冻结清单确定。两位评阅者从 `diffusion_review prepare` 生成的匿名材料分别独立填写两个布尔字段，分歧保存于 `adjudicated.json`，`diffusion_review score` 汇总。实际生成、人工评分和计算对齐验证各自有记录。

## 固定查询的视觉变化迁移

前置文件为共享数据流程的输出、`evidence/vlm/counterfactual-roster.json` 和上述本地 DINO 权重。特征提取另外使用 SciPy。进入本目录并启用同一 Python/CUDA 环境后运行以下命令。

```bash
export PYTHONPATH="$PWD/source:$PYTHONPATH"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3
python -m paired_change_data images
python -m paired_change_features
python -m paired_change_transfer
python -m paired_change_data masks
python -m paired_change_transfer --oracle-mask
python -m paired_change_pixels
```

首个评分命令不加载标注前景，第二次评分检查未标注分支逐项一致，并输出带标注前景的诊断。文件位于 `evidence/paired-change`。帧和掩码账本记录了公开归档成员及其 CRC，特征和预测账本记录 SHA-256。 [结果与逐组预测](evidence/paired-change/report.md)

## 匹配首尾与全部画面的事件顺序复验

沿用固定查询及冻结 DINO 环境。冻结 V-JEPA 2 ViT-H 的公开权重和源码使用既有 IntPhys 2 实验的本地路径，入口由 `/tmp/stop-physical-current` 指向。主数据、修正回路、原生预测和独立确认共用视觉帧解码和评分代码。

```bash
python -m temporal_chain_data
python -m temporal_chain_audit
python -m temporal_chain dino
python -m temporal_chain jepa
python -m temporal_chain score
python -m temporal_chain_simple
python -m temporal_chain_bridge
python -m temporal_chain_native
python -m temporal_chain_compare
python -m temporal_chain_confirmation data
python -m temporal_chain_confirmation run
python -m temporal_chain_compare --output "$PWD/evidence/temporal-chain/confirmation"
```

[结果、像素核验及逐组分数](evidence/temporal-chain/report.md)

## 端点和中间事件赋值

以下命令读取上一节已冻结的两份查询清单及特征。DINO、RGB 与逐帧 JEPA 沿用已有缓存。整段 JEPA 编码读取同一批原图。特征干预与组合求解不更改原对照文件。

```bash
python -m temporal_chain_assignment
python -m temporal_chain_context
python -m temporal_chain_assignment --contextual evidence/temporal-chain/assignment/context.npz
python -m temporal_chain_projection
python -m temporal_chain_assignment_report
```

[端点与中间事件赋值结果](evidence/temporal-chain/assignment/report.md)

## 中间事件绑定、播放方向与单次决策更新

沿用已固化的 86 组原视觉片段与原先的模型。固定候选，分别切换同一组示范素材的中间事件配对与播放方向。

```bash
python -m temporal_chain_crossed
python -m temporal_chain_crossed_native
python -m temporal_chain_crossed_update
python -m temporal_chain_crossed_report
python -m temporal_chain_infer --verify
```

单条件入口为 `python -m temporal_chain_infer path/to/panels.npz`。NPZ 的 `pixels` 是 `uint8` RGB 数组，形状为 `N × 224 × 224 × 3`。`demonstrations` 和 `candidates` 是这些图的整数索引，分别组织为 `组数 × 4 × 10 × 2` 与 `2 × 10 × 2`。每组包含四段已观察的双面板示范，后两轴是时刻和面板。两个候选包含相同事件的两种先后方向。若原图做过填充，可附 `N × 256` 的 `valid` 数组标出每个 patch 中有效画面比例。入口会打印候选索引和边际，平局时输出 `null`。

[四项交叉与追加示范结果](evidence/temporal-chain/crossed/report.md)

## 跨录像事件对应

这些命令沿用同一批原图、冻结模型和四条件候选。先提取局部分布描述，再分别更换视觉端点示范、估计角色内的外观变化，并检验单独替换中间关系方向的诊断条件。正式分数与离线有真身份的读出分文件保存。

```bash
python -m temporal_chain_patch_kernel
python -m temporal_chain_cross_video
python -m temporal_chain_role_metric
python -m temporal_chain_relay_support
python -m temporal_chain_correspondence_report
```

[完整结果与逐组配对](evidence/temporal-chain/crossed/correspondence/report.md)
