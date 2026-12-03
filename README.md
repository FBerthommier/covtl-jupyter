# COVTL Jupyter — articulatory phonology, hands-on

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-notebooks-orange)](https://jupyter.org/)
[![Engine](https://img.shields.io/badge/engine-covtl--synth-8B0000)](https://github.com/FBerthommier/covtl-pipeline)
[![Website](https://img.shields.io/badge/website-covtl.org-2e7d32)](https://covtl.org)

**Learn articulatory phonology by listening to and watching an articulatory speech
synthesizer.** This course drives the [COVTL model](https://covtl.org)
(Berthommier) coupled with **VocalTractLab 2.4**: text in, vocal-tract motion,
waveform and polar trajectories out — 100% local, no cloud, no telemetry.

<p align="center">
  <img src="assets/polar_plan.png" alt="The COVTL polar plan: vowel targets in red inside the unit circle (anchors /a/ 180°, /i/ 300°, /u/ 60°), consonant targets in blue beyond it" width="480">
</p>

The core idea you will internalize: **every phoneme is a polar target**
*z = ρ·e^(iθ)* in a (ρ, θ) plan; vowels live inside the unit circle (red branch),
consonants reach beyond it (blue branch), and each consonant commands only the
articulators its **selector** lists — which is why coarticulation here is
*structural*, not a smoothing added after the fact.

## Who is this for?

- **Students** in Master's / PhD programs in phonetics, phonology and language
  sciences — no articulatory-synthesis background assumed.
- **Python level:** beginner to intermediate. Code cells are short and commented;
  everything runs from a single `pip install`.

## Quick start

```bash
pip install covtl          # the whole suite: engine + console + sandhi
pip install jupyter ipywidgets matplotlib   # course front end

jupyter lab notebooks/
```

Then open [`notebooks/00_setup_and_installation.ipynb`](notebooks/00_setup_and_installation.ipynb)
— it verifies your environment and runs your first synthesis in under a minute.
Details and troubleshooting live in that notebook; the [engine repository](https://github.com/FBerthommier/covtl-pipeline)
also carries a step-by-step Windows guide (`INSTALLATION.md`).

> Audio is synthesized by the bundled VocalTractLab 2.4 binaries
> (`vocaltractlab-cython` wheel) — nothing else to download.

## The notebooks (Phase 1)

| # | notebook | you learn |
|---|---|---|
| 00 | [Setup and installation](notebooks/00_setup_and_installation.ipynb) | install & verify, first synthesis (`hello world` → `h@.lo.w@Rld`), the anatomy of a `PipelineResult`, where to look when things break |
| 01 | [COVTL concepts and the polar plan](notebooks/01_covtl_concepts_and_the_polar_plan.ipynb) | polar targets (ρ, θ), the red/blue branches, **selectors** & superposition, the static projection `P[p] = c₁ + ρ·c₀·cos(c₂ − θ)`, links to Browman & Goldstein's **gestures** |
| 02 | [Trajectories and coarticulation](notebooks/02_trajectories_and_coarticulation.ipynb) | the `syltraj` engine: arcs, vowel plateaus, consonant excursions, clusters, resyllabification (*big.bi* → *bi.gbi*), the schwa waypoint of closing VV arcs |
| 03 | [Inter-word sandhi](notebooks/03_inter_word_sandhi.ipynb) | [covtl-sandhi](https://github.com/FBerthommier/covtl-sandhi): French liaison, English a→an & linking-r, the six-language tour, modes (`g2p`/`post`/`pre`) and levels (`minimal ⊆ standard ⊆ careful`) |

Every notebook follows the same pedagogical pattern — **objective → short theory →
code → observation → exercises** — and stays runnable relatively independently.
You will synthesize (and *hear*) `/ba/ /bi/ /bu/`, French liaison (*mon ami*),
English linking-r (*far away*), German Glottalversatz, and watch every phenomenon
in synchronized **polar-plan + time-trace** figures aligned with the audio clock.

### Planned (see [docs/ROADMAP.md](docs/ROADMAP.md))

- **Phase 2** — phonation & expressive prosody (breathy/creaky/whisper), the
  [covtl-console](https://github.com/FBerthommier/covtl-console) laboratory, a full
  exercise notebook.
- **Phase 3** — the λ assimilation parameter (`covtl-lambda`), research notebook
  templates, a Binder-ready environment.

## Repository structure

```text
covtl-jupyter/
├── README.md                    ← you are here
├── LICENSE                      GPL-3.0-or-later
├── requirements.txt             pinned course dependencies
├── .gitignore                   notebook outputs & regenerable media are not committed
├── notebooks/
│   ├── 00_setup_and_installation.ipynb
│   ├── 01_covtl_concepts_and_the_polar_plan.ipynb
│   ├── 02_trajectories_and_coarticulation.ipynb
│   ├── 03_inter_word_sandhi.ipynb
│   └── notebook_utils.py        shared synthesis + plotting helpers (red = vocalic, blue = consonantal)
├── assets/                      light figures shipped with the course
└── docs/
    └── ROADMAP.md               detailed plan of Phases 2 & 3
```

Synthesis outputs (`.wav`, `.tract`, `.polar`, …) land in `notebooks/out/` —
git-ignored, regenerable by re-running the notebooks.

## The COVTL ecosystem

| project | role |
|---|---|
| [covtl.org](https://covtl.org) | the project's website (downloads, docs, demos) |
| [covtl-pipeline](https://github.com/FBerthommier/covtl-pipeline) | the synthesis engine (`pip install covtl-synth`; module `vtl_synth`) |
| [covtl-sandhi](https://github.com/FBerthommier/covtl-sandhi) | inter-word sandhi rules for six languages (fr, en, it, es, pt, de) |
| [covtl-console](https://github.com/FBerthommier/covtl-console) | local web laboratory with a live polar display (port 8421) |

This repository **imports the engine, never duplicates it**: all synthesis goes
through `vtl_synth.Pipeline` and `sandhi`; the shared helpers live in
[`notebooks/notebook_utils.py`](notebooks/notebook_utils.py).

## Pedagogical principles

1. **Listen first, then look, then theorize** — every concept is anchored to an
   `IPython.display.Audio` player and a figure before the formal definition.
2. **Structural coarticulation is the thread** — selectors, superposition, schwa
   routing: one idea, revisited at every level of the course.
3. **Real APIs only** — notebooks read the engine's own target tables and rule
   packages live, so they never drift from your installed version.
4. **Predict-then-verify exercises** — each notebook ends with exercises that ask
   for a prediction *before* running the code.

## License

**GPL-3.0-or-later** — see [LICENSE](LICENSE). This course is part of the COVTL
ecosystem, whose licensing is mandatory: VocalTractLab, `vocaltractlab-cython` and
the engine are GPL-3.0, so derivative works cannot be relicensed under MIT/Apache/BSD.

## Citation

If you use COVTL (through this course or the engine) in academic work, please cite
the model's publications:

1. F. Berthommier, *A mathematical model of the vowel space*, arXiv:2111.00868, 2021.
2. F. Berthommier, *Why can big.bi be changed to bi.gbi? A mathematical model of
   syllabification and articulatory synthesis*, arXiv:2307.02299, 2023.
3. F. Berthommier, *Articulatory modeling of the S-shaped F2 trajectories observed
   in Öhman's spectrographic analysis of VCV syllables*, Interspeech 2025.
4. F. Berthommier, *Assessing a mathematical model of syllable production via CTW
   alignment with EMA data*, arXiv:2609.31508, 2026.

… and **VocalTractLab** itself (P. Birkholz) — see the engine's
`THIRD_PARTY_NOTICES.md`.
