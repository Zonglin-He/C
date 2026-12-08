"""Build visual associations from eight independently ordered video observations."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

import cv2
import numpy as np

from intphys_graph_revision import estimate
from intphys_relation_witness import FORE, LATE
from intphys_track_capture import SAMPLES, roster
from intphys_track_query import encode_observations, observations
from intphys_visual_graph import ASSIGNMENTS, PARTITIONS, OUT, compute_case, infer
from intphys_view_capture import ASSETS, IntPhysHuge, read, save, sha


def visualize_graph(values):
    result=[]
    for idx in np.flatnonzero(values>0):
        a,b,s=ASSIGNMENTS[idx]
        p=PARTITIONS[a]
        q=PARTITIONS[b]
        result.append(dict(early_groups=p,late_groups=(q[s],q[1^s]),tie_weight=float(values[idx])))
    return result


def query(early,late,decoders=None):
    if len(early)!=4 or len(late)!=4:
        raise ValueError("Supply four independent early and four late video inputs.")
    cv2.setNumThreads(1)
    decoders={} if decoders is None else decoders
    model=IntPhysHuge.target_only(ASSETS)
    visuals={}
    for path in dict.fromkeys(early+late):
        pixels,index=observations(path,decoders.get(path))
        if len(set(index))!=SAMPLES:
            raise ValueError("All video inputs need 24 distinct inner frames.")
        visuals[path]=(pixels,encode_observations(pixels,model))
    # Only image arrays and geometry reach the matching or graph solver.
    px,lat=zip(*(visuals[k] for k in early+late),strict=True)
    c=compute_case(px,lat,[FORE]*4+[LATE]*4)
    guess={}
    for name, p in c["matrices"].items():
        e=np.asarray(p)
        ordinary,_=infer(e)
        revision,_,_=estimate(e)
        guess[name]=dict(initial=visualize_graph(ordinary["initial"]),two_views=visualize_graph(ordinary["verified"]),
                         confirmed=visualize_graph(revision["confirmed"]),all_views=visualize_graph(ordinary["full"]))
    return c,guess


def verify():
    root=OUT/"continuity"
    path=root/"costs.json"
    assert sha(path)==(root/"costs.sha256").read_text().strip()
    archive=read(path)["cases"][0]
    mapping={r["name"]:r["decoder"] for r in roster()}
    file=lambda name:ASSETS/"intphys_main"/f"{name}.mp4"
    a=[file(z) for z in archive["early"]]
    b=[file(z) for z in archive["late"]]
    assert a!=b
    specs={file(z):mapping[z] for z in archive["early"]}
    result,predictions=query(a,b,specs)
    errors={k:float(np.max(np.abs(np.asarray(v)-archive["matrices"][k]))) for k,v in result["matrices"].items()}
    assert result["selected"]==archive["selected"] and max(errors.values())<1.e-5,errors
    save(OUT/"blind-video-replay.json",dict(scene=archive["scene"],costs=sha(path),checked=errors,
          phase_orders_independent=True,visual_decisions=predictions))
    print("Replayed separate visual streams",errors,flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--early",nargs=4,type=Path)
    p.add_argument("--late",nargs=4,type=Path)
    p.add_argument("--verify",action="store_true")
    args=p.parse_args()
    sys.path.append(str(ASSETS/"intphys-deps"))
    if args.verify:
        verify()
    elif args.early and args.late:
        _,data=query(args.early,args.late)
        print(json.dumps(data,indent=2))
    else:
        p.error("provide all early and late video inputs")
