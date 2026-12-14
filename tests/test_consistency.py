"""Consistency tests: the engine facts the course teaches must hold on the
installed version. Run from the repository root:  pytest tests/ -v
Version-sensitive assertions print the version they observed."""
import json
import math
import os
import sys

import numpy as np
import pytest

NB_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(NB_DIR, "notebooks"))

import notebook_utils as nu  # noqa: E402
from vtl_synth.core.constants import CO_VTL, VOWEL_TARGETS  # noqa: E402
from vtl_synth.core.polar import compute_P  # noqa: E402

VERSIONS = nu.engine_versions(verbose=False)
SYNTH = VERSIONS.get("covtl-synth")


def test_python_floor():
    assert sys.version_info >= (3, 10), "the course requires Python 3.10+ (prebuilt VTL wheels)"


def test_engine_present():
    assert VERSIONS.get("covtl") is not None
    assert SYNTH is not None


def test_projection_matches_published_equation():
    """P[p] = c1 + rho*c0*cos(c2 - theta)  (arXiv:2111.00868, eq. 7)."""
    rho, theta = 0.8, math.radians(230)
    manual = np.array([c1 + rho * c0 * np.cos(c2 - theta) for (c1, c0, c2) in CO_VTL.values()])
    assert np.allclose(manual, np.asarray(compute_P(rho, theta), dtype=float))


def test_antisymmetry():
    """P(theta + pi) = 2*Omega - P(theta)."""
    rho, theta = 0.7, math.radians(60)
    p1 = np.asarray(compute_P(rho, theta), dtype=float)
    p2 = np.asarray(compute_P(rho, theta + math.pi), dtype=float)
    omega = np.array([c[0] for c in CO_VTL.values()])
    assert np.allclose(p2, 2 * omega - p1)


def test_cardinal_anchors():
    assert VOWEL_TARGETS["a"][0] == pytest.approx(1.0)
    assert math.degrees(VOWEL_TARGETS["a"][1]) == pytest.approx(180.0, abs=0.1)
    assert math.degrees(VOWEL_TARGETS["i"][1]) == pytest.approx(300.0, abs=0.1)
    assert math.degrees(VOWEL_TARGETS["u"][1]) == pytest.approx(60.0, abs=0.1)


def test_block_schedule_aba():
    plan = nu.plan_phrase("aba")
    kinds = [(b["kind"], b["n_steps"]) for b in plan["blocks"]]
    assert kinds == [("initial", 20), ("attack", 10), ("plateau", 8),
                     ("cluster", 20), ("plateau", 8), ("decay", 10), ("terminal", 20)]
    assert plan["duration_s"] == pytest.approx(0.96, abs=0.01)


def test_dot_rule_bit_identity():
    ra = nu.synthesize("ab.a", use_g2p=False)
    rb = nu.synthesize("a.ba", use_g2p=False)
    ma, _ = nu.load_tract(ra)
    mb, _ = nu.load_tract(rb)
    assert ma.shape == mb.shape and np.array_equal(ma, mb)


def test_linking_r_acoustically_silent():
    ro = nu.synthesize("far away", lang="en", sandhi="off", label="t_off")
    rs = nu.synthesize("far away", lang="en", sandhi="standard", label="t_std")
    assert ro.sampa == "faR.@.we" and rs.sampa == "fa.R@.we"
    mo, _ = nu.load_tract(ro)
    ms, _ = nu.load_tract(rs)
    assert mo.shape == ms.shape and np.array_equal(mo, ms)


def test_vv_probe_flags_closing_pairs():
    probe = nu.vv_closure_probe()
    assert probe(nu.vv_direct_arc("iu")) < 0.18
    assert probe(nu.vv_direct_arc("ai")) > 0.18


def test_reference_outputs():
    """Pinned SAMPA / durations / formant medians, measured on covtl-synth 1.2.4
    and re-verified on 1.2.7. Tolerances: SAMPA exact, durations 20 ms,
    formants 6 % (audio LPC settings are pinned in notebook_utils)."""
    ref = json.loads(open(os.path.join(NB_DIR, "tests", "data", "reference_outputs.json"),
                          encoding="utf-8").read())
    for phrase, expect in ref["phrases"].items():
        r = nu.synthesize(phrase, use_g2p=False)
        assert r.sampa == expect["sampa"], (phrase, r.sampa)
        assert r.duration_s == pytest.approx(expect["duration_s"], abs=0.02), phrase
    for phrase, expect in ref["formants"].items():
        r = nu.synthesize(phrase, use_g2p=False)
        m = nu.median_formants(r.wav_path, 0.40, 0.48)
        assert np.allclose(m, expect, rtol=0.06), (phrase, m.tolist(), expect)
