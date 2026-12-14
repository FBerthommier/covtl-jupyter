# COVTL Jupyter — articulatory phonology, hands-on

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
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
consonant closures reach beyond it (blue branch) — with glides and /h/ *inside* —
and each consonant commands only the articulators its **selector** lists, which
is why coarticulation here is *structural*, not a smoothing added after the fact.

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

> **Python 3.10+ required.** The VocalTractLab 2.4 binaries travel as prebuilt
> wheels inside `vocaltractlab-cython` (3.10–3.14, Windows/Linux/macOS) —
> nothing else to download.

## Version policy

The course is validated on **covtl-synth 1.2.4 and 1.2.7** and requires
`covtl>=1.2.7,<1.3`. Version-sensitive statements carry an explicit `[CODE]`
tag and say which version they describe (e.g. the VV protection strategy of
1.2.4+, the tongue-root trace convention of 1.2.7). The bootstrap cell of every
notebook prints the version you are running.

## The notebooks

| # | notebook | you learn |
|---|---|---|
| 00 | [Setup and installation](notebooks/00_setup_and_installation.ipynb) | install & verify, first synthesis, `PipelineResult` anatomy, the engine banner, troubleshooting |
| 01 | [COVTL concepts and the polar plan](notebooks/01_covtl_concepts_and_the_polar_plan.ipynb) | polar targets, branches and **selectors**, the projection `P[p] = c₁ + ρ·c₀·cos(c₂ − θ)` verified against the engine, published-vs-engine constants, gestures (Browman & Goldstein) |
| 02 | [Trajectories and coarticulation](notebooks/02_trajectories_and_coarticulation.ipynb) | the block schedule (10 ms steps), motor vs display trajectories, the **VV closure probe + soft rectification** experiment, *big.bi* → *bi.gbi* measured |
| 03 | [Inter-word sandhi](notebooks/03_inter_word_sandhi.ipynb) | French liaison, linking-r — **measured bit-identical** — the six-language tour, coverage levels generated live |
| 04 | [From the model to the speech signal](notebooks/04_from_the_model_to_the_speech_signal.ipynb) | the `.tract` file (30 columns, who drives what), sagittal views, **two formant instruments** and when each lies, the SAMPA guard |
| 05 | [Understanding syllabification](notebooks/05_understanding_syllabification.ipynb) | the C.C dot rule, bit-identity proofs, the **anchor arithmetic** (word onsets, δ-weights), word/phrase boundaries |
| 06 | [COVTL vs VTL](notebooks/06_covtl_vs_vtl.ipynb) | the ecosystem map (PyPI vs git-only vs gated), the CLI, linear-vs-arc-vs-**protected** corridor experiment |
| 07 | [Speakers and languages](notebooks/07_speakers_and_languages.ipynb) | the 5-speaker registry and its layers, per-speaker constants, language profiles, the two dials (speaker × language) |
| 08 | [What does COVTL model?](notebooks/08_what_does_covtl_model.ipynb) | the four layers, what the model does **not** model, the formal distinctions, open questions |
| 09 | [Experimental research templates](notebooks/09_experimental_research_templates.ipynb) | the CTW/EMA study **replicated from archived data** against `reference_stats.json`, the F2 VCV template, USC-TIMIT sketch |
| 11 | [The console laboratory](notebooks/11_console_laboratory.ipynb) | the local HTTP bridge, guarded start/probe/stop, endpoints and job pattern |
| 12 | [Phonation and prosody](notebooks/12_phonation_and_prosody.ipynb) | the four glottal modes (tract **bit-identical**, column signatures), expressive prosody measured |
| 13 | [Exercises and solutions](notebooks/13_exercises_and_solutions.ipynb) | cumulative sets ●/●●/●●● with answer keys and evaluation criteria |

Every notebook follows the same pedagogical pattern — **scientific question →
objectives → concept → predict → run → observe → compare with publications →
limits → exercises → answer key** — and carries an **epistemic tag** on every
strong claim: `[PUBLICATION]` `[CODE]` `[DOCUMENTATION]` `[EXPERIMENTAL]`
`[INTERPRETATION]` `[HYPOTHESIS]` `[UNVERIFIED]` (see
[docs/SCIENTIFIC_CONSISTENCY.md](docs/SCIENTIFIC_CONSISTENCY.md)).

Notebook 10 (the `covtl-lambda` patch) is **gated**: it exists upstream but is
not on PyPI and is not taught — see notebook 06 §4 for why.

Notebook 09 reads the archived EMA/CTW data from a local clone of the companion
repository [EMA-to-Maeda](https://github.com/FBerthommier/EMA-to-Maeda) (about
0.5 GB; set `EMA_TO_MAEDA_ROOT`, see notebook 09 §2). Without it, its three
replication cells skip cleanly and the rest of the notebook runs.

## Repository structure

```text
covtl-jupyter/
├── README.md                    ← you are here
├── LICENSE                      GPL-3.0-or-later (code)
├── LICENSE-DOCS.md              CC BY-SA 4.0 (texts & figures)
├── requirements.txt             pinned course dependencies
├── environment.yml              conda/Binder environment
├── .gitignore                   notebook outputs & regenerable media are not committed
├── notebooks/
│   ├── 00…13_*.ipynb            the course (see table above)
│   └── notebook_utils.py        shared synthesis + plotting helpers
├── tests/
│   ├── test_consistency.py      engine facts + pinned reference outputs
│   └── data/reference_outputs.json
├── .github/workflows/notebooks.yml   CI: pytest + nbmake
├── assets/                      light figures shipped with the course
└── docs/
    ├── ROADMAP.md               phases & findings appendix
    └── SCIENTIFIC_CONSISTENCY.md  the epistemic rules of the course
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
| [EMA-to-Maeda](https://github.com/FBerthommier/EMA-to-Maeda) | archived EMA/CTW data + reference statistics used by notebook 09 (MIT) |

This repository **imports the engine, never duplicates it**: all synthesis goes
through `vtl_synth.Pipeline` and `sandhi`; the shared helpers live in
[`notebooks/notebook_utils.py`](notebooks/notebook_utils.py).

## Tests

```bash
pip install pytest nbmake
pytest tests/test_consistency.py -v     # engine facts + pinned outputs
pytest --nbmake notebooks/              # execute every notebook
```

## License

**Code: GPL-3.0-or-later** — see [LICENSE](LICENSE). **Texts and figures:
CC BY-SA 4.0** — see [LICENSE-DOCS.md](LICENSE-DOCS.md). This course is part of
the COVTL ecosystem, whose licensing is mandatory: VocalTractLab,
`vocaltractlab-cython` and the engine are GPL-3.0, so derivative code cannot be
relicensed under MIT/Apache/BSD.

## Citation

If you use COVTL (through this course or the engine) in academic work, please
cite the model's publications:

1. F. Berthommier, *A mathematical model of the vowel space*, arXiv:2111.00868, 2021. <https://arxiv.org/abs/2111.00868>
2. F. Berthommier, *Why can big.bi be changed to bi.gbi? A mathematical model of
   syllabification and articulatory synthesis*, arXiv:2307.02299, 2023. <https://arxiv.org/abs/2307.02299>
3. F. Berthommier, *Synthèse de syllabes avec un modèle de Maeda piloté par une
   représentation complexe*, JEP-TALN-RECITAL 2024, pp. 541–550. <https://aclanthology.org/2024.jeptalnrecital-jep.55/>
4. F. Berthommier, *Articulatory modeling of the S-shaped F2 trajectories observed
   in Öhman's spectrographic analysis of VCV syllables*, Interspeech 2025 (poster). <https://hal.science/hal-05233039>
5. F. Berthommier, *Assessing a mathematical model of syllable production via CTW
   alignment with EMA data*, arXiv:2609.31508, 2026. <https://arxiv.org/abs/2609.31508>

… and **VocalTractLab** itself — P. Birkholz, *VocalTractLab 2.4* (TU Dresden)
<https://www.vocaltractlab.de>; see the engine's `THIRD_PARTY_NOTICES.md`.
