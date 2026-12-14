"""notebook_utils — shared helpers for the COVTL Jupyter notebooks.

This module keeps the notebooks short: they call these helpers instead of
repeating plotting, synthesis and measurement boilerplate. It imports the
COVTL engine (``vtl_synth``) but never duplicates it.

Conventions shared with the COVTL ecosystem:
- the **vocalic branch** is drawn in red, the **consonantal branch** in blue
  (same convention as the engine's dual-panel polar video and covtl-console);
- the polar plane is (rho, theta): rho = distance to the center,
  theta = polar angle (radians, 0 at the right, counterclockwise).

Set the repository layout expectation: this file lives in ``notebooks/``.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import math
import pathlib
import warnings

import numpy as np

# ---------------------------------------------------------------------------
# Repository bootstrap: make `notebook_utils` importable from any cwd
# ---------------------------------------------------------------------------


def find_repo_root() -> pathlib.Path:
    """Walk upwards from the cwd until the repository root is found.

    The root is the directory that contains ``notebooks/``. Returns the cwd
    as a fallback so the function never raises.
    """
    here = pathlib.Path.cwd().resolve()
    for cand in (here, *here.parents):
        if (cand / "notebooks").is_dir():
            return cand
    return here


REPO_ROOT = find_repo_root()
NOTEBOOK_DIR = REPO_ROOT / "notebooks"

# Synthesis outputs land in notebooks/out/ (git-ignored: regenerable media).
OUT_DIR = NOTEBOOK_DIR / "out"


def ensure_out_dir() -> pathlib.Path:
    """Create (once) and return the default output directory."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUT_DIR


# ---------------------------------------------------------------------------
# COVTL display conventions (match the engine's polar video & console)
# ---------------------------------------------------------------------------

VOCALIC_COLOR = "#d62728"      # red  — vocalic branch / vowel targets
CONSONANT_COLOR = "#1f77b4"    # blue — consonantal branch / consonant targets
SCHWA_COLOR = "#7f7f7f"        # gray — the central vowel target (@ only)
START_COLOR = "#2ca02c"        # green — trajectory start
END_COLOR = "#d62728"          # red — trajectory end
PLATEAU_COLOR = "#d62728"      # plateau band fill (alpha)
CLUSTER_COLOR = "#1f77b4"      # cluster band fill (alpha)
PAUSE_COLOR = "#bbbbbb"        # pause band fill
SYNTHETIC_COLOR = "#ff7f0e"    # orange — synthetic anchors (onset / word-end weights)

STEP_MS = 10.0                 # one planner step = 10 ms (engine gesture rate 100 Hz)


# ---------------------------------------------------------------------------
# Synthesis wrapper: the engine is imported, never duplicated
# ---------------------------------------------------------------------------


@contextlib.contextmanager
def quiet():
    """Silence the engine's stdout banner (speaker registry echo).

    Real errors still surface: they go to stderr, and the pipeline collects
    its own diagnostics in ``result.warnings``.
    """
    with contextlib.redirect_stdout(io.StringIO()):
        yield


def label_for(text: str) -> str:
    """Case-safe output-file label for ``text``.

    The engine derives file names from the input and keeps upper-case
    letters. On case-insensitive file systems (Windows, default macOS) the
    labels of ``be`` and ``bE`` would designate the same file and overwrite
    each other, so any label with an upper-case letter gets a short content
    hash suffix.
    """
    try:
        from vtl_synth.core.pipeline import label_of
        label = label_of(text)
    except Exception:                                  # pragma: no cover - very old engines
        label = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in text)[:40] or "output"
    if any(ch.isupper() for ch in label):
        label = f"{label}_{hashlib.sha1(text.encode('utf-8')).hexdigest()[:6]}"
    return label


def synthesize(
    text: str,
    *,
    lang: str = "en",
    sandhi: str = "off",
    sandhi_mode: str = "g2p",
    expressive: bool = False,
    tag_overrides: dict | None = None,
    speaker: str | None = None,
    t_cons_ms: float | None = None,
    t_voy_ms: float | None = None,
    polar: bool = False,
    use_g2p: bool = True,
    label: str | None = None,
    out_dir: str | pathlib.Path | None = None,
):
    """Run the COVTL pipeline and return the ``PipelineResult``.

    Audio-only by default (``video=False``) so cells stay fast; pass
    ``polar=True`` to also produce the 100 Hz ``.polar`` trajectory file,
    which the plotting helpers below consume.

    The speaker-registry banner printed by the engine is muted.

    Notes
    -----
    * ``polar=True`` re-runs the planner once more *without* the vowel-vowel
      closure probe to draw the display arcs. Use :func:`plan_phrase` when
      you need the motor's own decision record.
    * ``speaker`` only changes pitch and the orthogonal branch inside a
      running process (see notebook 07): the vowel targets stay those of the
      *installed* speaker.
    """
    from vtl_synth import Pipeline

    directory = pathlib.Path(out_dir) if out_dir is not None else ensure_out_dir()
    directory.mkdir(parents=True, exist_ok=True)
    kwargs = dict(lang=lang, sandhi=sandhi, sandhi_mode=sandhi_mode,
                  expressive=expressive, tag_overrides=tag_overrides)
    if speaker is not None:
        kwargs["speaker"] = speaker
    if t_cons_ms is not None:
        kwargs["t_cons_ms"] = t_cons_ms
    if t_voy_ms is not None:
        kwargs["t_voy_ms"] = t_voy_ms
    with quiet():
        pipe = Pipeline(**kwargs)
        result = pipe.run(
            text,
            output_dir=str(directory),
            use_g2p=use_g2p,
            video=False,      # keep cells fast; use the CLI for MP4 rendering
            polar=polar,
            label=label if label is not None else label_for(text),
        )
    return result


def play(result, caption: str | None = None):
    """Display an ``IPython.display.Audio`` player for a pipeline result."""
    from IPython.display import Audio, display

    if caption:
        dur = getattr(result, "duration_s", None)
        head = f"{caption}" + (f" — {dur:.2f} s" if dur else "")
        print(head)
    return display(Audio(filename=result.wav_path))


def load_polar(result) -> dict:
    """Read the ``.polar`` file attached to a result (adds 'time_s')."""
    from vtl_synth.video.polar_video import read_polar

    pol = read_polar(result.polar_path)
    sr = pol.get("sr", 100)
    pol["time_s"] = np.arange(pol["n_steps"]) / sr
    return pol


def load_tract(result):
    """Read the 400 Hz ``.tract`` file attached to a result.

    Returns ``(matrix, sample_rate)`` where the matrix has one column per
    VTL parameter (19 tract + 11 glottis, see ``TRACT_PARAM_NAMES``).
    """
    from vtl_synth.video.renderer import read_tract

    return read_tract(result.tract_path)


def sampa_of(text: str, lang: str = "en") -> str:
    """Fast grapheme-to-phoneme conversion (no synthesis)."""
    from vtl_synth.utils import text_to_sampa_lang

    return text_to_sampa_lang(text, lang=lang)


# ---------------------------------------------------------------------------
# Engine identity
# ---------------------------------------------------------------------------


def engine_versions(verbose: bool = True) -> dict:
    """Installed COVTL suite versions + active speaker (printed and returned).

    Version-sensitive statements in the notebooks refer to these values.
    Never raises: a missing package is reported as ``None``.
    """
    import platform
    from importlib import metadata

    import vtl_synth

    info = {"python": platform.python_version(), "vtl_synth": vtl_synth.__version__}
    for dist in ("covtl", "covtl-synth", "covtl-console", "covtl-sandhi", "vocaltractlab-cython"):
        try:
            info[dist] = metadata.version(dist)
        except metadata.PackageNotFoundError:
            info[dist] = None
    try:
        from vtl_synth.core import speaker_registry as registry

        if registry.registry_available():
            info["active_speaker"] = registry.active_name()
            info["registered_speakers"] = registry.list_speakers()
            info["constants_coherent"] = bool(registry.constants_coherent())
            info["audio_wheel_speaker"] = registry.wheel_speaker_name()
    except Exception as exc:                          # pragma: no cover - registry absent
        info["active_speaker"] = None
        info["registry_error"] = repr(exc)
    if verbose:
        print(f"Python {info['python']} | vtl_synth {info['vtl_synth']}"
              f" | covtl {info.get('covtl')} | covtl-synth {info.get('covtl-synth')}"
              f" | covtl-console {info.get('covtl-console')} | covtl-sandhi {info.get('covtl-sandhi')}")
        if info.get("active_speaker") is not None:
            print(f"active speaker: {info['active_speaker']} (registered: {', '.join(info['registered_speakers'])})"
                  f" | audio anatomy in the VTL wheel: {info['audio_wheel_speaker']}"
                  f" | constants coherent: {info['constants_coherent']}")
    return info


# ---------------------------------------------------------------------------
# Motor plan: what the syllabic planner decided (nodes, anchors, blocks)
# ---------------------------------------------------------------------------

_BLOCK_HELP = {
    "initial": "arc from the neutral point to the first anchor (leading silence)",
    "terminal": "arc back to the neutral point (closing silence)",
    "attack": "hold + amplitude ramp up",
    "decay": "hold + amplitude ramp down",
    "plateau": "vowel held at its anchor",
    "cluster": "consonant sub-arcs between two anchors",
    "background": "vowel-to-vowel arc (no consonant)",
}


def plan_phrase(sampa: str, *, lang: str = "en", t_cons_ms: float | None = None,
                t_voy_ms: float | None = None, out_dir: str | pathlib.Path | None = None) -> dict:
    """Run the motor chain for ONE phonetic phrase and return the planner's record.

    The record has three views of the same decision:

    * ``nodes``   — one polar target per phoneme, with the context-dependent
      adjustments made by the planner (cluster rules, velar place, ...);
    * ``anchors`` — the vocalic anchor points the trajectory travels between
      (vowel targets plus synthetic anchors: word onset, weighted syllable
      onset, word end) and the terminal / pause anchors;
    * ``blocks``  — the typed time blocks of the phrase, in 10 ms steps.

    Unlike ``synthesize(..., polar=True)`` this runs without the ``.polar``
    display re-run, so the vowel-vowel protection decision (``rectify_s``,
    schwa routing) is the one the synthesizer actually applied.
    """
    from vtl_synth import Pipeline
    from vtl_synth.core import syltraj

    directory = pathlib.Path(out_dir) if out_dir is not None else ensure_out_dir() / "plans"
    kwargs = {"lang": lang}
    if t_cons_ms is not None:
        kwargs["t_cons_ms"] = t_cons_ms
    if t_voy_ms is not None:
        kwargs["t_voy_ms"] = t_voy_ms
    with quiet():
        pipe = Pipeline(**kwargs)
        result = pipe.run(sampa, output_dir=str(directory), use_g2p=False,
                          video=False, polar=False, label=label_for(sampa))
    build = syltraj.get_last_build()
    if not build:
        raise RuntimeError("this engine version does not expose the planner record "
                           "(syltraj.get_last_build returned nothing)")
    nodes = [{"kind": n.kind, "key": n.key, "rho": float(n.rho), "theta": float(n.theta),
              "in_cluster": bool(n.in_cluster)} for n in build["nodes"]]
    anchors = [{"kind": a.kind, "i": int(a.i),
                "rho": None if a.pt is None else float(a.pt[0]),
                "theta": None if a.pt is None else float(a.pt[1]),
                "hold": bool(a.hold), "vowel_onset": bool(a.is_vowel_onset),
                "word_end": bool(a.is_word_end),
                "syllable_onset": bool(a.is_syl_vowel_onset)} for a in build["anchors"]]
    blocks, start = [], 0
    for b in build["block_info"]:
        rectify = getattr(b, "rectify_s", None)
        blocks.append({"kind": b.kind, "start": start, "end": start + int(b.n_steps),
                       "start_ms": start * STEP_MS, "end_ms": (start + int(b.n_steps)) * STEP_MS,
                       "n_steps": int(b.n_steps),
                       "vowel": getattr(b, "vowel_key", "") or "",
                       "consonants": list(getattr(b, "cons_keys", []) or []),
                       "rectify_s": None if rectify is None else float(rectify),
                       "routed": (getattr(b, "vowel_key", "") or "") == "@",
                       "pre": getattr(b, "pre_token", ""), "post": getattr(b, "post_token", "")})
        start += int(b.n_steps)
    return {"sampa": sampa, "lang": lang, "t_cons_ms": pipe.t_cons_ms, "t_voy_ms": pipe.t_voy_ms,
            "duration_s": result.duration_s, "wav_path": result.wav_path,
            "tract_path": result.tract_path, "nodes": nodes, "anchors": anchors, "blocks": blocks}


def show_plan(plan: dict) -> None:
    """Print the block schedule, the anchors and the nodes of a plan."""
    print(f"plan for {plan['sampa']!r} ({plan['lang']}, t_cons = {plan['t_cons_ms']:.0f} ms, "
          f"t_voy = {plan['t_voy_ms']:.0f} ms) — {plan['duration_s']:.2f} s")
    print(f"  {'steps':>9}  {'ms':>11}  {'kind':<11} detail")
    for b in plan["blocks"]:
        detail = ""
        if b["kind"] == "plateau":
            detail = f"vowel '{b['vowel']}'"
        elif b["kind"] == "cluster":
            detail = f"{'+'.join(b['consonants'])}   ({b['pre']} -> {b['post']})"
        elif b["kind"] == "background":
            if b["routed"]:
                detail = "leg routed through the schwa target"
            elif b["rectify_s"]:
                detail = f"closing arc, soft rectification s = {b['rectify_s']}"
            else:
                detail = "direct arc"
        elif b["kind"] in ("initial", "terminal", "attack", "decay"):
            detail = _BLOCK_HELP[b["kind"]]
        s, e = b["start"], b["end"]
        print(f"  {s:>4}-{e:<4}  {int(s * STEP_MS):>5}-{int(e * STEP_MS):<5}  {b['kind']:<11} {detail}")
    anchors = ", ".join(
        f"{'[terminal]' if a['kind'] == 'synth' else ('[pause]' if a['kind'] == 'pause' else self_anchor_label(a))}"
        for a in plan["anchors"])
    print(f"  anchors: {anchors}")
    nodes = ", ".join(f"{n['key']}({n['rho']:.2f}, {math.degrees(n['theta']):.0f} deg{', cluster' if n['in_cluster'] else ''})"
                      for n in plan["nodes"] if n["kind"] != "pause")
    print(f"  nodes:   {nodes}")


def self_anchor_label(a: dict) -> str:
    flags = "".join(("H" if a["hold"] else "", "o" if a["vowel_onset"] else "",
                     "w" if a["word_end"] else "", "s" if a["syllable_onset"] else ""))
    return f"({a['rho']:.2f}, {math.degrees(a['theta']):.0f} deg){flags}"


def motor_path(plan: dict) -> list[tuple[float, float, str]]:
    """Points visited by the motor, in order: (rho, theta, label).

    With the engine's curvature (K = 1000) each arc is almost a straight
    line between the points listed here, so joining them gives the motor
    path to compare with the curved *display* arcs of the ``.polar`` file.
    """
    pts = [(0.0, 0.0, "neutral")]
    nodes = plan["nodes"]
    prev = None
    for a in plan["anchors"]:
        if a["rho"] is None:
            continue
        if prev is not None:
            start = prev["i"] if prev["vowel_onset"] else prev["i"] + 1
            for idx in range(start, a["i"]):
                if 0 <= idx < len(nodes) and nodes[idx]["kind"] == "C":
                    pts.append((nodes[idx]["rho"], nodes[idx]["theta"], nodes[idx]["key"]))
        pts.append((a["rho"], a["theta"], "anchor"))
        prev = a
    pts.append((0.0, 0.0, "neutral"))
    return pts


def vv_direct_arc(pair: str, n_steps: int = 16) -> np.ndarray:
    """Motor-geometry direct arc between two vowels, as the planner would
    build it WITHOUT protection: an (n_steps, 15) block from ``arc_B`` with
    the engine's curvature constants (SYL_NU = -1, SYL_K = 1000, Pexp = 2).
    ``pair`` is a two-phoneme SAMPA string such as ``"iu"``."""
    from vtl_synth.core import syltraj
    from vtl_synth.core.constants import VOWEL_TARGETS

    a, b = VOWEL_TARGETS[pair[0]], VOWEL_TARGETS[pair[1]]
    return syltraj.arc_B(list(a), list(b), list(range(15)), n_steps,
                         [-np.pi, 0.0], 0, syltraj.SYL_NU, syltraj.SYL_K,
                         syltraj.SYL_PEXP)


def vv_closure_probe():
    """The engine's own vowel-vowel closure probe: minimum lingual
    cross-sectional area (cm2) in the central half of a (n, 15) block.
    This is exactly the function the planner consults before deciding to
    protect a vowel-to-vowel arc (threshold 0.18 cm2)."""
    from vtl_synth.core.build_phrase_tract import _make_vv_closure_probe
    return _make_vv_closure_probe()


def vv_treatment(plan: dict) -> str:
    """Human-readable treatment of the vowel-to-vowel arcs of a plan."""
    bg = [b for b in plan["blocks"] if b["kind"] == "background"]
    if not bg:
        return "no vowel-to-vowel arc in this phrase"
    if any(b["routed"] for b in bg):
        return "routed through the schwa target as two half-arcs"
    amps = [b["rectify_s"] for b in bg if b["rectify_s"]]
    if amps:
        return "direct arc with soft rectification (s = " + ", ".join(f"{s:g}" for s in amps) + ")"
    if any(b["rectify_s"] is None for b in bg):
        return "direct arc (this engine version reports no rectification field)"
    return "direct arc, no correction needed"


def plot_plan(plan: dict, ax=None, title: str | None = None):
    """Draw the motor plan in the polar plane: anchors, consonant targets, path."""
    import matplotlib.pyplot as plt
    from vtl_synth.core.constants import CONSONANT_TARGETS, VOWEL_TARGETS

    if ax is None:
        _, ax = plt.subplots(figsize=(6.5, 6.5))
    circ = plt.Circle((0, 0), 1.0, fill=False, color="#888888", lw=1.0, ls="--")
    ax.add_patch(circ)
    for key, (rho, theta) in VOWEL_TARGETS.items():
        ax.plot(rho * np.cos(theta), rho * np.sin(theta), "o", color=VOCALIC_COLOR, ms=3, alpha=0.35)

    path = motor_path(plan)
    xy = np.array([(r * np.cos(t), r * np.sin(t)) for r, t, _ in path])
    ax.plot(xy[:, 0], xy[:, 1], color="#444444", lw=1.0, ls="--", zorder=2)
    for (r, t, lab), (x, y) in zip(path, xy):
        if lab == "anchor":
            ax.plot(x, y, "o", color=VOCALIC_COLOR, ms=9, zorder=4)
        elif lab == "neutral":
            ax.plot(x, y, "s", color="#bbbbbb", ms=7, zorder=3)
        else:
            ax.plot(x, y, "x", color=CONSONANT_COLOR, ms=9, mew=2, zorder=5)
            ax.annotate(lab, (x, y), xytext=(5, -10), textcoords="offset points",
                        color=CONSONANT_COLOR, fontsize=10, fontweight="bold")
    for a in plan["anchors"]:
        if a["rho"] is None or a["kind"] == "synth":
            continue
        flags = [f for f in ("hold", "vowel_onset", "word_end", "syllable_onset") if a[f]]
        if a["hold"]:
            ax.annotate(f"{a['rho']:.2f}", (a["rho"] * np.cos(a["theta"]), a["rho"] * np.sin(a["theta"])),
                        xytext=(6, 6), textcoords="offset points", color=VOCALIC_COLOR, fontsize=9)
        if flags and not a["hold"]:
            x, y = a["rho"] * np.cos(a["theta"]), a["rho"] * np.sin(a["theta"])
            ax.plot(x, y, "o", mfc="none", mec=SYNTHETIC_COLOR, ms=13, mew=1.8, zorder=4)
            ax.annotate(f"{a['rho']:.2f}", (x, y), xytext=(-30, 8), textcoords="offset points",
                        color=SYNTHETIC_COLOR, fontsize=9)
    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.25)
    ax.set_xlabel("x = rho · cos(theta)")
    ax.set_ylabel("y = rho · sin(theta)")
    ax.set_title(title or "Motor plan: anchors (red), weighted anchors (orange rings), consonant targets (blue)")
    return ax


# ---------------------------------------------------------------------------
# Constriction: VocalTractLab's own tube state
# ---------------------------------------------------------------------------


def lingual_area_profile(tract_matrix, sr: float = 400.0, every: int = 4,
                         zone_cm: tuple = (8.0, 16.0)) -> tuple[np.ndarray, np.ndarray]:
    """Minimum cross-sectional area (cm^2) of the tongue-walled tubes, per frame.

    VocalTractLab slices the tract into 40 short tubes for every tract state
    (``tract_state_to_tube_state``); this returns, for one frame in
    ``every``, the smallest area among the tubes whose wall is the tongue
    and whose middle lies ``zone_cm`` from the lips — the same geometry the
    engine's vowel-vowel closure probe uses. A dip toward 0 means the tongue
    is closing the tract there.

    Returns ``(t_seconds, area_cm2)``; ``area`` is NaN when no tongue-walled
    tube lies in the zone.
    """
    import vocaltractlab_cython as vc

    mat = np.asarray(tract_matrix, dtype=float)[:, :19]
    frames = range(0, mat.shape[0], int(every))
    area = np.full(len(frames), np.nan)
    for k, f in enumerate(frames):
        state = vc.tract_state_to_limited_tract_state(mat[f])
        ts = vc.tract_state_to_tube_state(state, save_incisor_position=False,
                                          save_tongue_tip_side_elevation=False,
                                          save_velum_opening=False)
        length = np.asarray(ts["tube_length"], dtype=float)
        cum = np.concatenate([[0.0], np.cumsum(length)])
        middle = 0.5 * (cum[:-1] + cum[1:])
        articulator = np.asarray(ts["tube_articulator"])
        tubes = np.asarray(ts["tube_area"], dtype=float)
        inside = (articulator == 1) & (middle >= zone_cm[0]) & (middle < zone_cm[1])
        if inside.any():
            area[k] = tubes[inside].min()
    t = np.array(list(frames)) / float(sr)
    return t, area


def tract_svg(state19, out_dir: str | pathlib.Path | None = None):
    """Sagittal outline of one 19-parameter tract state, drawn by VocalTractLab (inline SVG).

    VocalTractLab draws the tract with the anatomy loaded by its wheel (the
    *audio* speaker of :func:`engine_versions`). The SVG file is written
    under ``out_dir`` (default: ``notebooks/out/svg/``).
    """
    import vocaltractlab_cython as vc
    from IPython.display import SVG

    directory = pathlib.Path(out_dir) if out_dir is not None else ensure_out_dir() / "svg"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"tract_{hashlib.sha1(np.asarray(state19, dtype=float).tobytes()).hexdigest()[:10]}.svg"
    vc.tract_state_to_svg(np.asarray(state19, dtype=float), str(path))
    return SVG(filename=str(path))


def vtl_param_table(kind: str = "tract") -> list[dict]:
    """VocalTractLab's own description of its parameters (name, description, unit, range)."""
    import vocaltractlab_cython as vc

    return vc.get_param_info(kind)


# ---------------------------------------------------------------------------
# Formants: two measurement instruments
# ---------------------------------------------------------------------------


def _read_wav(path):
    from scipy.io import wavfile

    sr, x = wavfile.read(str(path))
    x = np.asarray(x, dtype=np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if np.abs(x).max() > 1.5:
        x = x / 32768.0
    return float(sr), x


def read_wav(path):
    """Public wrapper of _read_wav: returns (sr, samples) as float in [-1, 1]."""
    return _read_wav(path)


def _levinson(r: np.ndarray, order: int) -> np.ndarray:
    """Levinson-Durbin recursion: autocorrelation -> LPC polynomial [1, a1..ap]."""
    a = np.zeros(order + 1)
    a[0] = 1.0
    err = r[0]
    for i in range(1, order + 1):
        acc = r[i] + np.dot(a[1:i], r[i - 1:0:-1])
        k = -acc / err if err > 0 else 0.0
        new = a.copy()
        new[1:i] = a[1:i] + k * a[i - 1:0:-1]
        new[i] = k
        a = new
        err *= 1.0 - k * k
        if err <= 1e-12:
            break
    return a


def _roots_to_formants(a: np.ndarray, sr: float, fmin: float, fmax: float, max_bw: float, n: int):
    roots = np.roots(a)
    roots = roots[np.imag(roots) > 0.0]
    freq = np.arctan2(np.imag(roots), np.real(roots)) * sr / (2.0 * np.pi)
    band = -np.log(np.abs(roots)) * sr / np.pi
    keep = (freq > fmin) & (freq < fmax) & (band < max_bw)
    order = np.argsort(freq[keep])
    freq, band = freq[keep][order], band[keep][order]
    F, B = np.full(n, np.nan), np.full(n, np.nan)
    m = min(len(freq), n)
    F[:m], B[:m] = freq[:m], band[:m]
    return F, B


def formant_contours(wav_path, *, fmin: float = 150.0, fmax: float = 5000.0, max_bandwidth: float = 400.0,
                     window_ms: float = 25.0, hop_ms: float = 10.0, sr_target: float = 10000.0,
                     order: int = 12, pre_emphasis: float = 0.97, energy_floor_db: float = -40.0,
                     n_formants: int = 3) -> tuple[np.ndarray, np.ndarray]:
    """Estimate F1-F3 frame by frame from a WAV file with an LPC analysis.

    Instrument 1 — *the acoustic signal*. The speech is resampled to
    10 kHz, pre-emphasized, and an all-pole (LPC) model is fitted on 25 ms
    windows every 10 ms; the lowest-frequency poles with a bandwidth below
    ``max_bandwidth`` are read as formants.

    Returns ``(t_seconds, F)`` with ``F`` of shape ``(n_frames, n_formants)``
    in Hz. Values are NaN where the frame is silent (40 dB below the loudest
    frame) or where fewer formants than requested are found.

    Caveats (measured in notebook 04 on the JD3 voice): estimates jitter by
    up to ~10 % from frame to frame, F1 can be biased by ~20 % for open
    vowels, and close formants (as in /o/) or high-pitched voices are
    unreliable. Use :func:`tract_formants` when the question is about the
    model's geometry.
    """
    from fractions import Fraction
    from scipy.signal import resample_poly

    sr, x = _read_wav(wav_path)
    ratio = Fraction(int(round(sr_target)), int(sr)).limit_denominator(2000)
    x = resample_poly(x, ratio.numerator, ratio.denominator)
    sr = sr * ratio.numerator / ratio.denominator
    x = np.append(x[0], x[1:] - pre_emphasis * x[:-1])
    win = int(round(window_ms * 1e-3 * sr))
    hop = int(round(hop_ms * 1e-3 * sr))
    n_frames = 1 + max(0, (len(x) - win) // hop)
    F = np.full((n_frames, n_formants), np.nan)
    t = np.arange(n_frames) * hop / sr + 0.5 * window_ms * 1e-3
    window = np.hamming(win)
    frames = np.lib.stride_tricks.sliding_window_view(x, win)[::hop][:n_frames]
    energy = np.einsum("ij,ij->i", frames, frames)
    threshold = energy.max() * 10.0 ** (energy_floor_db / 10.0) if energy.size else 0.0
    for k in range(n_frames):
        seg = frames[k]
        if energy[k] <= threshold or energy[k] <= 0:
            continue
        seg = window * (seg - seg.mean())
        r = np.correlate(seg, seg, mode="full")[win - 1: win + order]
        if r[0] <= 0:
            continue
        F[k] = _roots_to_formants(_levinson(r, order), sr, fmin, fmax, max_bandwidth, n_formants)[0]
    return t, F


def median_formants(wav_path, t0: float, t1: float, **kwargs) -> np.ndarray:
    """Median of :func:`formant_contours` over the window [t0, t1] seconds (NaN-aware)."""
    t, F = formant_contours(wav_path, **kwargs)
    sel = (t >= t0) & (t <= t1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmedian(F[sel], axis=0) if sel.any() else np.full(F.shape[1], np.nan)


def tract_formants(tract_matrix, sr: float = 400.0, every: int = 20, *, order: int = 12,
                   sr_model: float = 10000.0, fmin: float = 150.0, fmax: float = 5000.0,
                   max_bandwidth: float = 400.0, n_formants: int = 3):
    """Resonances of the vocal tract, from VocalTractLab's transfer function.

    Instrument 2 — *the resonator*. For one frame in ``every``,
    VocalTractLab computes the transfer function of the tract state; the
    power spectrum is resampled on a 10 kHz grid and an all-pole model is
    fitted to it, giving the pole frequencies (formants) and bandwidths of
    the tract alone — independent of the glottal source.

    Returns ``(t_seconds, F, B)`` with frequencies and bandwidths in Hz
    (shape ``(n_frames, n_formants)``, NaN where fewer poles are found).
    About 35 ms per analysed frame.
    """
    import vocaltractlab_cython as vc

    mat = np.asarray(tract_matrix, dtype=float)[:, :19]
    frames = list(range(0, mat.shape[0], int(every)))
    nfft = 4096
    grid = np.arange(nfft // 2 + 1) * (sr_model / nfft)
    F = np.full((len(frames), n_formants), np.nan)
    B = np.full((len(frames), n_formants), np.nan)
    for k, f in enumerate(frames):
        mag = np.asarray(vc.tract_state_to_transfer_function(mat[f], n_spectrum_samples=8192,
                                                             save_phase_spectrum=False)["magnitude_spectrum"],
                         dtype=float)
        freqs = np.arange(len(mag)) * (44100.0 / len(mag))
        power = np.interp(grid, freqs, mag ** 2)
        power[-1] = 0.0
        r = np.fft.irfft(power, n=nfft)[: order + 1]
        r = r + 1e-9 * r[0]
        F[k], B[k] = _roots_to_formants(_levinson(r, order), sr_model, fmin, fmax, max_bandwidth, n_formants)
    return np.array(frames) / float(sr), F, B


# ---------------------------------------------------------------------------
# Polar-plan figure (vowels red / consonants blue)
# ---------------------------------------------------------------------------


def plot_polar_plan(ax=None, show_labels: bool = True, title: str | None = None):
    """Draw the COVTL polar plan: vowel targets (red) and consonant
    targets (blue), read live from the engine's ``constants`` module."""
    import matplotlib.pyplot as plt
    from vtl_synth.core.constants import CONSONANT_TARGETS, VOWEL_TARGETS

    if ax is None:
        _, ax = plt.subplots(figsize=(6.5, 6.5))

    # unit circle = frontier of the vowel region (rho <= 1)
    circ = plt.Circle((0, 0), 1.0, fill=False, color="#888888", lw=1.2, ls="--")
    ax.add_patch(circ)

    # vowels: red dots inside the circle; the central vowel @ in gray
    for key, (rho, theta) in VOWEL_TARGETS.items():
        color = SCHWA_COLOR if key == "@" else VOCALIC_COLOR
        ax.plot(rho * np.cos(theta), rho * np.sin(theta), "o", color=color, ms=10)
        if show_labels:
            ax.annotate(key, (rho * np.cos(theta), rho * np.sin(theta)),
                        xytext=(4, 4), textcoords="offset points", color=color, fontsize=12)

    # consonants: blue crosses, mostly outside the circle (glides and h inside)
    for key, target in CONSONANT_TARGETS.items():
        rho, theta = target[0], target[1]
        ax.plot(rho * np.cos(theta), rho * np.sin(theta), "x", color=CONSONANT_COLOR, ms=9, mew=2)
        if show_labels:
            ax.annotate(key, (rho * np.cos(theta), rho * np.sin(theta)),
                        xytext=(4, -10), textcoords="offset points", color=CONSONANT_COLOR, fontsize=10)

    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.25)
    ax.set_xlabel("x = rho · cos(theta)")
    ax.set_ylabel("y = rho · sin(theta)")
    ax.set_title(title or "COVTL polar plan — vowels (red) / consonants (blue)")
    return ax


# ---------------------------------------------------------------------------
# Trajectory figures (from a .polar dict as returned by load_polar)
# ---------------------------------------------------------------------------


def plot_polar_trajectory(pol: dict, ax=None, title: str | None = None, show_labels: bool = True):
    """Plot the dissociated vocalic (red) / consonantal (blue) trajectories
    in the polar plane, with phoneme anchors."""
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots(figsize=(6.5, 6.5))

    circ = plt.Circle((0, 0), 1.0, fill=False, color="#888888", lw=1.0, ls="--")
    ax.add_patch(circ)

    traj_v = np.asarray(pol["traj_v"], dtype=float)
    traj_c = np.asarray(pol["traj_c"], dtype=float)
    ax.plot(traj_v[:, 0] * np.cos(traj_v[:, 1]), traj_v[:, 0] * np.sin(traj_v[:, 1]),
            color=VOCALIC_COLOR, lw=2, label="vocalic branch")
    ax.plot(traj_c[:, 0] * np.cos(traj_c[:, 1]), traj_c[:, 0] * np.sin(traj_c[:, 1]),
            color=CONSONANT_COLOR, lw=2, alpha=0.9, label="consonantal branch")

    # start / end markers (green / red, like covtl-console)
    for traj, color in ((traj_v, START_COLOR), (traj_c, END_COLOR)):
        x0, y0 = traj[0, 0] * np.cos(traj[0, 1]), traj[0, 0] * np.sin(traj[0, 1])
        x1, y1 = traj[-1, 0] * np.cos(traj[-1, 1]), traj[-1, 0] * np.sin(traj[-1, 1])
        ax.plot(x0, y0, "o", color=START_COLOR, ms=8)
        ax.plot(x1, y1, "s", color=END_COLOR, ms=8)

    # phoneme targets reached during the utterance
    if show_labels:
        for ph in pol.get("phonemes", []):
            x, y = ph["rho"] * np.cos(ph["theta"]), ph["rho"] * np.sin(ph["theta"])
            color = VOCALIC_COLOR if ph["category"] == "V" else CONSONANT_COLOR
            ax.plot(x, y, ".", color=color, ms=12, alpha=0.65)
            ax.annotate(ph["key"], (x, y), xytext=(5, 5), textcoords="offset points",
                        color=color, fontsize=12, fontweight="bold")

    ax.set_xlim(-1.7, 1.7)
    ax.set_ylim(-1.7, 1.7)
    ax.set_aspect("equal")
    ax.grid(True, alpha=0.25)
    ax.set_xlabel("x = rho · cos(theta)")
    ax.set_ylabel("y = rho · sin(theta)")
    ax.legend(loc="upper left", fontsize=9)
    ax.set_title(title or "Polar trajectories (.polar file, 100 Hz)")
    return ax


def plot_trajectory_timeline(pol: dict, figsize=(10.5, 4.2)):
    """Two synchronized panels: polar plane (left) and rho/theta traces
    (right) with phoneme time bands (vowels red, consonants blue)."""
    import matplotlib.pyplot as plt

    fig, (ax_polar, ax_time) = plt.subplots(1, 2, figsize=figsize, gridspec_kw={"width_ratios": [1, 1.6]})
    plot_polar_trajectory(pol, ax=ax_polar, title="Polar plane")

    t = pol["time_s"]
    traj_v = np.asarray(pol["traj_v"], dtype=float)
    traj_c = np.asarray(pol["traj_c"], dtype=float)

    for ph in pol.get("phonemes", []):
        t0, t1 = ph["t0"] / pol.get("sr", 100), ph["t1"] / pol.get("sr", 100)
        color = VOCALIC_COLOR if ph["category"] == "V" else CONSONANT_COLOR
        ax_time.axvspan(t0, t1, color=color, alpha=0.12)
        ax_time.text((t0 + t1) / 2, 1.62, ph["key"], ha="center", va="bottom",
                     color=color, fontsize=11, fontweight="bold")

    ax_time.plot(t, traj_v[:, 0], color=VOCALIC_COLOR, lw=1.8, label="rho vocalic")
    ax_time.plot(t, traj_c[:, 0], color=CONSONANT_COLOR, lw=1.8, alpha=0.9, label="rho consonantal")
    ax_time.plot(t, traj_v[:, 1] / np.pi, color=VOCALIC_COLOR, lw=1.2, ls="--", alpha=0.6, label="theta/pi vocalic")
    ax_time.plot(t, traj_c[:, 1] / np.pi, color=CONSONANT_COLOR, lw=1.2, ls=":", alpha=0.6, label="theta/pi consonantal")
    ax_time.set_xlabel("time (s)")
    ax_time.set_ylabel("rho  |  theta / pi")
    ax_time.set_ylim(-0.2, 1.75)
    ax_time.grid(True, alpha=0.25)
    ax_time.legend(fontsize=8, loc="upper right")
    ax_time.set_title("Time traces — audio is aligned with this clock")
    fig.tight_layout()
    return fig, (ax_polar, ax_time)


def plot_tract_params(tract_matrix, params=("JX", "JA", "TTX", "TTY"), sr: float = 400.0, figsize=(10.5, 6)):
    """Plot raw VocalTractLab parameter trajectories from a .tract matrix."""
    import matplotlib.pyplot as plt
    from vtl_synth import TRACT_PARAM_NAMES

    names = list(TRACT_PARAM_NAMES)
    n = len(params)
    ncol = 2
    nrow = (n + 1) // ncol
    fig, axes = plt.subplots(nrow, ncol, figsize=figsize, sharex=True)
    axes = np.atleast_1d(axes).ravel()
    t = np.arange(tract_matrix.shape[0]) / sr
    for ax, name in zip(axes, params):
        idx = names.index(name)
        ax.plot(t, tract_matrix[:, idx], color="#444444", lw=1.4)
        ax.set_title(name, fontsize=11)
        ax.grid(True, alpha=0.25)
        ax.set_ylabel("value")
    for ax in axes[n:]:
        ax.set_visible(False)
    axes[0].set_xlabel("") if nrow > 1 else None
    for ax in axes[-ncol:]:
        ax.set_xlabel("time (s)")
    fig.suptitle("VocalTractLab parameters (400 Hz .tract file)", y=1.0)
    fig.tight_layout()
    return fig, axes


def plot_spectrogram(wav_path, ax=None, fmax: float = 5000.0, overlay=None):
    """Spectrogram of a WAV file (0-fmax Hz), optionally overlaid with formant tracks.

    ``overlay`` is a tuple ``(t, F)`` as returned by :func:`formant_contours`
    or :func:`tract_formants`; columns are drawn as F1 (red), F2 (green), F3 (blue).
    """
    import matplotlib.pyplot as plt

    sr, x = _read_wav(wav_path)
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 3.8))
    ax.specgram(x, NFFT=1024, Fs=sr, noverlap=768, cmap="Greys", vmin=-110, vmax=-20)
    ax.set_ylim(0, fmax)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("frequency (Hz)")
    if overlay is not None:
        t, F = overlay
        for col, color in zip(range(F.shape[1]), ("#d62728", "#2ca02c", "#1f77b4")):
            ax.plot(t, F[:, col], ".", color=color, ms=3)
    return ax


# ---------------------------------------------------------------------------
# Small text helpers
# ---------------------------------------------------------------------------


def show_sampa_comparison(pairs, title: str | None = None):
    """Print a before/after SAMPA table. ``pairs`` = list of (text, before, after)."""
    if title:
        print(title)
    width = max(len(p[0]) for p in pairs) + 2
    print(f"{'text'.ljust(width)}{'without sandhi'.ljust(24)}{'with sandhi'}")
    print("-" * (width + 40))
    for text, before, after in pairs:
        marker = "  *" if before != after else ""
        print(f"{text.ljust(width)}{before.ljust(24)}{after}{marker}")
    print("(* = changed by the sandhi rules)")
