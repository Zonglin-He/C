# VideoWorld 2 test-time spatial skills

The target is an executable latent operation extracted from a visual demonstration and applied to a separate starting image. The reproducible model is the frozen released dLDM codec. The additional DiT appearance check uses author-supplied codes, 480×832 output, 93 frames, 35 steps, guidance 7, and seed 0. The paper's autoregressive policy is a separate component. Its training code and released task checkpoint could not be identified in the audited release, and the author's public response confirms the dLDM scope. [Paper](https://arxiv.org/html/2602.10102v1), [official source](https://github.com/ByteDance-Seed/VideoWorld/tree/3dc3e563e201cebab0e947177e79117c885ec3ba/VideoWorld2), [maintainer reply](https://github.com/ByteDance-Seed/VideoWorld/issues/16).

## Inputs

- Code and tokenizer configuration come from commit `3dc3e563e201cebab0e947177e79117c885ec3ba`. Weights come from release `6d9e76c2353a97bc1b4687118f5a30a41198e1ad` and are verified by SHA-256. [Weight files](https://huggingface.co/maverickrzw/VideoWorld2_dLDM_2B/tree/6d9e76c2353a97bc1b4687118f5a30a41198e1ad).
- The published data are pinned to `cf373d991be49e3ae1de9e2e2274d7b8bac6562c`. The study uses the first two annotated transitions of four complex paper-airplane and four block-tower videos. Each operation is sampled at 33 evenly spaced time points within its keyframe boundaries. Source videos are separated between support and query per trial. The [training-cache audit](evidence/train-overlap.json) lists clips derived from all eight sources, so these trials identify demo-conditioning effects on in-domain videos. [Benchmark files](https://huggingface.co/maverickrzw/Video-CraftBench_v0.1/tree/cf373d991be49e3ae1de9e2e2274d7b8bac6562c).
- The main decoder sees one query start image and a code sequence freshly inferred from other videos. It receives no task names, natural-language instructions, query future frames, candidate answers, or hand-coded object transformation. Test-time code inference uses the native frozen 1,000-way quantizer.
- Corpus, sample roster, temporal window, resize, output reference, and random seed are saved to the source and evidence directory. The metrics use the query future offline after generation. Their reference frames are real benchmark frames.

## Comparisons

| Group | Comparison |
| --- | --- |
| Release check | Decode the first supplied 92-code clip for 13 official paper scenes. Also run two full coherent-code sequences, one per paper task. This measures the supported rendering path. |
| E2 | Same-step demo from another video. Controls swap to its other operation, shuffle the order of interior frames, repeat a static first frame, or keep the query unchanged. |
| E3 | Mirror the query and its evaluation reference, then reapply the same codes. A control learns codes from the mirrored demo. This tests a controlled change in geometry. |
| E4 | Apply two code sequences from different demonstrations to the same query. The output endpoint of the first operation initializes the second. Controls reverse the order, repeat the first operation, or generate from static codes. |

All interventions use the same 240×416 coarse codec decoder and 33 frames per operation. The derivation and attribution claims apply to this codec protocol. It omits the fine video appearance renderer from the paired E2–E4 comparison.

## Readout

Report full-image RGB error, error within the top quartile of the smoothed real change mask, relative progress from the unchanged image to the annotated endpoint, and cosine agreement of blurred grayscale change deltas. Progress of 0 reproduces the unchanged reference, and a negative value increases the endpoint error. Paired exploratory 95% intervals resample source videos and aggregate their two operation endpoints. The localized pixel scores are visual proxies. The small repeated-source experiment does not measure blind semantic success rates or isolate acquisition of a skill outside the model's training data.

The literature overlap includes [DiTFlow](https://ditflow.github.io/) and [World Models as Native Latent Action Models](https://arxiv.org/abs/2611.30898). The composition and geometry controls test evidence beyond general reference-motion transfer.

## Follow-up checks

The inverse comparison encodes the support clip in reverse frame order. The same query begins at the operation's ending frame. The earlier image is used as the offline target. The controls encode the support in forward order, encode a static reversed start, or keep the query fixed. This is a derived reversal of real footage. The same-video diagnostic encodes the query's actual demonstrated operation as a separate reconstruction ceiling.

The discrete search uses two external support videos per operation. Four consecutive code blocks choose between two donors, yielding 16 legal mixtures. Selection minimizes change-weighted RGB reconstruction error across the two support videos. The stronger unmixed donor under the same support objective is the comparison. Fresh output is generated for the regular and mirrored query after selection. The target query's future is used only for evaluation.
