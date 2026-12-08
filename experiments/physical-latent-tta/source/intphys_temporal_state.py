"""Infer independently grouped physical phases from crossed visual changes in four videos."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np

from intphys_discriminant_audit import clustered_differences
from intphys_discriminant_solidity import TEST as SOLIDITY
from intphys_occlusion_reasoning import normalize
from intphys_temporal_state_capture import OUT as TRANSFER
from intphys_temporal_state_capture import ROOT, SAMPLES
from intphys_track_capture import OUT as CONTINUITY
from intphys_track_infer import warp
from intphys_view_capture import manifest, read, save, sha
from intphys_view_infer import alignment, paired_ci, photo_distance, rgb_desc
from intphys_visual_graph import ASSIGNMENTS, OUT, PARTITIONS, best, energy, target_graph

EARLY = tuple(range(8))
LATE = tuple(range(8, SAMPLES))
MODALITIES = ("L8", "RGB", "L32")
ARMS = ("temporal", "static_window", "static_matched", "static_tail", "time_swap", "unregistered")
STAGES = ("initial", "early_only", "late_only", "both")
PATCHES = 24
SIGNS = np.array([[.5 if i in a else -.5 for i in range(4)] for a, _ in PARTITIONS])
GROUPS = np.asarray(ASSIGNMENTS)[:, :2]


def atlas(images, features):
    gray = [[cv2.cvtColor(im, cv2.COLOR_RGB2GRAY) for im in row] for row in images]
    detector = cv2.ORB_create(nfeatures=500, fastThreshold=8)
    options = []
    for images_at_t in zip(*gray, strict=True):
        thumb = [cv2.resize(im, (48, 48), interpolation=cv2.INTER_AREA) for im in images_at_t]
        a = np.asarray([[photo_distance(x, y) for y in thumb] for x in thumb])
        core = int(a.mean(axis=1).argmin())
        keys = [detector.detectAndCompute(x, None) for x in images_at_t]
        geometry = [alignment(images_at_t, keys, core, j)[1] for j in range(4)]
        options.append((images_at_t[core], keys[core], geometry))
    z = {}
    for name, cues in features.items():
        field = []
        for n, (_, _, geometry) in enumerate(options):
            sample = [warp(x, h) for x, h in zip(cues[:, n], geometry, strict=True)]
            values, valid = (np.stack(a) for a in zip(*sample, strict=True))
            if name != "RGB":
                values = normalize(values)
            delta = np.einsum("ki,ipd->pkd", SIGNS.astype(values.dtype), values)
            field.append((delta, valid.all(axis=0)))
        z[name] = tuple(np.stack(a) for a in zip(*field, strict=True))
    return z, [a for a, _, _ in options], [b for _, b, _ in options]


def vectors_power(z):
    return np.mean(z * z, axis=-1)


def contrast_share(evidence):
    summed = evidence.sum(axis=-1)
    total = summed.sum()
    return evidence.sum(axis=0) / total if total > 1e-12 else np.full(3, 1/3)


def choose_regions(power, mask):
    ids = np.flatnonzero(mask)
    assert len(ids) >= PATCHES
    totals = power[ids].sum(axis=-1)
    return ids[np.argsort(totals, kind="stable")[-PATCHES:]]


def motion_power(field, mask, p, q, h):
    # Warp the three contrast fields separately to stay within OpenCV's channel limit.
    projected = np.stack([warp(x, h)[0] for x in field[p].transpose(1, 0, 2)], axis=1)
    v, seen = warp(mask[p, :, None].astype(np.float32), h)
    observed = seen & mask[q] & (v[:, 0] > .99)
    delta = field[q] - projected
    return vectors_power(delta), observed


def estimates(images, features, temporal):
    data, gray, keys = atlas(images, features)
    local = {}
    if temporal:
        # Each ordered comparison spans two sampled frames within the late phase.
        first = np.arange(len(gray) - 2)
        last = first + 2
        broken = np.roll(first, 5)
        pairs = [(p, q) for p, q in zip(first, last, strict=True)]
        pairs += [(p, q) for p, q in zip(broken, last, strict=True)]
        for p, q in pairs:
            local[p, q] = alignment(gray, keys, q, p)[1]
    outputs = {}
    for rep, (field, valid) in data.items():
        static = vectors_power(field)
        score = np.asarray([contrast_share(z[choose_regions(z, v)]) for z, v in zip(static, valid, strict=True)])
        if not temporal:
            outputs[rep] = score.tolist()
            continue
        a = {k: [] for k in ARMS}
        evidence_mass = []
        eye = np.eye(3, dtype=np.float32)
        for p, q, wrong in zip(first, last, broken, strict=True):
            z, v = motion_power(field, valid, p, q, local[p, q])
            if v.sum() < PATCHES:
                z, v = motion_power(field, valid, p, q, eye)
            common = choose_regions(z, v)
            a["temporal"].append(contrast_share(z[common]))
            a["static_matched"].append(contrast_share(static[q, common]))
            a["static_window"].append(score[q])
            a["static_tail"].append(score[max(len(score) - 6, q)])
            evidence_mass.append(float(z[common].sum()))
            for key, u, h in (("unregistered", p, eye), ("time_swap", wrong, local[wrong, q])):
                alt, mask = motion_power(field, valid, u, q, h)
                if mask.sum() < PATCHES:
                    alt, mask = motion_power(field, valid, u, q, eye)
                a[key].append(contrast_share(alt[choose_regions(alt, mask)]))
        outputs[rep] = {arm: np.asarray(w).tolist() for arm, w in a.items()} | {
            "motion_energy": evidence_mass,
            "static_energy": [float(z[choose_regions(z, v)].sum()) for z, v in zip(static, valid, strict=True)],
        }
    return outputs


def resolve(s):
    if s == "solidity":
        capture = SOLIDITY / "capture.json"
        spec = SOLIDITY / "protocol.json"
        a = read(capture)
        assert a["protocol"] == sha(spec)
        names = read(spec)["videos"]
        root, source = SOLIDITY, SOLIDITY / "before-score.json"
        arrays = ("rgb.npy", "L8.npy", "L32.npy")
        hashes = a["artifacts"]
    elif s == "continuity":
        root = CONTINUITY
        capture = root / "capture.json"
        a = read(capture)
        names = [r["name"] for r in a["rows"]]
        arrays = ("pixels.npy", "L8.npy", "L32.npy")
        source = OUT / s / "costs.json"
        hashes = a["artifacts"]
    else:
        root = TRANSFER
        capture = root / "capture.json"
        a = read(capture)
        names = a["names"]
        arrays = ("rgb.npy", "L8.npy", "L32.npy")
        source = OUT / s / "costs.json"
        hashes = a["hashes"]
    assert sha(source) == source.with_suffix(".sha256").read_text().strip()
    assert all(sha(root / x) == hashes[x] for x in arrays)
    return root, source, capture, arrays, names


def measure(s):
    root, source, backing, paths, names = resolve(s)
    idx = {name: i for i, name in enumerate(names)}
    arrays = [np.load(root / f, mmap_mode="r") for f in paths]
    shelf = ROOT / s
    shelf.mkdir(parents=True, exist_ok=True)
    p = shelf / "protocol.json"
    save(p, dict(inputs={str(x): sha(x) for x in (Path(__file__), source, backing)},
        state="All three crossed partitions receive equal contrast capacity. Assumptions are four anonymous "
              "early slots and four anonymous late slots. No same-source bindings passed as input.",
        clocks=[EARLY, LATE], original_frames="5% to 95% of each original video, uniform 24-frame clock.",
        patches=PATCHES, temporal_difference_lag=2,
        time_swap="Cyclically shift earlier frames by 5 positions while keeping the later frames identical.",
        readout="Early average explained contrast. Late average explained temporal contrast. "
                "Even and odd temporal comparisons must select the same partition before updating.",
        arms=ARMS, stages=STAGES))
    rows = read(source)["rows" if s == "solidity" else "cases"]
    cv2.setNumThreads(1)
    started = perf_counter()

    def process(r):
        predictions = {}
        for k, motion, stamps in (("early", False, EARLY), ("late", True, LATE)):
            ids = np.array([idx[n] for n in r[k]])[:, None]
            rgb, l8, l32 = [a[ids, stamps] for a in arrays]
            cues = {"RGB": np.asarray([[rgb_desc(z) for z in x] for x in rgb]),
                    "L8": l8.astype(np.float32), "L32": l32.astype(np.float32)}
            predictions[k] = estimates(rgb, cues, motion)
        return {k: r[k] for k in ("early", "late", "scene")} | {"estimates": predictions}

    with ThreadPoolExecutor(6) as pool:
        output = []
        for i, row in enumerate(pool.map(process, rows), 1):
            output.append(row)
            if i % 20 == 0:
                print(s, i, round(perf_counter() - started, 1), flush=True)
    output_file = shelf / "observations.json"
    save(output_file, dict(rows=output, protocol=sha(p), elapsed=perf_counter() - started))
    output_file.with_suffix(".sha256").write_text(sha(output_file) + "\n")


def agree(scores):
    poses = np.asarray(scores)
    a = best(-poses[::2].mean(axis=0)) > .99
    b = best(-poses[1::2].mean(axis=0)) > .99
    return a & b


def revision(prior, e, l):
    initial = best(prior)
    w = initial > 0
    e = e if e.any() else np.isin(np.arange(3), GROUPS[w, 0])
    l = l if l.any() else np.isin(np.arange(3), GROUPS[w, 1])
    a, b = e[GROUPS[:, 0]], l[GROUPS[:, 1]]
    shift_early = best(np.where(a & np.isin(GROUPS[:, 1], GROUPS[w, 1]), prior, np.inf))
    shift_late = best(np.where(b & np.isin(GROUPS[:, 0], GROUPS[w, 0]), prior, np.inf))
    joint = best(np.where(a & b, prior, np.inf))
    return np.stack([initial, shift_early, shift_late, joint])


def compare(a, b):
    d = a - b
    return paired_ci(d) | {"improved": int((d > 1e-9).sum()), "damaged": int((d < -1e-9).sum())}


def score(s):
    folder = ROOT / s
    f = folder / "observations.json"
    spec = folder / "protocol.json"
    assert sha(f) == f.with_suffix(".sha256").read_text().strip()
    decoded = read(f)
    assert decoded["protocol"] == sha(spec)
    assert all(sha(x) == v for x, v in read(spec)["inputs"].items())
    source = SOLIDITY / "before-score.json" if s == "solidity" else OUT / s / "costs.json"
    background = read(source)["rows" if s == "solidity" else "cases"]
    refs = {r["name"]: r for r in read(manifest())}
    rows = []
    for r, past in zip(decoded["rows"], background, strict=True):
        assert all(r[k] == past[k] for k in ("scene", "early", "late"))
        truth = target_graph(r, refs)
        masks = np.stack([np.arange(len(GROUPS)) == truth, GROUPS[:, 0] == GROUPS[truth, 0],
                          GROUPS[:, 1] == GROUPS[truth, 1],
                          (GROUPS == GROUPS[truth]).all(axis=1)], axis=-1)
        ground = refs[r["early"][0]]
        data = {}
        first = past["source" if s == "solidity" else "matrices"]
        for rep in MODALITIES:
            prior = np.mean([energy(np.asarray(a))["total"] for a in first[rep][:2]], axis=0)
            a = r["estimates"]["early"][rep]
            b = r["estimates"]["late"][rep]
            observed = {}
            for arm in ARMS:
                q = revision(prior, agree(a), agree(b[arm]))
                direct = best(-np.mean(b[arm], axis=0))[GROUPS[truth, 1]]
                late_vote = agree(b[arm])
                observed[arm] = dict(
                    observed=q.dot(masks).tolist(), confirmed_late=float(late_vote[GROUPS[truth, 1]]),
                    confirm_change=bool(late_vote.any()), ungated_late=float(direct),
                )
            data[rep] = observed
        rows.append(dict(scene=r["scene"], condition=ground["condition"], camera=ground["Camera"],
            kind=ground["game_name"], environment=tuple(ground[k] for k in ("game_name", "env", "Difficulty", "Camera")),
            estimates=data))
    save(folder / "scored.json", dict(rows=rows, source=sha(f)))
    result = {}
    for subset in dict.fromkeys(("all", "Fixed", "Moving", *(x["condition"] for x in rows))):
        chosen = [x for x in rows if subset in ("all", x["condition"], x["camera"])]
        models = {}
        for rep in MODALITIES:
            values = {}
            keys = ("graph", "early", "late", "groups")
            t = {arm: np.asarray([x["estimates"][rep][arm]["observed"] for x in chosen]) for arm in ARMS}
            contrasts = {}
            for arm, p in t.items():
                scores = [x["estimates"][rep][arm] for x in chosen]
                values[arm] = {
                    k: {stage: paired_ci(p[:, j, i]) for j, stage in enumerate(STAGES)}
                    for i, k in enumerate(keys)
                }
                values[arm]["ungated_late"] = paired_ci(np.asarray([x["ungated_late"] for x in scores]))
                values[arm]["against_initial"] = {
                    k: compare(p[:, 3, i], p[:, 0, i]) for i, k in enumerate(keys)
                }
                for i, k in enumerate(keys):
                    contrasts[f"temporal_minus_{arm}_{k}"] = t["temporal"][:, 3, i] - p[:, 3, i]
            contrasts["temporal_minus_initial_graph"] = t["temporal"][:, 3, 0] - t["temporal"][:, 0, 0]
            contrasts["temporal_minus_initial_late"] = t["temporal"][:, 3, 2] - t["temporal"][:, 0, 2]
            n, bounds = clustered_differences(np.column_stack(list(contrasts.values())),
                                              [x["environment"] for x in chosen])
            models[rep] = dict(values=values, paired={
                k: paired_ci(d) | {"cluster_ci": b} for (k, d), b in zip(contrasts.items(), bounds, strict=True)
            }, clusters=n)
        result[subset] = dict(scenes=len(chosen), modalities=models)
    save(folder / "evaluation.json", dict(scored=sha(folder / "scored.json"), results=result))
    print(s, {rep: {k: [round(z["value"], 4) for z in v["values"]["temporal"][k].values()]
                    for k in ("graph", "late")} for rep, v in result["all"]["modalities"].items()}, flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("section", choices=("continuity", "transfer", "solidity"))
    p.add_argument("--stage", choices=("measure", "score"), required=True)
    args = p.parse_args()
    (measure if args.stage == "measure" else score)(args.section)
