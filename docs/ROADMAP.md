# ROADMAP — covtl-jupyter

This document plans the evolution of the COVTL Jupyter course after Phase 1.
Phase 1 (notebooks 00–03) is complete; the phases below are a *forecast*: content,
API surface expected, and prerequisites. Order and scope may evolve with the
ecosystem (check [covtl.org](https://covtl.org) and the release notes of
[covtl-pipeline](https://github.com/FBerthommier/covtl-pipeline)).

## Conventions that stay stable across phases

- English US everywhere (texts, file names, identifiers); the SAMPA engine
  notation (`.` syllable break, space short pause, `|` long pause).
- Red = vocalic branch, blue = consonantal branch (engine convention).
- The engine is **imported, never duplicated**: everything goes through
  `vtl_synth`, `sandhi`, and the shared `notebooks/notebook_utils.py`.
- Every notebook follows the pattern: *objective → short theory → code →
  observation → exercise*, stays runnable relatively independently, and uses
  `IPython.display.Audio` systematically.

---

## Phase 1 — Foundations (DONE, this repository)

| notebook | content |
|---|---|
| `00_setup_and_installation.ipynb` | installation, environment check, first synthesis, `PipelineResult` anatomy, troubleshooting |
| `01_covtl_concepts_and_the_polar_plan.ipynb` | polar targets (ρ, θ), branches and selectors, static projection, gestures & Articulatory Phonology |
| `02_trajectories_and_coarticulation.ipynb` | the `syltraj` engine, arcs/plateaus/excursions, clusters, resyllabification (*big.bi* → *bi.gbi*), VV arcs and the schwa waypoint |
| `03_inter_word_sandhi.ipynb` | `covtl-sandhi`: French liaison, English a→an + linking-r, six-language tour, modes (`g2p`/`post`/`pre`), levels, invariants |

## Phase 2 — Prosody, phonation, and the laboratory (planned)

### `04_phonation_and_prosody.ipynb`

- **Phonation modes** through the whole-phrase phonation selector:
  `Pipeline(tag_overrides={'*': {'voicing': 'breathy' | 'creaky' | 'whisper'}})`;
  A/B/C/D listening battery (measured RMS deltas vs normal: breathy 0.017,
  creaky 0.048, whisper 0.026 — engine README), per-vowel overrides and the
  precedence rule (explicit per-key entry wins over `'*'`).
- **Glottal layer anatomy**: the 11 glottis columns of the `.tract` file,
  voicing/VOT events, the pressure–effort coupling.
- **Expressive prosody** (`Pipeline(expressive=True)`): syntactic breathing
  groups (per-language function-word dictionaries, 130 ms breath pauses) and
  the sculpted F0 contour (declination +3 %/−15 %, block re-attacks, pitch
  accents, nuclear fall). Show that only the glottis f0 column and pause
  durations change — never the tract.
- **Exercises**: register perception quiz (normal vs breathy vs creaky vs
  whisper), build a question/statement pair by editing F0, find a sentence
  whose breathing groups surprise you and explain the 5-word balance.
- *Prerequisite:* covtl ≥ 1.2 (phonation + expressive prosody are Python-API
  features; the CLI stays phonetically neutral by default).

### `05_console_laboratory.ipynb`

- **Bridge to [covtl-console](https://github.com/FBerthommier/covtl-console)**:
  launch the local web UI (`pip install covtl` already ships it; run
  `covtl-console`, open <http://127.0.0.1:8421>).
- Guided tour of the console features that complement the notebooks: the
  continuous polar display (one anchor pair at a time, red vocalic arc +
  blue consonantal loops, hollow rings for reduced vowels), the syllable
  block compiler with clickable (ρ, θ) target cards, the spectrogram with
  anchor overlay, the red-reject SAMPA guard.
- **Jupyter vs Console comparison**: same phrase synthesized in both; what
  each tool shows best (notebooks = code + reproducible figures; console =
  interactive exploration, WYSIWYG synthesis, keyboard-driven scrubbing).
- Programmatic access to the console's HTTP bridge (`/api/compile`,
  `/api/synthesize`, `/api/status`) for students who want to script the lab.
- *Prerequisite:* the console is installed with `pip install covtl`; no
  offline mode — the bridge must answer on port 8421.

### `06_articulatory_phonology_exercises.ipynb`

- A graded problem set (with a hidden/last-cell answer key) covering the
  whole Phase 1 + 2 material: target placement, selector reasoning, cluster
  timing laws, liaison blocks, phonation identification.
- Two "clinical" case studies: French h-aspiré (blocked liaison) and German
  Glottalversatz (anti-liaison), each with data tables from `sandhi/data/`.
- A mini-project template: "describe one cross-language boundary phenomenon
  not covered by the package" (theory → hypothesis → SAMPA test → listening).
- *Prerequisite:* notebooks 00–05.

## Phase 3 — Research extensions (planned)

### λ assimilation (`covtl-lambda`)

- Integration of the planned **λ (lambda) assimilation parameter**: a
  continuous knob blending consonant place toward the vowel context.
- Expected API: an extension of the projection/target resolution layer
  (`vtl_synth.core`, §extension points of ARCHITECTURE.md); notebooks will
  expose λ sliders over VCV sequences and measure the resulting place shift.
- Positioning w.r.t. the literature: magnitude of place assimilation across
  word boundaries vs the categorical sandhi rules of Phase 1.
- *Blocked on:* public release of the `covtl-lambda` package — the notebooks
  will land as soon as the parameter is part of an installable engine.

### Research / open-project notebooks

- **EMA alignment replication**: re-run the CTW alignment protocol of
  Berthommier 2026 (arXiv:2609.31508) on synthetic trajectories (`.polar`
  files as the model side, provided EMA corpora as the data side).
- **F2 trajectory study**: extract VCV F2 contours from the synthesized
  audio and compare with the Öhman S-curve analysis (Interspeech 2025).
- **Perception experiment templates**: 2AFC listening batteries generated
  from the pipeline (paired WAVs, randomized presentation, CSV export).
- Each research notebook ships as a *template* with `TODO` markers, not as
  a finished analysis — the point is to be completed by students.

### Reproducible environment (Binder)

- `binder/` + `environment.yml` pinning `covtl`, `jupyter`, `ipywidgets`,
  `matplotlib`; a Badge link on the README once the image builds reliably.
- Caveat to solve: the engine bundles VocalTractLab binaries via the
  `vocaltractlab-cython` wheel — Binder images must keep enough headroom and
  a Linux-compatible wheel; until then, local installation remains the
  reference path (notebook 00).
- Optional: `pip install covtl-jupyter` (the notebooks as a package, with a
  `covtl-jupyter-launch` entry point starting Jupyter on the course folder).

### Internationalization

- The course is **English US from the start** (per repository policy); the
  remaining i18n work is a French mirror (`README.fr.md`, translated
  notebooks or a side-by-side guide), driven by demand from French-speaking
  phonetics programs.

---

## Tracking

| phase | status | target |
|---|---|---|
| 1 — foundations | ✅ complete | this commit |
| 2 — prosody/phonation + console + exercises | planned | after covtl 1.2.x stabilizes on PyPI |
| 3 — λ, research, Binder, i18n | planned, partially blocked upstream | as `covtl-lambda` ships |

Feedback and requests (e.g. "prioritize the console notebook") are welcome
through the issue tracker of this repository.
