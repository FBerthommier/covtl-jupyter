# SCIENTIFIC CONSISTENCY — the epistemic rules of this course

This document states the rules every notebook of this course follows, so that
a reader can tell, for any sentence, *what kind of claim it is* and *where it
can be checked*.

## 1. Epistemic tags

Every strong claim carries exactly one tag:

| tag | meaning |
|---|---|
| `[PUBLICATION]` | stated in one of the five model references (README §Citation), cited with enough precision to locate it |
| `[CODE]` | behavior of the **installed** engine, verified in its source or by a runnable cell of the course |
| `[DOCUMENTATION]` | stated by a project's documentation (README, CHANGELOG, manual), **not** re-measured by the course |
| `[EXPERIMENTAL]` | measured by a cell you can run; numbers quoted are from the validation runs (covtl-synth 1.2.4 and 1.2.7, Python 3.14, Windows) |
| `[INTERPRETATION]` | a reading proposed by the course, not claimed by any source |
| `[HYPOTHESIS]` | a testable proposal — never presented as a result |
| `[UNVERIFIED]` | explicitly not checked |

Two absolute rules follow:

1. **Never turn a computational hypothesis into an experimental result.** A
   model output is `[CODE]`/`[EXPERIMENTAL]`; a claim about real speech
   requires real data (notebook 09's templates).
2. **Never present a feature as existing without having located its
   implementation.** If the course uses a helper, the helper is in
   `notebook_utils.py` or the engine — never implied.

## 2. The formal distinctions

The course maintains, everywhere, these separations:

- **COVTL ≠ VocalTractLab.** COVTL is a *planning* model (polar targets,
  coordination, syllable graphs); VocalTractLab 2.4 is the articulatory-
  acoustic *simulator* it drives. VTL is not "the model COVTL".
- **COVTL ≠ the Maeda parameter model.** The papers' coordination was
  demonstrated on Maeda-type parameters (2021/2023, JEP-TALN 2024); the
  engine adapts it to VocalTractLab's 15 COVTL parameters. Both facts are
  kept visible (notebooks 01, 04).
- **COVTL is not a biomechanical or neural control model.** No muscles,
  forces, equilibrium points or neural commands are simulated — and the
  course may **never** present COVTL as equivalent to the λ models of the
  motor-control literature (notebook 08 draws the boundary; the `covtl-lambda`
  patch's *name* is an internal lineage marker, not a theoretical claim).

## 3. Version sensitivity

- The engine evolves: every notebook prints `engine_versions()` at bootstrap.
- Version-sensitive behaviors are dated in-text: e.g. the VV protection
  strategy (routing 1.2.2–1.2.3 → probe + soft rectification 1.2.4+), the
  tongue-root trace convention (`.tract` TRX/TRY zeros → effective values,
  engine ≥ 1.2.7), the schwa target move (0.7167 → 0.580, 1.2.3).
- `requirements.txt` pins `covtl>=1.2.7,<1.3`; the course was validated on
  1.2.4 and 1.2.7. CI (`.github/workflows/notebooks.yml`) runs the consistency
  tests and executes every notebook.

## 4. Reproducibility contract

- `tests/test_consistency.py` pins the facts the course teaches: the published
  projection identity, the antisymmetry property, the block schedule, the dot
  rule bit-identities, the linking-r finding, the VV probe thresholds, and
  pinned reference outputs (`tests/data/reference_outputs.json`) — SAMPA and
  durations exact, formants within 6 %.
- A notebook never copies engine constants: it reads them live
  (`vtl_synth.core.constants`, `projection`, planner records).
- Measured numbers quoted in prose were measured with the exact cell shown;
  re-running the cell on a new version is the arbiter, and the tag says so.

## 5. Engine 1.2.7 realignment notes (2026-12-11)

- The CONSTANTS INCONSISTENCY banner on fresh installs (1.2.4–1.2.6) is
  **fixed** in 1.2.7 (registry jd3 source == shipped constants, CI guard
  added). Notebook 00 keeps a short version note for older installs.
- `build_phrase_tract` docstring corrected upstream: `t_cons`/`t_voy` are
  **steps of 10 ms**, not ms — matching what this course measured (probe
  notebooks 02/03).
- Written `.tract` files now contain the **effective** tongue-root positions
  for auto-ON speakers (jd3/s1/s2) instead of legacy zeros (new module
  `vtl_synth.core.root_auto`); auto-OFF speakers (m01/w02) keep zeros. A
  benign `root_auto` warning may appear when the wheel speaker differs from
  the registry's active speaker — informational, synthesis unaffected.
- The engine 1.2.7 CHANGELOG also documents the legacy TS3 additive path
  anomalies (parser-clock lag, labial-resolve bump under `ts_activation='legacy'`)
  — outside this course's scope, relevant to notebook 12 readers.
