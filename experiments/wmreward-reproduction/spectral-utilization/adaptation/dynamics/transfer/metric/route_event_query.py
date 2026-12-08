"""Construct and update a query forecast from input videos alone."""
from argparse import ArgumentParser
from pathlib import Path

import cv2
import numpy as np
import torch

from gs_bowling_motion import save
from route_event_clock import DONOR, EARLY, FUTURE, Frozen, PATCH, RES, digest, encode, identify, predict, prep_branch


def read_clip(path,count):
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(f"Cannot open {path}")
    frames=[]
    try:
        while True:
            ok,image=cap.read()
            if not ok:
                break
            if image.shape!=(RES,RES,3):
                raise ValueError(f"Expected {RES} by {RES} pixels in {path}")
            frames.append(cv2.cvtColor(image,cv2.COLOR_BGR2RGB))
            if len(frames)>count:
                break
    finally:
        cap.release()
    if len(frames)!=count:
        raise ValueError(f"Expected {count} sampled frames in {path}")
    return np.asarray(frames)


def run(query,demos,output,clock_definition):
    prefix=read_clip(query,len(EARLY))
    support=[read_clip(path,len(DONOR)) for path in demos]
    observed=identify(prefix,EARLY)
    receiver=observed["geometry"][0]
    ix=np.argsort(np.sum((PATCH-receiver)**2,axis=1),kind="stable")[:32]
    model=Frozen()
    output.mkdir(parents=True,exist_ok=False)
    trace=[]
    features=[]
    images=[]
    with torch.inference_mode(),torch.autocast("cuda",dtype=torch.bfloat16):
        batch=np.repeat(prefix[None],2,axis=0)
        baseline=predict(model,batch,False)[0][:,ix]
        if clock_definition=="geometry":
            baseline=baseline.astype(np.float16).astype(np.float32)
        for video,path in zip(support,demos,strict=True):
            donor=identify(video,DONOR)
            alignment=donor["clock"] if clock_definition=="geometry" else donor["observed"]
            adjusted=donor|dict(observed=alignment)
            clips=prep_branch(prefix,video,observed,adjusted)
            index=(2,3,6,7)
            raw,hold,mapped,mapped_hold=encode(model,np.asarray([clips[i] for i in index]))[:,:,ix]
            plain=baseline+raw-hold if clock_definition=="geometry" else baseline+(raw-hold)
            z=np.asarray([plain,baseline+mapped-mapped_hold],dtype=np.float16)
            features.append(z)
            images.append(clips[-1][len(EARLY):])
            trace.append(dict(video=str(path),hash=digest(path),source_contact_evidence=donor["contact"],
                 source_clock=alignment,query_contact_clock=observed["clock"] if donor["contact"] else None,
                 additive_clock_shift=alignment-observed["clock"]))
    feat=output/"forecasts.npy"
    video=output/"visual-hypotheses.npy"
    np.save(feat,np.asarray(features),allow_pickle=False)
    np.save(video,np.asarray(images),allow_pickle=False)
    modes=["matched_clock","matched_clock_recolored"] if clock_definition=="geometry" else ["timed_motion","timed_recolored"]
    save(output,"inference.json",dict(query=str(query),query_hash=digest(query),source_updates=trace,
         hypothetical_opportunity=observed["clock"],timestamps=FUTURE.tolist(),patch_indices=ix.tolist(),
         clock_definition=clock_definition,modes=modes,forecast_hash=digest(feat),visual_hypotheses_hash=digest(video)))
    print([(r["source_contact_evidence"],r["query_contact_clock"]) for r in trace],flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--query",type=Path,required=True,help="8 observed frames sampled at a fixed interval")
    parser.add_argument("--demo",type=Path,action="append",required=True,help="22 frames at the same sampling interval")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--clock-definition",choices=("motion","geometry"),default="motion")
    args=parser.parse_args()
    run(args.query,args.demo,args.output,args.clock_definition)
