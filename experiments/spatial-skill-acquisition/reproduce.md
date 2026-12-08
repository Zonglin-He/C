# Reproduce the freeze-and-transfer comparison

Use the official checkout, snapshot revisions and data rules in [protocol.md](protocol.md). No model parameters are trained.

```bash
export VW2_ASSETS=/tmp/stop-vw2
export VW2_PYTHON="$(command -v python)"
export VW2_EVIDENCE="$PWD/evidence"
export VW2_FFMPEG="$(command -v ffmpeg)"
mkdir -p "$VW2_ASSETS"
git clone --depth 1 --filter=blob:none --sparse https://github.com/ByteDance-Seed/VideoWorld "$VW2_ASSETS/VideoWorld"
git -C "$VW2_ASSETS/VideoWorld" sparse-checkout set VideoWorld2
python source/download_weights.py
python source/craft_files.py keyframes.zip --index evidence/index-keyframes.json
python source/craft_files.py PaperAirplane.zip --extract "$VW2_ASSETS/craft" --match 'PaperAirplane/paper_airplane_supp_complex_(16|22|40|41)\.mp4'
python source/craft_files.py Buildingblock.zip --extract "$VW2_ASSETS/craft" --match 'buildingblock/buildingblock_tower_(7|12|14|15)\.mp4'
bash source/run_codec.sh
bash source/run_codec.sh --reversal-only
bash source/run_codec.sh --reconstruction-only
python source/aggregate.py evidence
PYTHONPATH=source python source/paper_geometry.py evidence
PYTHONPATH="source:$VW2_ASSETS/VideoWorld/VideoWorld2:$PYTHONPATH" python source/search_codes.py \
  --checkpoints "$VW2_ASSETS/checkpoints" --out evidence \
  --craft "$VW2_ASSETS/craft" --key-index evidence/index-keyframes.json
PYTHONPATH=source python source/verify_sources.py --craft "$VW2_ASSETS/craft" --evidence evidence
```

Use a CUDA-capable PyTorch environment with torchvision, Transformers, NumPy, OpenCV, Pillow, einops, Loguru and FFmpeg. The recorded run used the RTX 5090, PyTorch 2.15.0+cu132 and Transformers 4.57.6.

For the coarse clip exports, run `run_codec.sh --release-only`. It requires the released VAE and code bundle. Each video in the experiment directory is accompanied by an endpoint montage and paired metrics. Use `acquired-codes.npz`, `inverse-codes.npz` and `searched-codes.npz` to inspect the discrete inputs for the different procedures.

## Published-code DiT renderer

Load the released DiT and tokenizer in an inference-ready VideoWorld 2 Python environment. The smoke run uses the public 480×832 configuration, the first released video-code clip, 35 denoising steps, guidance of 7.0, and noise seed 0. Preparing the directory alias lets the upstream sampler locate its fixed negative embedding. The runner can use PyTorch implementations of two Transformer Engine operators for eager single-GPU inference.

```bash
project="$PWD"
mkdir -p "$VW2_ASSETS/renderer/checkpoints"
ln -s "$VW2_ASSETS/checkpoints" "$VW2_ASSETS/renderer/checkpoints/VideoWorld2_dLDM_2B"
cd "$VW2_ASSETS/renderer"
export PYTHONPATH="$project/source:$VW2_ASSETS/VideoWorld/VideoWorld2:$PYTHONPATH"
python -m render_release \
  --weights "$VW2_ASSETS/checkpoints" --out "$project/evidence" \
  --input "$VW2_ASSETS/VideoWorld/VideoWorld2/assets/videocraft_example/paper_airplane_supp_complex_15.jpg"
```
