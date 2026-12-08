"""Bind a visually observed candidate obstacle to a deviation from incoming motion."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np

from intphys_discriminant_audit import clustered_differences
from intphys_discriminant_solidity import TEST as ARCHIVE
from intphys_occlusion_reasoning import normalize
from intphys_temporal_state import EARLY, LATE, ROOT, SIGNS, agree, revision
from intphys_track_infer import warp
from intphys_view_capture import GRID, SIDE, manifest, read, save, sha
from intphys_view_infer import COST, alignment, paired_ci, photo_distance, rgb_desc
from intphys_visual_graph import ASSIGNMENTS, PARTITIONS, best, energy, target_graph

OUT = ROOT / "obstacle-motion"
FEATURES = ("L8", "RGB")
ARMS = ("prior", "physical", "ungated", "wrong_velocity", "motion_only",
        "swapped_obstacle", "static_context", "unmatched_region", "outcome_speed")
DISTANCE = (COST >= 4) & (COST <= 25)
LOW_SIDE = 128


def image_warp(im, homography):
    return cv2.warpPerspective(im, homography, (SIDE, SIDE),
                               flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                               borderMode=cv2.BORDER_REPLICATE)


def register(rgb, latent):
    det = cv2.ORB_create(nfeatures=600, fastThreshold=8)
    images, gray, descriptors, grids, visible = [], [], [], [], []
    for i, x in enumerate(np.moveaxis(rgb, 1, 0)):
        g = [cv2.cvtColor(t, cv2.COLOR_RGB2GRAY) for t in x]
        thumb = [cv2.resize(t, (48, 48), interpolation=cv2.INTER_AREA) for t in g]
        medoid = min(range(4), key=lambda q: np.mean([photo_distance(thumb[q], y) for y in thumb]))
        f = [det.detectAndCompute(y, None) for y in g]
        H = [alignment(g, f, medoid, q)[1] for q in range(4)]
        pictures = [image_warp(y, h) for y, h in zip(x, H, strict=True)]
        patches = [warp(y, h) for y, h in zip(latent[:, i], H, strict=True)]
        images.append(np.stack([cv2.cvtColor(y, cv2.COLOR_RGB2GRAY) for y in pictures]))
        gray.append(g[medoid])
        descriptors.append(f[medoid])
        grids.append({
            "RGB": np.stack([rgb_desc(im) for im in pictures]),
            "L8": normalize(np.stack([z for z, _ in patches])),
        })
        visible.append(np.stack([mask for _, mask in patches]).all(axis=0))
    return np.asarray(images), gray, descriptors, {k: np.stack([s[k] for s in grids]) for k in FEATURES}, np.asarray(visible)


def distance(x, y, family):
    if family == "L8":
        return np.maximum(0., 1. - normalize(x) @ normalize(y).T)
    d = np.mean(x * x, axis=-1)[:, None] + np.mean(y * y, axis=-1)[None, :] - 2 * (x @ y.T) / x.shape[-1]
    return np.maximum(0., d)


def outside_support(a, b, visibility, family):
    # Use neighbors where the two anonymous context copies are visually indistinguishable.
    delta = np.mean((a - b) ** 2, axis=-1)
    good = np.flatnonzero(visibility)
    common = visibility & (delta <= np.quantile(delta[good], .65))
    valid = DISTANCE & common[None, :]
    targets = good[np.argsort(delta[good], kind="stable")[-16:]]
    use = targets[valid[targets].sum(axis=-1) >= 3]
    if len(use) == 0 or delta[use].max() < 1e-7:
        return 0., 0., 0.
    back = (a + b) * .5
    w = np.sqrt(delta[use])
    left, right = [np.partition(np.where(valid[use], distance(x[use], back, family), 10.), 2, axis=-1)[:, :3].mean(axis=-1)
                   for x in (a, b)]
    foreground = np.average((left - right) / (left + right + 1e-6), weights=w)
    chroma = np.average(np.std(a[use], axis=-1) - np.std(b[use], axis=-1), weights=w)
    return float(foreground), float(w.mean()), float(chroma)


def occupied(field, valid, modality):
    context = []
    for a, b in PARTITIONS:
        scores = np.stack([outside_support(z[list(a)].mean(0), z[list(b)].mean(0), mask, modality)
                           for z, mask in zip(field, valid, strict=True)])
        contrast = scores[:, 1]
        usable = contrast >= max(float(np.max(contrast)) * .35, 1e-6)
        votes = scores[usable, 0]
        q = contrast[usable]
        if len(q):
            choice = float(np.average(votes, weights=q))
            style = float(np.average(scores[usable, 2], weights=q))
            confidence = float(np.mean(np.sign(votes) == np.sign(choice)))
        else:
            choice = style = confidence = 0.
        context.append(dict(value=choice, style=style,
                            confidence=confidence, frames=int(usable.sum()), scores=scores.tolist()))
    return context


def down(x):
    return cv2.resize(x, (LOW_SIDE, LOW_SIDE), interpolation=cv2.INTER_AREA)


def pooled(a):
    cells = np.asarray(a).reshape(GRID, LOW_SIDE // GRID, GRID, LOW_SIDE // GRID)
    return cells.mean(axis=(1, 3)).ravel()


def local_flow(images, gray, keys, edge):
    # Time-local registration preserves geometry without accumulating a global camera transform.
    detector = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    g = [edge, *gray]
    det = cv2.ORB_create(nfeatures=600, fastThreshold=8)
    k = [det.detectAndCompute(edge, None), *keys]
    previous = np.concatenate([np.broadcast_to(edge, (1, 4, SIDE, SIDE)), images[:-1]])
    a, b, texture = [], [], []
    for t, current in enumerate(images[:-1]):
        before = alignment(g, k, t + 1, t)[1]
        after = alignment(g, k, t + 1, t + 2)[1]
        row = {"incoming": [], "acceleration": [], "wrong_velocity": [], "future_speed": [], "photometric": []}
        for i, now in enumerate(current):
            frame = down(now)
            pre = down(image_warp(previous[t, i], before))
            future = down(image_warp(images[t + 1, i], after))
            backward = detector.calc(frame, pre, None)
            forward = detector.calc(frame, future, None)
            residual = np.max(np.stack([np.abs(pre.astype(float) - frame),
                                         np.abs(future.astype(float) - frame)]), axis=0) / 255
            confidence = np.clip(5 * residual, .05, 1.)
            for name, vector in (
                ("incoming", backward), ("acceleration", forward + backward),
                ("wrong_velocity", forward - backward), ("future_speed", forward),
            ):
                row[name].append(pooled(np.linalg.norm(vector, axis=-1) * confidence))
            row["photometric"].append(pooled(residual))
        a.append(np.stack(row["incoming"]))
        b.append({name: np.stack(row[name]) for name in ("acceleration", "wrong_velocity", "future_speed")})
        texture.append(np.stack(row["photometric"]))
    return np.stack(a), {k: np.stack([v[k] for v in b]) for k in b[0]}, np.stack(texture)


def outcomes(field, incoming, motion, photo, visible):
    contrast = np.einsum("ki,tipd->tkpd", SIGNS.astype(np.float32), field)
    effect = np.mean(contrast ** 2, axis=-1)
    overall_incoming = np.median(incoming, axis=1)
    splits = []
    rng = np.random.default_rng(8321)
    for partition, (l, r) in enumerate(PARTITIONS):
        evidence = []
        for t in range(len(incoming)):
            # Use support for a common incoming motion and a different outcome at the same site.
            # Take the larger adjacent-frame difference to retain objects that have just moved.
            patch_effect = np.maximum(effect[t, partition], effect[t + 1, partition])
            frac = patch_effect / (np.sum(np.maximum(effect[t], effect[t + 1]), axis=0) + 1e-8)
            amount = np.sqrt(patch_effect) * np.sqrt(np.maximum(.02, overall_incoming[t])) * frac
            valid = visible[t] & visible[t + 1]
            ids = np.flatnonzero(valid)
            if len(ids) < 16:
                continue
            selected = ids[np.argsort(amount[ids], kind="stable")[-16:]]
            matched = amount[selected]
            if matched.sum() < 1e-6:
                continue
            random = rng.choice(ids, 16, replace=False)
            values = {}
            for key, q in motion.items():
                f = q[t]
                L = f[list(l)].mean(axis=0)
                R = f[list(r)].mean(axis=0)
                d = (L - R) / (L + R + .15)
                values[key] = float(np.average(d[selected], weights=matched))
                if key == "acceleration":
                    values["unmatched_region"] = float(d[random].mean())
            # Keep the same late-frame selection for the pixel-change-only control.
            x = photo[t]
            u, v = x[list(l)].mean(axis=0), x[list(r)].mean(axis=0)
            values["photometric"] = float(np.average((u - v)[selected] / (u + v + 1e-4)[selected], weights=matched))
            values["time"] = t
            values["strength"] = float(matched.mean())
            values["incoming"] = float(np.average(overall_incoming[t, selected], weights=matched))
            evidence.append(values)
        strength = np.asarray([x["strength"] for x in evidence])
        keys = ("acceleration", "wrong_velocity", "unmatched_region", "future_speed", "photometric")
        measures = {}
        for key in keys:
            # Independently aggregate ordered even/odd motion witnesses, weighted by visual support size.
            if not evidence:
                measures[key] = [0., 0.]
                continue
            kept = strength >= .30 * strength.max()
            for parity in (0, 1):
                good = np.asarray([x["time"] % 2 == parity for x in evidence]) & kept
                values = np.asarray([x[key] for x in evidence])
                value = float(np.average(values[good], weights=strength[good])) if good.any() else 0.
                measures.setdefault(key, []).append(value)
        splits.append(dict(motion=measures, observations=evidence))
    return splits


def inspect(early_rgb, late_rgb, early_latent, late_latent):
    image, _, _, x, valid_e = register(early_rgb, early_latent)
    late, gray, keys, y, valid_l = register(late_rgb, late_latent)
    before = np.median(image[-1], axis=0).astype(np.uint8)
    incoming, motion, photo = local_flow(late, gray, keys, before)
    return {k: dict(early=occupied(x[k], valid_e, k), late=outcomes(y[k], incoming, motion, photo, valid_l))
            for k in FEATURES}


def capture():
    OUT.mkdir(exist_ok=True)
    a = ARCHIVE / "capture.json"
    protocol = ARCHIVE / "protocol.json"
    source = ARCHIVE / "before-score.json"
    supporting = ROOT / "solidity" / "observations.json"
    m = read(a)
    assert m["protocol"] == sha(protocol)
    assert all(sha(ARCHIVE / k) == h for k, h in m["artifacts"].items())
    for f in (source, supporting):
        assert sha(f) == f.with_suffix(".sha256").read_text().strip()
    spec = OUT / "protocol.json"
    save(spec, dict(sources={str(f): sha(f) for f in (Path(__file__), a, protocol, source, supporting)},
        hypothesis="The context that adds a foreground obstruction generates the outcome with greater "
                   "departure from common incoming local image velocity.",
        domains="All 73 Solidity scenes, 24 uniform original frame positions. Eight inspected examples audited separately.",
        comparison="Fit an image-plane constant-velocity counterfactual to anonymous late trajectories. "
                   "Use direction and appearance residuals before selecting a candidate and keep readout geometry fixed.",
        measures=ARMS, grouping="Previous group hypotheses from sealed temporal-state observations. "
                                "No early-to-late source identities supplied to the solver."))
    rgb = np.load(ARCHIVE / "rgb.npy", mmap_mode="r")
    feat = np.load(ARCHIVE / "L8.npy", mmap_mode="r")
    ix = {name: i for i, name in enumerate(read(protocol)["videos"])}
    data = read(source)["rows"]
    cv2.setNumThreads(1)
    t = perf_counter()

    def row(case):
        e, l = (np.asarray([ix[n] for n in case[key]])[:, None] for key in ("early", "late"))
        res = inspect(rgb[e, EARLY], rgb[l, LATE], feat[e, EARLY].astype(np.float32), feat[l, LATE].astype(np.float32))
        return {k: case[k] for k in ("scene", "early", "late")} | {"evidence": res}

    with ThreadPoolExecutor(6) as pool:
        rows = []
        for i, r in enumerate(pool.map(row, data), 1):
            rows.append(r)
            if i % 10 == 0:
                print(i, round(perf_counter() - t, 1), flush=True)
    p = OUT / "hypotheses.json"
    save(p, dict(rows=rows, protocol=sha(spec), seconds=perf_counter() - t))
    p.with_suffix(".sha256").write_text(sha(p) + "\n")


def choose_signal(e, l, arm):
    middle = {
        "physical": "acceleration", "ungated": "acceleration",
        "wrong_velocity": "wrong_velocity", "motion_only": "photometric",
        "swapped_obstacle": "acceleration", "static_context": "acceleration",
        "unmatched_region": "unmatched_region", "outcome_speed": "future_speed",
    }[arm]
    candidate = e["style"] if arm == "static_context" else e["value"]
    if arm == "swapped_obstacle":
        candidate = -candidate
    a, b = l["motion"][middle]
    stable = min(abs(a), abs(b)) > .01 and a * b > 0
    context = abs(candidate) > .03 and e["confidence"] >= .66 and e["frames"] >= 2
    if arm != "ungated" and (not stable or not context):
        return 0.
    return float(candidate * (a + b) * .5)


def select(base, record, mode):
    assert np.isclose(base.sum(), 1.)
    if mode == "prior":
        return base
    selected = np.zeros(18)
    tested = np.flatnonzero(base.reshape(9, 2).sum(axis=1))
    for k in tested:
        p, q = divmod(k, 3)
        margin = choose_signal(record["early"][p], record["late"][q], mode)
        if abs(margin) < 1e-9:
            selected[k*2:k*2+2] = base[k*2:k*2+2]
        else:
            selected[k*2 + int(margin < 0)] = base[k*2:k*2+2].sum()
    return selected


def score():
    p = OUT / "hypotheses.json"
    tape = read(p)
    assert sha(p) == p.with_suffix(".sha256").read_text().strip()
    spec = OUT / "protocol.json"
    assert sha(spec) == tape["protocol"]
    assert all(sha(k) == v for k, v in read(spec)["sources"].items())
    src = read(ARCHIVE / "before-score.json")["rows"]
    prior = read(ROOT / "solidity" / "observations.json")["rows"]
    refs = {r["name"]: r for r in read(manifest())}
    rows = []
    for r, s, t in zip(tape["rows"], src, prior, strict=True):
        assert all(r[k] == s[k] == t[k] for k in ("scene", "early", "late"))
        answer = target_graph(r, refs)
        e, l, sign = ASSIGNMENTS[answer]
        center = np.arange(18) // 2 == (answer // 2)
        look = refs[r["early"][0]]
        modal = {}
        for k in FEATURES:
            f = t["estimates"]
            stages = s["source"][k]
            base = np.mean([energy(np.asarray(a))["total"] for a in stages[:2]], axis=0)
            stage = revision(base, agree(f["early"][k]), agree(f["late"][k]["temporal"]))[-1]
            r0 = r["evidence"][k]
            x = {}
            for arm in ARMS:
                # The existing graph probability vector carries the two selected group hypotheses.
                decided = select(stage, r0, arm)
                correct_pair = select(best(np.where(center, base, np.inf)), r0, arm)
                # Test exactly the physical readout independently of the fallback and sign of the prior.
                margin = choose_signal(r0["early"][e], r0["late"][l], arm) if arm != "prior" else 0.
                x[arm] = dict(assign=float(decided[answer]), given_groups=float(correct_pair[answer]),
                              judged=bool(abs(margin) > 1e-9), predicted_sign=int(margin < 0),
                              direct=float((margin > 0) == (sign == 0)) if abs(margin) > 1e-9 else .5)
            modal[k] = x
        rows.append(dict(scene=r["scene"], camera=look["Camera"], kind=look["game_name"],
            environment=tuple(look[k] for k in ("game_name", "env", "Difficulty", "Camera")), modalities=modal))
    save(OUT / "scored.json", dict(input=sha(p), rows=rows))
    summary = {}
    for name, q in (
        ("all", rows), ("not_inspected", [r for r in rows if int(r["scene"]) >= 8]),
        ("fixed", [r for r in rows if r["camera"] == "Fixed"]), ("moving", [r for r in rows if r["camera"] == "Moving"]),
    ):
        stats = {}
        for k in FEATURES:
            z = [r["modalities"][k] for r in q]
            means = {}
            acc = {}
            for arm in ARMS:
                decided = [r[arm] for r in z]
                t = np.asarray([[j["assign"], j["given_groups"], j["direct"]] for j in decided])
                acc[arm] = t
                means[arm] = {m: paired_ci(a) for m, a in zip(("full_graph", "oracle_groups", "direct"), t.T)}
                judged = np.asarray([x["judged"] for x in decided])
                means[arm]["covered"] = int(judged.sum())
                means[arm]["covered_accuracy"] = float(t[judged, 2].mean()) if judged.any() else None
            comps = {
                f"physical_minus_{a}_{j}": acc["physical"][:, i] - acc[a][:, i]
                for a in ARMS if a != "physical"
                for i, j in enumerate(("full_graph", "oracle_groups", "direct"))
            }
            n, intervals = clustered_differences(np.column_stack(list(comps.values())), [r["environment"] for r in q])
            stats[k] = dict(means=means, clusters=n, comparisons={
                key: paired_ci(x) | {"cluster_ci": ci}
                for (key, x), ci in zip(comps.items(), intervals, strict=True)
            })
        summary[name] = dict(scenes=len(q), features=stats)
    save(OUT / "evaluation.json", dict(predictions=sha(OUT / "scored.json"), summary=summary))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("capture", "score"))
    (capture if p.parse_args().stage == "capture" else score)()
