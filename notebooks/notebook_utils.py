"""notebook_utils — shared helpers for the COVTL Jupyter notebooks.

This module keeps the notebooks short: they call these helpers instead of
repeating plotting and synthesis boilerplate. It imports the COVTL engine
(`vtl_synth`) but never duplicates it.

Conventions shared with the COVTL ecosystem:
- the **vocalic branch** is drawn in red, the **consonantal branch** in blue
  (same convention as the engine's dual-panel polar video and covtl-console);
- the polar plane is (rho, theta): rho = distance to the center,
  theta = polar angle (radians, 0 at the right, counterclockwise).

Set the repository layout expectation: this file lives in ``notebooks/``.
"""
from __future__ import annotations

import contextlib
import io
import pathlib
import sys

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
SCHWA_COLOR = "#7f7f7f"        # gray — reduced vowels (@, 6)
START_COLOR = "#2ca02c"        # green — trajectory start
END_COLOR = "#d62728"          # red — trajectory end
PLATEAU_COLOR = "#d62728"      # plateau band fill (alpha)
CLUSTER_COLOR = "#1f77b4"      # cluster band fill (alpha)
PAUSE_COLOR = "#bbbbbb"        # pause band fill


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


def synthesize(
    text: str,
    *,
    lang: str = "en",
    sandhi: str = "off",
    sandhi_mode: str = "g2p",
    expressive: bool = False,
    tag_overrides: dict | None = None,
    polar: bool = False,
    use_g2p: bool = True,
    label: str | None = None,
    out_dir: str | pathlib.Path | None = None,
):
    """Run the COVTL pipeline and return the ``PipelineResult``.

    Audio-only by default (``video=False``) so cells stay fast; pass
    ``polar=True`` to also produce the 100 Hz ``.polar`` trajectory file,
    which the plotting helpers below consume.

    The speaker-registry banner printed by the engine is muted; pass
    ``verbose=True`` to keep the default behavior.
    """
    from vtl_synth import Pipeline

    directory = pathlib.Path(out_dir) if out_dir is not None else ensure_out_dir()
    directory.mkdir(parents=True, exist_ok=True)
    with quiet():
        pipe = Pipeline(
            lang=lang,
            sandhi=sandhi,
            sandhi_mode=sandhi_mode,
            expressive=expressive,
            tag_overrides=tag_overrides,
        )
        result = pipe.run(
            text,
            output_dir=str(directory),
            use_g2p=use_g2p,
            video=False,      # keep cells fast; use the CLI for MP4 rendering
            polar=polar,
            label=label,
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

    # vowels: red dots inside the circle
    for key, (rho, theta) in VOWEL_TARGETS.items():
        color = SCHWA_COLOR if key in ("@", "6") else VOCALIC_COLOR
        ax.plot(rho * np.cos(theta), rho * np.sin(theta), "o", color=color, ms=10)
        if show_labels:
            ax.annotate(key, (rho * np.cos(theta), rho * np.sin(theta)),
                        xytext=(4, 4), textcoords="offset points", color=color, fontsize=12)

    # consonants: blue crosses outside (or on) the circle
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
