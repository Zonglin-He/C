# Wan 权重打包方式

原协议的模型是冻结的 Wan2.1-T2V-1.3B。下载时改用同模型的公开 BF16 打包，以减少传输量。使用 Comfy-Org 仓库锁定提交 d6258323e18f14c60d37899da97ca555f3118259 的 T2V 1.3B Transformer 和 Wan 2.1 VAE，校验 SHA-256，按 Diffusers 官方转换函数映射字段，严格检查所有参数及形状。模型结构配置来自 Wan-AI 官方 Diffusers 仓库 0fad780a534b6463e45facd96134c9f345acfa5b。实际推理保持原协议，VAE 以 FP32 计算，DiT 以 BF16 计算。

[公开打包](https://huggingface.co/Comfy-Org/Wan-2.1) · [官方配置](https://huggingface.co/Wan-AI/Wan2.1-T2V-1.3B-Diffusers) · [官方转换实现](https://github.com/huggingface/diffusers/blob/main/src/diffusers/loaders/single_file_utils.py)
