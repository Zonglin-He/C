"""Infer a contact hypothesis from one visual experience and one visible query."""
from argparse import ArgumentParser
from pathlib import Path
import json

import cv2
import numpy as np

from mass_crossed_replication import (OUT as SEALED, RES, Reasoner, clearance, contact_probes, digest, read)
from mass_crossed_revision import OUT as REVISION, frozen_head, query_witness, revise
from mass_crossed_collision import CHECKPOINT, latent_locations, rgb_locations


def load_clip(path, frames):
    clip=np.load(path,allow_pickle=False)
    if frames == 16 and clip.shape == (2,8,RES,RES,3):
        clip=clip.reshape(16,RES,RES,3)
    if clip.shape!=(frames,RES,RES,3) or clip.dtype!=np.uint8:
        raise ValueError(f"Expected {frames} RGB uint8 frames at {RES}×{RES} in {path}")
    return clip


def extra_positions(model,clip,heads):
    torch=model.torch
    sample=np.repeat(clip[None],6,axis=0)
    model.encoder.out_layers=[27]
    try:
        with torch.inference_mode():
            with torch.autocast("cuda",dtype=torch.bfloat16):
                z=model.encoder(model.standardize(sample))[0]
            tok=(z.float()@model.l28_projection).cpu().numpy().reshape(6,4,256,96).astype(np.float16)
    finally:
        model.encoder.out_layers=None
    return latent_locations(tok,heads),rgb_locations(sample[None])


def infer(source,query,witness=None):
    protocol=read("protocol.json")
    assert all(digest(SEALED/f)==h for f,h in protocol["frozen"].items())
    assert digest(CHECKPOINT)==protocol["checkpoint"]
    model=Reasoner()
    context=source.reshape(2,8,RES,RES,3)
    # Padded duplicates share batching code only. Each model batch item sees
    # one source history and one query.
    bank=np.concatenate((context,context,query[None],query[None]))
    prediction,rgb,tokens=model.run(bank)
    head=read("frozen-readouts.json")
    geometry=np.load(SEALED/"frozen-geometry.npz")
    linear=frozen_head(geometry)
    latent=latent_locations(tokens,linear)
    probes={}
    for mode,v in prediction.items():
        p=contact_probes(v["features"][None],head["single"][mode],head["pair"][mode])["single"]
        probes[mode]={k:q["correct"][0][0][0] for k,q in p.items()}
    later=None
    if witness is not None:
        rev=read("protocol.json",REVISION)
        later=extra_positions(model,witness,linear)
    hypotheses={}
    for index,(name,pos) in enumerate((("latent",latent),("rgb",rgb[None]))):
        eta,dist,free,gap=clearance(pos)
        e=geometry[name+"_residual"]
        def probability(clearance_value):
            return float((len(e)-np.searchsorted(e,-clearance_value,side="left")+.5)/(len(e)+1.))
        details=dict(response=float(eta[0,0]),remaining_driver_travel_pixels=float(free[0,0]),
                     target_clearance_pixels=float(gap[0,0]),
                     prior_contact=probability(float(geometry[name+"_prior_eta"])*free[0,0]-gap[0,0]),
                     contact=probability(dist[0,0,0]))
        if later is not None:
            dx,available=query_witness(pos,later[index][:,:4])
            estimate=revise(np.broadcast_to(eta[:,:,None],dx.shape),dx,available,rev["noise"][name])
            details.update(new_actor_displacement_pixels=float(dx[0,0,0]),updated_response=float(estimate[0,0,0]),
                           updated_contact=probability(estimate[0,0,0]*free[0,0]-gap[0,0]))
        hypotheses[name]=details
    return dict(geometry=hypotheses,probe=probes,uses_future_candidate=False,input_frame_counts=[
                len(source),len(query),0 if witness is None else len(witness)])


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--source",required=True,type=Path)
    parser.add_argument("--query",required=True,type=Path)
    parser.add_argument("--witness",type=Path)
    args=parser.parse_args()
    cv2.setNumThreads(1)
    print(json.dumps(infer(load_clip(args.source,16),load_clip(args.query,8),
                           load_clip(args.witness,8) if args.witness else None),indent=2))
