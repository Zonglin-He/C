"""Test the locked obstacle readout across categories and at identical decision coverage."""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from time import perf_counter

import cv2
import numpy as np

from intphys_discriminant_audit import clustered_differences
import intphys_obstacle_motion as obstacle
from intphys_temporal_state import EARLY, LATE, ROOT, agree, resolve, revision
from intphys_view_capture import manifest, read, save, sha
from intphys_view_infer import paired_ci
from intphys_visual_graph import best, energy, target_graph

OUT = obstacle.OUT
SETS = ("continuity", "transfer", "solidity")
MATCHED = {
    "fixed_coverage_wrong_velocity": "wrong_velocity",
    "fixed_coverage_pixel_change": "photometric",
    "fixed_coverage_random_patch": "unmatched_region",
    "fixed_coverage_speed": "future_speed",
}
ARMS = (*obstacle.ARMS, *MATCHED)


def make_evidence(task):
    root, source, capture, arrays, names = resolve(task)
    target = OUT / task
    target.mkdir(exist_ok=True)
    p = target / "protocol.json"
    save(p, dict(inputs={str(f): sha(f) for f in (Path(__file__), Path(obstacle.__file__), source, capture)},
        objective="Negative transfer check. Use identical object, image-motion and grouping parameters across categories.",
        clocks=[EARLY, LATE], features=obstacle.FEATURES, measurements=ARMS))
    ids = {name: i for i, name in enumerate(names)}
    rgb, trans = [np.load(root / f, mmap_mode="r") for f in arrays[:2]]
    cv2.setNumThreads(1)
    start = perf_counter()

    def compute(row):
        i, j = (np.asarray([ids[n] for n in row[key]])[:, None] for key in ("early", "late"))
        regs = obstacle.inspect(rgb[i, EARLY], rgb[j, LATE],
                                trans[i, EARLY].astype(np.float32), trans[j, LATE].astype(np.float32))
        return {k: row[k] for k in ("scene", "early", "late")} | {"evidence": regs}

    rows = []
    with ThreadPoolExecutor(6) as pool:
        catalog = read(source)["cases"]
        for i, row in enumerate(pool.map(compute, catalog), 1):
            rows.append(row)
            if i % 30 == 0:
                print(task, "perception", i, round(perf_counter() - start, 1), flush=True)
    f = target / "hypotheses.json"
    save(f, dict(rows=rows, protocol=sha(p), seconds=perf_counter() - start))
    f.with_suffix(".sha256").write_text(sha(f) + "\n")


def selection(base, record, arm):
    if arm not in MATCHED:
        return obstacle.select(base, record, arm)
    out = np.zeros_like(base)
    for k in np.flatnonzero(base.reshape(9, 2).sum(axis=1)):
        p, q = divmod(int(k), 3)
        early, late = record["early"][p], record["late"][q]
        gate = obstacle.choose_signal(early, late, "physical")
        signal = early["value"] * np.mean(late["motion"][MATCHED[arm]]) if abs(gate) > 1e-9 else 0.
        i = k * 2
        if abs(signal) < 1e-9:
            out[i:i + 2] = base[i:i + 2]
        else:
            out[i + int(signal < 0)] = base[i:i + 2].sum()
    return out


def score(task):
    directory = OUT if task == "solidity" else OUT / task
    p = directory / "hypotheses.json"
    proto = directory / "protocol.json"
    tape = read(p)
    assert tape["protocol"] == sha(proto)
    assert sha(p) == p.with_suffix(".sha256").read_text().strip()
    spec = read(proto)
    assert all(sha(f) == h for f, h in spec["sources" if task == "solidity" else "inputs"].items())
    _, source, _, _, _ = resolve(task)
    key, mats = ("rows", "source") if task == "solidity" else ("cases", "matrices")
    temporal = ROOT / task / "observations.json"
    assert sha(temporal) == temporal.with_suffix(".sha256").read_text().strip()
    raw = read(temporal)["rows"]
    initial = read(source)[key]
    annotations = {r["name"]: r for r in read(manifest())}
    result = []
    for a, b, c in zip(tape["rows"], initial, raw, strict=True):
        assert all(a[k] == b[k] == c[k] for k in ("scene", "early", "late"))
        t = target_graph(a, annotations)
        ok = np.arange(18) // 2 == t // 2
        group = {}
        for k in obstacle.FEATURES:
            v = c["estimates"]
            prior = np.mean([energy(np.asarray(r))["total"] for r in b[mats][k][:2]], axis=0)
            base = revision(prior, agree(v["early"][k]), agree(v["late"][k]["temporal"]))[-1]
            oracle = best(np.where(ok, prior, np.inf))
            data = a["evidence"][k]
            group[k] = {name: [float(selection(q, data, name)[t]) for q in (base, oracle)] for name in ARMS}
        info = annotations[a["early"][0]]
        result.append(dict(scene=a["scene"], camera=info["Camera"], condition=info["condition"],
                           environment=[info[k] for k in ("game_name", "env", "Difficulty", "Camera")],
                           selection=group))
    spool = directory / "matched-rows.json"
    save(spool, dict(evidence=sha(p), rows=result))
    scenarios = dict(all=result)
    if task == "solidity":
        scenarios["not_inspected"] = [r for r in result if int(r["scene"]) >= 8]
    for category in dict.fromkeys(x["condition"] for x in result):
        scenarios[category] = [r for r in result if r["condition"] == category]
    statistics = {}
    for category, rows in scenarios.items():
        tables = {}
        for rep in obstacle.FEATURES:
            A = {arm: np.asarray([r["selection"][rep][arm] for r in rows]) for arm in ARMS}
            rates = {k: [paired_ci(d) for d in v.T] for k, v in A.items()}
            paired = {}
            for anchor in ("prior", "physical"):
                diffs = {f"{name}_minus_{anchor}": (a - A[anchor])
                         for name, a in A.items() if name != anchor}
                means = np.concatenate(list(diffs.values()), axis=1)
                n, conf = clustered_differences(means, [tuple(r["environment"]) for r in rows])
                intervals = np.asarray(conf).reshape(-1, 2, 2)
                paired.update({key: [paired_ci(d) | {
                    "cluster_ci": band.tolist(),
                    "improved": int((d > 0).sum()), "damaged": int((d < 0).sum()),
                } for d, band in zip(a.T, bounds, strict=True)]
                    for (key, a), bounds in zip(diffs.items(), intervals, strict=True)})
            tables[rep] = dict(accuracy=rates, contrasts=paired, clusters=n)
        statistics[category] = dict(n=len(rows), tables=tables)
    save(directory / "matched-evaluation.json", dict(axes=["full_graph", "given_true_groups"],
         scored=sha(spool), summaries=statistics))
    print(task, {rep: {arm: [round(j["value"] * 100, 2) for j in stats["accuracy"][arm]]
                       for arm in ("prior", "physical", *MATCHED)}
                 for rep, stats in statistics["all"]["tables"].items()}, flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("task", choices=SETS)
    p.add_argument("--stage", required=True, choices=("measure", "score"))
    a = p.parse_args()
    (make_evidence if a.stage == "measure" else score)(a.task)
