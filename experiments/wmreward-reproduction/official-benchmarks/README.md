# Official Benchmark Evaluation

Both official benchmarks use the same Visual Evidence Transport operator on the frozen V-JEPA 2 Predictor's projected future features. The Encoder supplies visual evidence in the same feature space. A single coefficient is calibrated from public Physion++ readout data and shared by both evaluations.

```text
b = Predictor(Encoder(query))
v = Align(Encoder(evidence))
z = b + alpha * mask * (v - b)
y = Readout(z, query_context)
```

## Physion++

Use the four released test CSVs as the roster. Each contains 192 RGB videos with the official binary target–zone contact label and prediction cutoff. Read frames that precede `start_frame_for_prediction` and include the cue supplied by the release. The archive has two deformability directory names. Both are part of the same official property row.

The V-JEPA interface samples the legal RGB prefix every five source frames and forecasts over the 160-source-frame horizon described in the supplement. The phase input is resized to 128×128. Long legal prefixes remain available to the frozen RoPE model. The 160-frame inference cap in the paper describes its representation and dynamics training. The public readout ZIP contains 800 examples, compared with 768 described in the paper, and the release provides the exact test roster through CSVs. The adapter uses all 800 public readout videos. The single missing red cue in the official test archive uses a full-image grid.

The output adapter maps native and demonstrated features into the same cue-relative coordinate frame, uses a cosine-weighted source bank of 24 visual neighbors from the public readout split, and scores each trial independently using the shared MLP readout. Neighbor retrieval excludes self and exact duplicate RGB. The same query representation and readout are used for both arms. Scenario and property names are used for disaggregated reports. Only the official readout set may contribute supervised labels and visible reference futures.

[Dataset and official split](https://dingmyu.github.io/physion_v2/) · [Paper and Appendix A/D](https://www.mit.edu/~k2smith/pdf/Tung_Ding_et_al_PhysionPP_2023.pdf)

## CoPhy

The 14 configurations correspond to the train–test settings in the paper's Tables 2–4. All benchmark IDs are taken from the official repository at revision `170fe463c9e80ddf0978110438a710cabb4997e2`. All 42 split text files were checked byte-for-byte against the published Zenodo split ZIP.

In CollisionCF the file suffix identifies the training domain. The official `test_moving_sphere` roster contains moving cylinders, and `test_moving_cylinder` contains moving spheres. Pair each training roster with the test roster sharing its suffix. The two pairs have zero shared IDs. Mixing suffixes would share 1,620 and 1,592 cases, respectively. The split audit records velocity and object-type checks from original assets.

Both arms have full factual AB and one RGB frame of C. The official frozen de-rendering checkpoint supplies object slots, presence, boxes in AB and C, and the coordinate anchor at C. The Encoder extracts evidence from AB. The alignment samples its tubelets at the observed box centers and matches the same object slots and frame times used by the Predictor for C. A presence mask limits fusion to slots visible in both sequences. The same pose head reads out the original or corrected latent features using the same C anchor and time covariates. The head is fitted on native forecasts from the corresponding official training split. The official metric uses D frames, divides by the number of predicted-present objects, and averages over the first two spatial coordinates for BallsCF and the first three for BlocktowerCF and CollisionCF. The evaluator matches the official validation batch averaging. Test reference states are opened by the scorer.

[Official CoPhy code](https://github.com/fabienbaradel/cophy/tree/170fe463c9e80ddf0978110438a710cabb4997e2) · [Paper](https://arxiv.org/pdf/1909.12000) · [Archive and checksums](https://zenodo.org/records/3674790)

## Runs and sources

```bash
bash evaluate_official.sh physion
bash evaluate_official.sh cophy
python report.py
```

The shell entry point uses the workstation experiment runtime at `/tmp/stop-vti-control/run.sh`, the existing local V-JEPA 2 ViT-g checkpoint, and a pinned CoPhy code checkout. Physion++ assets retain ZIP CRC checks. CoPhy download ranges are resumable and the assembled TAR is checked against the Zenodo MD5 before evaluation. Paper numbers and local raw results are stored inside `evidence/physion` and `evidence/cophy`. The rendered `main-results.md` identifies paper values, measured values, and settings waiting for evaluation.
