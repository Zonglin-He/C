"""Build a transfer graph from visual motion, and update one edge from a new scene."""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from scipy.special import expit

from composed_collision import decode_latent, interval, marker, unit, uncertainty, velocity
from route_induction_data import EARLY, HORIZON, LATE, MID, N_CAL, OUT, PAIRS, PARENT, RADII, SCALE, digest, read, save

PRE = EARLY.reshape(4, 2).mean(1)
POST = LATE.reshape(4, 2).mean(1)
WITNESS = MID.reshape(4, 2).mean(1)
ACTIVE = .21
METHODS = ("observed_graph", "query_prior", "always_link", "always_bypass", "wrong_link",
           "wrong_terminal", "witness_revision", "wrong_witness", "prefix_only_revision")


def rgb_tracks(clips):
    import cv2

    pos = np.full((*clips.shape[:3], 3, 2), np.nan, dtype=float)
    occluded = 0
    used_prefix = 0
    min_area = .65 * np.pi * np.square(RADII * SCALE)
    ticks = np.arange(clips.shape[2], dtype=float)
    for i, row in enumerate(clips):
        for k, clip in enumerate(row):
            for t, image in enumerate(clip):
                h, s, v = cv2.split(cv2.cvtColor(image, cv2.COLOR_RGB2HSV))
                for j, hue in enumerate((3, 87, 31)):
                    delta = abs(h.astype(np.int16) - hue)
                    mask = (np.minimum(delta, 180 - delta) < 11) & (s > 110) & (v > 128)
                    mom = cv2.moments(mask.astype(np.uint8), True)
                    if mom["m00"] >= min_area[j]:
                        pos[i, k, t, j] = (mom["m10"]/mom["m00"], mom["m01"]/mom["m00"])
            for j, track in enumerate(pos[i, k].transpose(1, 0, 2)):
                valid = np.isfinite(track[:,0])
                if valid.all():
                    continue
                design = np.stack([ticks, np.ones_like(ticks)], axis=1)
                if valid.sum() >= 2:
                    trend = np.linalg.lstsq(design[valid], track[valid], rcond=None)[0]
                    track[~valid] = design[~valid] @ trend
                else:
                    if k in (9, 10) or k % 3 == 0 and k < 9:
                        raise ValueError(("occluded disk in an exposure before the interaction", i, k, j))
                    source_index = (k // 3) * 3 if k < 9 else 10
                    prior = pos[i, source_index, :, j]
                    assert np.isfinite(prior).all()
                    trend = np.linalg.lstsq(design, prior, rcond=None)[0]
                    delta = (LATE[0] if k < 9 else MID[0]) / (EARLY[1] - EARLY[0])
                    continuation = (ticks + delta)[:, None] * trend[0] + trend[1]
                    if valid.any():
                        continuation += (track[valid] - continuation[valid]).mean(0)
                    track[~valid] = continuation[~valid]
                    used_prefix += 1
                occluded += int((~valid).sum())
    audit = dict(imputed_centers=occluded, used_visible_prefix=used_prefix, total_centers=int(np.prod(pos.shape[:4])))
    return pos.reshape(*pos.shape[:2], 4, 2, 3, 2).mean(3), audit


def transfer(before, after, after_clock):
    """Find the moving object and its nearest plausible contact opportunity."""
    centers = before.mean(0)
    rate = velocity(before.reshape(len(PRE), -1), PRE).reshape(3, 2)
    a = np.linalg.norm(rate, axis=-1).argmax().item()
    direction = unit(rate[a])
    offset = centers - centers[a]
    along = offset @ direction
    transverse = np.linalg.norm(offset - along[:, None] * direction, axis=1)
    score = np.maximum(along, 0.) + 3. * transverse + 80. * (along < 5)
    score[a] = np.inf
    b = score.argmin().item()
    axis = unit(offset[b])
    x = centers @ axis
    v = float(np.clip(rate[a] @ axis, .24, .80))
    radius = SCALE * (RADII[a] + RADII[b])
    gap = max(0., x[b] - x[a] - radius)
    expected = max(8., v * (after_clock.mean() - PRE.mean()) - gap)
    post = after.mean(0) @ axis
    response = float(np.clip((post[b] - x[b]) / expected, .0, 1.35))
    driver = float(np.clip((post[a] - x[b] + radius) / expected, -.70, 1.2))
    # Subthreshold receiver motion defines an absent edge, not a weak collision.
    return (a, b), (response, driver), float(score[b])


def graph(evidence):
    best = {}
    for pair, params, score in evidence:
        if pair not in best or score < best[pair][1]:
            best[pair] = (params, score)
    return {edge: values[0] for edge, values in best.items()}


def select(evidence, banks, route, mass):
    # Evaluation chooses one real clip for each of the three anonymous demonstrations.
    indices = [route if bank == "link" else mass for bank in banks]
    return [(*pair[i], quality[i]) for (*pair, quality), i in zip(evidence, indices, strict=True)]


def visible_edges(pos):
    pairs = []
    for s in (0, 3, 6):
        a, gain_a, quality_a = transfer(pos[s], pos[s+1], POST)
        b, gain_b, quality_b = transfer(pos[s], pos[s+2], POST)
        # Prefix is identical for a pair, so the identified roles should agree.
        assert a == b
        pairs.append(((a, gain_a), (b, gain_b), (quality_a, quality_b)))
    return pairs


def state(front, goal):
    center = front.mean(0)
    v = velocity(front.reshape(len(PRE), -1), PRE).reshape(3, 2)
    driver = int(np.linalg.norm(v, axis=1).argmax())
    _, _, axes = np.linalg.svd(center-center.mean(0), full_matrices=False)
    axis = axes[0]
    if v[driver] @ axis < 0:
        axis = -axis
    position = front[-1] @ axis
    speed = np.zeros(3)
    speed[driver] = np.clip(v[driver] @ axis, .24, .80)
    target = np.linalg.norm(front[-1]-goal, axis=1).argmin()
    return position, speed, float(goal @ axis), target


def rollout(initial, edges):
    """Simulate earliest relative contact from the induced directed interaction graph."""
    origin, rate, goal, target = initial
    x, v = origin.copy(), rate.copy()
    remaining = HORIZON - PRE[-1]
    used = set()
    events = []
    while remaining > 0:
        t, a, b = remaining, None, None
        for (p, q), (transfer_gain, _) in edges.items():
            if (p, q) in used or transfer_gain <= ACTIVE or v[p]-v[q] <= 1e-6 or x[p] >= x[q]:
                continue
            gap = x[q]-x[p] - SCALE*(RADII[p]+RADII[q])
            when = max(0., gap) / (v[p]-v[q])
            if when < t:
                t, a, b = when, p, q
        x += t * v
        remaining -= t
        if a is None:
            break
        response, follow = edges[(a, b)]
        speed = v[a]-v[b]
        v[a] += (follow-1.) * speed
        v[b] += response * speed
        used.add((a, b))
        events.append((a, b))
    terminal = next((a for a,b in events if b == target), -1)
    return float(x[target]-goal), terminal, events


def estimate(pos, goal, banks):
    branches = visible_edges(pos)
    prefix = pos[10]
    witnesses = [transfer(prefix, pos[i], WITNESS)[:2] for i in (11, 12)]
    unchanged = transfer(prefix, prefix, WITNESS)[:2]
    return branches, state(pos[9], goal), witnesses, unchanged, banks


def branches_out(measurements, prior):
    branches, initial, witness, prefix_only, banks = measurements
    fallback = dict(prior)
    bypass = {k: v for k, v in prior.items() if k != (0, 1)}
    res = {k: [] for k in METHODS}
    for route, q in enumerate(witness):
        for terminal in range(2):
            correct = graph(select(branches, banks, route, terminal))
            incorrect = graph(select(branches, banks, 1-route, terminal))
            fixed = incorrect | {q[0]: q[1]}
            q_wrong = witness[1-route]
            control = incorrect | {q_wrong[0]: q_wrong[1]}
            conditions = (
                (correct,), (fallback, bypass), (fallback,), (bypass,), (incorrect,),
                (graph(select(branches, banks, route, 1-terminal)),), (fixed,), (control,),
                (incorrect | {prefix_only[0]: prefix_only[1]},),
            )
            for name, graphlist in zip(METHODS, conditions, strict=True):
                res[name].append([rollout(initial, g) for g in graphlist])
    return res


def prior_from(measurements):
    vis = {edge: [] for edge in PAIRS}
    for branches, _, _, _, banks in measurements:
        for route in (0, 1):
            for mass in (0,1):
                for edge, val in graph(select(branches, banks, route, mass)).items():
                    if edge in vis and val[0] > ACTIVE:
                        vis[edge].append(val)
    assert all(vis.values())
    return {k: tuple(np.median(v, axis=0)) for k, v in vis.items()}


def forecast():
    protocol = read("protocol.json")
    amendment = read("inference-amendment.json")
    assert amendment["protocol"] == digest(OUT/"protocol.json")
    assert amendment["inference"] == digest(Path(__file__))
    assert digest(OUT/"pre-occlusion-inference.py") == protocol["parents"]["route_induction.py"]
    assert all(digest(Path(p)) == h for p, h in protocol["parents"].items() if p != "route_induction.py")
    manifest = read("manifest.json")
    video, token, calib = [OUT / k for k in ("visual.npy", "l28.npy", "calibration.npy")]
    assert digest(video) == manifest["videos"] == read("capture.json")["video"]
    assert digest(token) == read("capture.json")["embeddings"]
    assert digest(calib) == manifest["calibration"]
    v, z, e = [np.load(p, mmap_mode="r", allow_pickle=False) for p in (video, token, calib)]
    goals = np.stack([marker(x[9, 0]) for x in v])
    with np.load(PARENT / "readout-heads.npz", allow_pickle=False) as a:
        head = {j: tuple(a[str(j)+s] for s in ("_w", "_mean", "_bias")) for j in range(3)}
    latent = decode_latent(z, head).reshape(*v.shape[:2], 4, 3, 2)
    true = e.reshape(*e.shape[:2], 4, 2, 3, 2).mean(3)
    banks = [x["observation_bank"] for x in manifest["rows"]]
    exact = [estimate(a, g, b) for a,g,b in zip(true, goals[:N_CAL], banks[:N_CAL], strict=True)]
    exact_prior = prior_from(exact)
    reference = np.array([[w[0][0] for w in branches_out(u, exact_prior)["observed_graph"]] for u in exact])
    result = {p["seed"]: dict(p) for p in manifest["rows"][N_CAL:]}
    metadata = {}
    rgb, partial = rgb_tracks(v)
    for name, pos in (("latent", latent), ("rgb", rgb)):
        data = [estimate(a,g,b) for a,g,b in zip(pos, goals, banks, strict=True)]
        prior = prior_from(data[:N_CAL])
        comparisons = [branches_out(x, prior) for x in data]
        margins = np.stack([[x[0][0] for x in row["observed_graph"]] for row in comparisons[:N_CAL]])
        scale = uncertainty(margins-reference)
        metadata[name] = dict(scale=scale, prior=[[k,v] for k,v in prior.items()])
        for seed, row, info in zip(result, comparisons[N_CAL:], data[N_CAL:], strict=True):
            stats = result[seed][name] = {}
            for method, values in row.items():
                stats[method] = dict(
                    score=[float(np.mean([expit(x[0]/scale) for x in world])) for world in values],
                    margin=[float(np.mean([x[0] for x in world])) for world in values],
                    carrier=[world[0][1] for world in values],
                    traversed=[world[0][2] for world in values])
            stats["evidence"] = info[0]
            stats["witness"] = info[2]
        print(name, scale, prior, flush=True)
    out = OUT / "predictions.json"
    save(out.name, dict(calibration=metadata, rows=list(result.values()), protocol=digest(OUT/"protocol.json"),
                        amendment=digest(OUT/"inference-amendment.json"),
                        partial_rgb_tracks=partial))
    (OUT/"before-score.sha256").write_text(digest(out)+"\n")
    print("Sealed", len(result), "independent scenes", flush=True)


def score_group(rows, y):
    target = np.array([[w["reach"] for w in r["worlds"]] for r in y])
    carriers = np.array([[w["carrier"] for w in r["worlds"]] for r in y])
    clearance = np.array([[w["clearance"] for w in r["worlds"]] for r in y])
    observed_contact = np.array([[int(x) for x in r["route_order"]] for r in y])
    label_flip = int((target[:,0:2] != target[:,2:4]).sum())
    out = dict(n=len(rows), route_label_flip_pairs=label_flip, positive=int(target.sum()), metrics={})
    for side in ("latent", "rgb"):
        fits = {k:np.array([r[side][k]["score"] for r in rows]) for k in METHODS}
        losses = {k: np.square(v-target).mean(1) for k,v in fits.items()}
        m = {}
        for k,v in fits.items():
            m[k] = dict(brier=interval(losses[k]), decision=interval(((v>=.5)==target).mean(1)),
                        clearance_mae=interval(np.abs(np.array([r[side][k]["margin"] for r in rows])-clearance).mean(1)))
            if k != "query_prior":
                m[k]["route_accuracy"] = interval((np.array([r[side][k]["carrier"] for r in rows])==carriers).mean(1))
        comparisons = [("observed_graph", k) for k in ("query_prior", "always_link", "always_bypass", "wrong_link", "wrong_terminal")]
        comparisons += [("witness_revision", k) for k in ("wrong_link", "wrong_witness", "prefix_only_revision", "observed_graph")]
        edges = np.array([
            [any(tuple(p)==(0,1) and v[0]>ACTIVE
                 for p,v,_ in select(r[side]["evidence"], r["observation_bank"], route, 0))
             for route in (0,1)]
            for r in rows])
        witness_edges = np.array([[tuple(p)==(0,1) and v[0]>ACTIVE for p,v in r[side]["witness"]] for r in rows])
        out["metrics"][side] = dict(methods=m, contrasts={f"{a}-{b}":interval(losses[a]-losses[b]) for a,b in comparisons},
                                   interaction_identification=interval((edges==observed_contact).mean(1)),
                                   witness_identification=interval((witness_edges==observed_contact).mean(1)))
        print(side, len(rows), {k: round(v["brier"]["mean"],5) for k,v in m.items()},flush=True)
    return out


def score():
    f=OUT/"predictions.json"
    sealed=digest(f)
    assert sealed==(OUT/"before-score.sha256").read_text().strip()
    p=read(f.name)
    y=read("outcomes.json")
    assert p["protocol"]==y["protocol"]==digest(OUT/"protocol.json")
    assert p["amendment"]==digest(OUT/"inference-amendment.json")
    pairs=list(zip(p["rows"],y["rows"][N_CAL:],strict=True))
    assert all(a["seed"]==b["seed"] for a,b in pairs)
    groups={}
    for sample in ("all","normal","shift"):
        rr,yy=zip(*[(a,b) for a,b in pairs if sample=="all" or a["cohort"]==sample])
        groups[sample]=score_group(rr,yy)
    save("evaluation.json",dict(groups=groups, prediction_sha256=sealed, labels_sha256=digest(OUT/"outcomes.json")))


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    stages = {f.__name__: f for f in (forecast, score)}
    p.add_argument("stage", choices=stages)
    stages[p.parse_args().stage]()
