"""One-world language-free inference from two observed interactions and a short query."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json

import cv2
import numpy as np
from scipy.special import expit

from composed_collision import decode_latent, marker, observe, reach
from composed_collision_data import N_CAL, N_PER, OUT, RES, capture, digest, read, save


def eight(path):
    from decord import VideoReader
    video=VideoReader(str(path),width=RES,height=RES,num_threads=1)
    if len(video)!=8:
        raise ValueError(f"Supply exactly eight already sampled frames for each clip. Got {len(video)}")
    return video.get_batch(list(range(8))).asnumpy()


def infer(paths, witness=None, readouts=OUT/"readout-heads.npz"):
    clips=[eight(f) for f in [*paths,*([witness] if witness else [])]]
    assert len(clips) in (5,6)
    runtime=read("runtime-parameters.json")
    assert digest(readouts)==runtime["heads"]
    with np.load(readouts,allow_pickle=False) as z:
        heads={j:tuple(z[str(j)+key] for key in ("_w","_mean","_bias")) for j in range(3)}
    # Match the extraction batch size; repeated items are only padding.
    tapes=np.stack(clips+[clips[-1]]*(8-len(clips)))
    vec=decode_latent(capture(tapes),heads)[:len(clips)]
    # Adapt a one-world query to the crossed evaluator by duplicating each
    # supplied factor; there are no observations from another world.
    slots=[0,1,1,2,3,3,4]+([5,5] if witness else [])
    physical=observe(vec[slots],marker(clips[4][0]))
    a,b=physical["coefficients"][:,0,0]
    cfg=runtime["parameters"]["latent"]
    initial=float(reach(*physical["query"],a,b))
    result=dict(observed_clips=len(clips),factor_first_before=float(a),factor_second=float(b),
                early_margin=initial,early_score=float(expit(initial/cfg["scale"])),
                visible_source_sha256=[sha256(q.tobytes()).hexdigest() for q in clips])
    if witness:
        t,g,goal,a1,_,_=physical["witness"][0]
        pos=float(reach(t,g,goal,a,b))
        score=float(reach(t,g,goal,a1,b))
        result.update(factor_first_after=float(a1),after_margin=score,
                      after_score=float(expit(score/cfg["witness_scale"])),
                      after_position_only=float(expit(pos/cfg["witness_scale"])))
    return result


def write_clip(path, images):
    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*"FFV1"),30.,(RES,RES))
    assert writer.isOpened()
    try:
        for x in images:
            writer.write(np.ascontiguousarray(x[...,::-1]))
    finally:
        writer.release()
    assert np.array_equal(eight(path),images)


def verify():
    i=N_CAL+N_PER
    j,k=0,1
    assets=np.load(OUT/"visual.npy",mmap_mode="r")
    tapes=assets[i]
    manifest=read("manifest.json")["rows"][i]
    assert [sha256(v.tobytes()).hexdigest() for v in tapes]==manifest["observed"]
    f=OUT/"predictions.json"
    assert digest(f)==(OUT/"pre-score.sha256").read_text().strip()
    baseline=read(f.name)["rows"][i-N_CAL]["latent"]
    with TemporaryDirectory(prefix="two-visual-factors-") as td:
        names={u:Path(td)/f"observed-{u}.mkv" for u in (0,1,2,3,5,6,7)}
        for u,path in names.items():
            write_clip(path,tapes[u])
        early=infer([names[x] for x in (0,1,3,5,6)])
        corrected=infer([names[x] for x in (0,2,3,5,6)],names[7])
    s=baseline["scores"]
    fixed={"early":abs(early["early_score"]-s["composed"][j][k]),
           "wrong":abs(corrected["early_score"]-s["wrong_first"][j][k]),
           "position_only":abs(corrected["after_position_only"]-s["wrong_then_position"][j][k]),
           "revised":abs(corrected["after_score"]-s["revise_first"][j][k])}
    assert max(fixed.values())<1e-4,fixed
    assert early["visible_source_sha256"][-1]==corrected["visible_source_sha256"][4]
    assert abs(early["factor_second"]-corrected["factor_second"])<1e-7
    save("raw-query.json",dict(seed=manifest["seed"],prediction=digest(f),score_errors=fixed,
       original=early,wrong_and_revised=corrected,frames_per_clip=8,query_from_another_world=False))
    print("Verified separate raw clips, same query, frozen second response",fixed,flush=True)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--verify",action="store_true")
    p.add_argument("--clip",type=Path,nargs=5,metavar=("A_PRE","A_POST","B_PRE","B_POST","QUERY"))
    p.add_argument("--witness",type=Path)
    a=p.parse_args()
    if a.verify:
        verify()
    elif a.clip:
        print(json.dumps(infer(a.clip,a.witness),indent=2))
    else:
        p.error("Five ordered visual clips or --verify are required")
