"""Run observed-transition calibration on a single pre-contact video."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
from tempfile import TemporaryDirectory

import cv2
from decord import VideoReader
import numpy as np
import torch

from physion_prefix_calibration import OUT, base, observe, fit, forecast, innovation, last_step, PATCHES


@torch.inference_mode()
def infer(video, end):
    if end < 28:
        raise ValueError("The last observed index must be at least 28 for eight frames at stride four.")
    reader = VideoReader(str(video), width=256, height=256, num_threads=1)
    if end >= len(reader):
        raise ValueError("The observation cutoff is beyond the supplied video.")
    indices = range(end - 28, end + 1, 4)
    clip = reader.get_batch(list(indices)).asnumpy()
    frames = base.standardize((clip,))
    encoder, predictor = [m.cuda().eval() for m in base.load_models("vitg", base.CHECKPOINT)]
    z2, z3, z4 = (observe(encoder, frames, t) for t in (2, 3, 4))
    alpha, _, _, _, _ = fit(predictor, z2, base.norm(z3[:, -PATCHES:]))
    branches = {"native": z4, "calibrated": last_step(z4, alpha[:, None, None] * innovation(z4))}
    proj = base.projection(encoder.embed_dim)
    forms = base.fit_scores()
    result = {name: {} for name in forms}
    for arm, states in branches.items():
        x = base.summarize(forecast(predictor, states, 4), proj).cpu().numpy()[0]
        for name, (w, b) in forms.items():
            result[name][arm] = float(x @ w + b)
    return dict(indices=list(indices), prefix_sha256=sha256(clip.tobytes()).hexdigest(),
                alpha=float(alpha[0]), scores=result)


def verify():
    path = OUT / "predictions.json"
    assert base.digest(path) == (OUT / "before-score.sha256").read_text().strip()
    row = next(r for r in base.read(path)["rows"] if r["cohort"] == "independent")
    end = row["frames"][-1]
    reader = VideoReader(row["path"], width=256, height=256, num_threads=1)
    observed = reader.get_batch(list(range(end - 28, end + 1))).asnumpy()
    with TemporaryDirectory(prefix="je-acquire-") as d:
        prefix = Path(d) / "only-observed.mkv"
        writer = cv2.VideoWriter(str(prefix), cv2.VideoWriter_fourcc(*"FFV1"), 30., (256, 256))
        assert writer.isOpened()
        try:
            for rgb in observed:
                writer.write(np.ascontiguousarray(rgb[..., ::-1]))
        finally:
            writer.release()
        assert len(VideoReader(str(prefix))) == 29
        data = infer(prefix, 28)
    assert data["prefix_sha256"] == row["digest"]
    error = max(abs(s[k] - row["scores"][key][k]) for key, s in data["scores"].items() for k in s)
    assert error < 2e-4 and abs(data["alpha"] - row["alpha"]) < 2e-4
    base.save(OUT, "single-prefix-replay.json", dict(output=data, predictions=base.digest(path),
              scene=row["group"], raw_frames=29, score_max_error=error,
              alpha_error=abs(data["alpha"] - row["alpha"])))
    print("Single prefix replay", error, flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("video", nargs="?", type=Path)
    p.add_argument("--end", type=int, help="Zero-based final observed frame.")
    p.add_argument("--verify", action="store_true")
    args = p.parse_args()
    if args.verify:
        verify()
    else:
        if args.video is None or args.end is None:
            p.error("provide the video and --end")
        print(json.dumps(infer(args.video, args.end), indent=2))
