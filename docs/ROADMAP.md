# ROADMAP — covtl-jupyter

Status after the 2026-12 redesign (Phase B): the course is **13 notebooks**
(00–09, 11–13; 10 gated), validated on covtl-synth **1.2.4** and **1.2.7**,
with a consistency test suite and CI.

## Conventions that stay stable

- English US everywhere; engine SAMPA notation (`.` syllable break, space
  short pause, `|` long pause).
- Red = vocalic branch, blue = consonantal branch (engine convention).
- The engine is **imported, never duplicated**; shared helpers in
  `notebooks/notebook_utils.py`.
- Every notebook: *scientific question → objectives → concept → predict →
  run → observe → compare with publications → limits → exercises → answer key*.
- Epistemic tags on every strong claim (see
  [SCIENTIFIC_CONSISTENCY.md](SCIENTIFIC_CONSISTENCY.md)).

## Course map (current)

| phase | notebooks | status |
|---|---|---|
| Foundations | 00 setup · 01 polar plan · 02 trajectories · 03 sandhi | **done** |
| Inside the signal | 04 artifacts & formants · 05 syllabification | **done** |
| Ecosystem & boundaries | 06 COVTL vs VTL · 07 speakers & languages · 08 what COVTL models · 11 console (guarded) | **done** |
| Research | 09 CTW/F2 templates (data archived, MIT) | **done** |
| Practice & voice | 12 phonation & prosody · 13 exercises | **done** |
| Gated | 10 λ assimilation (`covtl-lambda`) | **not developed** — patch-release, not on PyPI; never to be presented as a λ-model lineage |

## Phase 0 corrections — all applied

The Phase A audit (2026-12-04) found 20 issues; this appendix records each
finding individually (translated from the French audit report) with its
resolution. Tags: `[PUBLICATION]`/`[CODE]` per the audit.

| id | finding | resolution |
|---|---|---|
| F01 | nb02 presented the VV schwa routing as mandatory physics ("validated") — obsolete since synth 1.2.4, which replaced it with a probe-tuned soft rectification (routing kept only as fallback) | nb02 rewritten at the mechanism level: version table + measured experiment (direct 0.064 → protected 0.198 cm²); engine version printed at bootstrap |
| F02 | nb03 German sandhi narrative inverted (claimed standard inserts before *Ei*; actually minimal = standard, careful lifts the function-word exemption) | nb03 regenerates the level ladder live from a run (off / minimal = standard / careful measured); narrative aligned with the observed behavior |
| F03 | nb01 claimed "consonants at ρ ≥ 1.0" — contradicted by the glides /w j ɥ/ and /h/ whose targets sit inside the circle | nb01 rewritten with the three-region table (vowels / glides+h / closures) and a dedicated exercise on /w/, /j/ |
| F04 | published-vs-implementation distinctions untaught (periphery ρ, consonant crown 1.2 vs 1.45, VLAM-type parameters vs VTL) | nb01 "published model vs shipped engine" table; nb06 honest linear/arc/protected corridor experiment |
| F05 | ROADMAP described `covtl-lambda` wrongly ("blocked on public release"; mechanism described as assimilation toward the vocalic context — in fact C1→C2 in tautosyllabic clusters); name collision with Feldman's λ untreated | notebook 10 gated and never equated with a motor-control model; nb06 §4 documents the patch, its real mechanism and the naming caveat |
| F06 | nb01 exercise 2 self-contradictory ("the engine table has no /ø/ — SAMPA `2` is there — check it!") | reformulated: the table has /ø/ (`2`) but no rounded schwa; exercise asks where a rounded schwa would sit |
| F07 | nb01 glossed low ρ as "shorter tract constriction radius" — physiologically wrong (ρ is the normalized radius of the vowel space) | gloss removed; ρ described as a model coordinate (aperture-like), measured on the plan |
| F08 | nb01 cited alveolar selectors without `JA` (the planner commands jaw too: d/n/l → ['JA', …]) | corrected; selectors now printed live from `projection.py` including JA |
| F09 | nb01 listed "the two derived keys g_vel and g_pal" — there are three (`z_front`, ρ 1.00→0.90 before high vowels) | `z_front` included; contextual overrides read live from `projection.get_consonant_target` |
| F10 | nb01 cited Öhman only via the 1967 numerical paper; the S-curves come from the 1966 spectrographic measurements | both cited: Öhman 1966 (JASA 39, measurements) and 1967 (JASA 41(2), model) |
| F11 | README missed the JEP-TALN 2024 reference (n°3 of the canonical corpus, cited by `syltraj.py`) | added to the README citation list and to every notebook's reference block |
| F12 | display-vs-motor distinction untaught (`.polar` figures are a K=30/10 display reconstruction; the motor drives quasi-straight SYL_K=1000 arcs) | nb02 §2 measures and contrasts both; the trap is tagged `[CODE: display vs motor]` throughout |
| F13 | `CONSTANTS INCONSISTENCY` banner on a fresh PyPI install (covtl 1.2.6) — false alarm | documented as benign for 1.2.4–1.2.6 in nb00; **fixed upstream in 1.2.7** (registry source aligned + CI guard) — nb00 keeps the version note |
| F14 | Python floor stated 3.9; `vocaltractlab-cython` ships wheels only for 3.10–3.14 | README/requirements corrected to 3.10+; enforced by `test_python_floor` |
| F15 | no tests, CI, numeric references or Binder | `tests/test_consistency.py` (10 tests) + `tests/data/reference_outputs.json` + `.github/workflows/notebooks.yml`; `environment.yml` for conda/Binder |
| F16 | `covtl>=1.2.3` allowed engines whose VV behavior differs from the text | pinned `covtl>=1.2.7,<1.3` (raised from `>=1.2.4` after 1.2.7 landed on PyPI) |
| F17 | nb00 used a cwd-relative `output_dir` — outputs scattered when opened outside `notebooks/` | `notebook_utils.OUT_DIR` (absolute, bootstrap-safe) used everywhere |
| F18 | runtime durations of the phase-1 notebooks: 33/16/36/71 s (fresh venv, Windows, Python 3.14) — CI-compatible | informational; the redesigned 13-notebook course runs ≈ 10 min end-to-end on one core |
| F19 | audit machine = Windows only | Linux coverage expected from CI (wheels exist for Linux/macOS); not yet measured `[UNVERIFIED]` |
| F20 | the engine's ARCHITECTURE.md was stale on the VV topic ("routing mandatory", line 176) | reported upstream; the course cites the CHANGELOG rather than that table |

## Post-audit additions taught by the course

- Engine facts verified by probes (2026-12): block arithmetic (0.28 s per
  extra VCV syllable), contextual consonant overrides (d/t → (1.20, 270°),
  cluster /g/ (1.10, −15°)), dot rule bit-identities, es/pt/it sandhi
  mechanisms, phonation column signatures, speaker layer invariants.
- Honest negatives kept in the course: linking-r **acoustically silent**;
  linear ≈ direct arc on the corridor metric (protection, not geometry, opens
  closing pairs); console cold-start race documented.

## Next phases (forecast)

- **Phase C1 — robustness**: re-validate on each engine release; regenerate
  `tests/data/reference_outputs.json` when the pin must move (never silently).
- **Phase C2 — Binder**: `environment.yml` is in place; bind the repo to
  mybinder once the wheel matrix covers the Binder Python.
- **Phase C3 — USC-TIMIT**: the sketch of notebook 09 §5 (MRI→speaker files
  is an open engineering problem).
- **Phase C4 — optional gated λ notebook** only if `covtl-lambda` ships on
  PyPI with a stable contract.
