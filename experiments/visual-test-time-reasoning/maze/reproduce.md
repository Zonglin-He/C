# Reproduce the Maze runs

The [protocol](protocol.md) identifies all source and model revisions. Check out those two repositories, using `VisualPlanning` and `LVM` under the asset directory. Place the released model config and generation config in `maze/` and the Muse decoder config in `muse/`. The linked Hub revisions contain the configs. Set up the upstream import and fetch the verified weight files with these commands.

```bash
export VPRL_ASSETS=/tmp/stop-vprl
mkdir -p "$VPRL_ASSETS/imports"
ln -s "$VPRL_ASSETS/LVM/evaluation/vqlm_demo" "$VPRL_ASSETS/imports/vqlm"
python ../source/download_weights.py
export VPRL_PYTHON="$(command -v python)"
export VPRL_OUTPUT="$PWD"
bash ../source/run_maze.sh all
```

The GPU runtime uses PyTorch with CUDA, Transformers, Safetensors and Accelerate. The upstream image decoder and action parser also import NumPy, OpenCV, Pillow, einops, Matplotlib and Weights & Biases. The run sets Weights & Biases to disabled. Run the commands from this report directory.

`run_maze.sh smoke` saves the first 20 sequences and their per-token scores. `run_maze.sh all` can resume after completed scenes. It runs the 32 development scenes, locks the selector and rollback signals, and then runs the 128 confirmation scenes. Each comparison saves an image archive keyed by the digest of the underlying visual tokens and stores the image sequence order in the scene metrics. The two `*-config.json` files capture the settings actually used. `summary.json` reports the separate output-token and forward-token-budget comparisons.
