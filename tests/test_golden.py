"""Golden-file + conformance tests on the committed demo scorecard.

These harden the demo path: the numbers the pitch shows cannot silently drift,
the hard rules cannot silently break, and the honesty labels cannot fall off.
Run: pytest -q   (after `agnospeech reproduce` has written the scorecard).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCORECARD = ROOT / "web" / "public" / "scorecard.json"


@pytest.fixture(scope="module")
def card() -> dict:
    if not SCORECARD.exists():
        pytest.skip("scorecard.json not generated yet; run `agnospeech reproduce`")
    return json.loads(SCORECARD.read_text(encoding="utf-8"))


# --- the demo arc numbers -------------------------------------------------

def test_no_op_baseline_is_zero(card):
    assert card["levels"]["L0"]["to_honest"] == 0.0
    assert card["levels"]["L0"]["to_optimistic"] == 0.0


def test_utility_stays_stable(card):
    f1 = [card["levels"][c]["macro_f1"] for c in card["level_order"]]
    raw = card["baselines"]["f1_raw"]
    # HSD macro-F1 never collapses below a floor of the raw value.
    assert min(f1) >= raw - 0.1


def test_privacy_drops_under_protection(card):
    raw_acc = card["baselines"]["privacy_original_acc"]
    l2_acc = card["levels"]["L2"]["attack_acc_honest"]
    # the strongest attacker loses a clear margin at L2
    assert l2_acc <= raw_acc - 0.1


def test_recommended_level_beats_no_op(card):
    rec = card["dominance"]["recommended_level"]
    assert card["levels"][rec]["to_honest"] > 0.2
    assert card["dominance"]["win_prob"]["no_op"] >= 0.9


def test_honesty_toggle_lowers_to(card):
    # optimistic >= honest at every protected level (flipping to honest can
    # only cost TO, never flatter us).
    for c in ["L1", "L2", "L3"]:
        assert card["levels"][c]["to_optimistic"] >= card["levels"][c]["to_honest"] - 1e-9


def test_degenerate_optimum_is_refused(card):
    cur = card["curve"]
    assert cur["degenerate_optimum_is_refused"] is True
    # the refused global max really is the highest TO on the curve...
    assert cur["global_max_to"]["to"] >= cur["recommended"]["to"]
    # ...and it is infeasible (breaks a floor), while the recommended point passes
    assert cur["global_max_to"]["feasible"] is False
    assert cur["recommended"]["feasible"] is True


# --- wow 1: the counterspeech trap ---------------------------------------

def test_counterspeech_trap_caught(card):
    cs = card["demo_posts"]["counterspeech"]
    l2 = next(j for j in cs["journey"] if j["level"] == "L2")
    assert l2["harm"]["issue"] == "meaning_distortion"
    assert l2["harm"]["preserved"] is False
    # routing tightens back to a safe level, never escalates past the flip
    assert cs["resolved_level"] in ("L0", "L1")


def test_doxing_detector_keeps_firing(card):
    dox = card["demo_posts"]["doxing"]
    for j in dox["journey"]:
        assert j["harm"]["preserved"] is True
    assert dox["journey"][0]["hsd_hate_proba"] >= 0.6  # fires on raw


# --- hard-rule conformance (S3 lean) -------------------------------------

def test_no_raw_identifier_survives_privatization(card):
    dox = card["demo_posts"]["doxing"]
    raw = dox["original_text"]
    leaked = [tok for tok in ("@maple_n0va", "m.nova@glenfield-lib.example",
                              "555-019-2245") if tok in raw]
    assert leaked, "fixture should contain identifiers to test removal"
    for j in dox["journey"]:
        if j["level"] == "L0":
            continue
        for tok in leaked:
            assert tok not in j["text"], f"{tok} survived into {j['level']}"


def test_l3_is_never_called_differentially_private(card):
    import re

    blob = json.dumps(card).lower()
    # The phrase may appear only inside an explicit negation ("never
    # differentially private"); it must never be an affirmative claim.
    for m in re.finditer(r"(\w+)\s+differentially private", blob):
        assert m.group(1) == "never", f"affirmative DP claim: ...{m.group(0)}..."
    assert "dp-grounded" in blob or "dp grounded" in blob


def test_honesty_register_and_hard_rules_present(card):
    assert len(card["honesty_register"]) >= 5
    assert len(card["hard_rules"]) >= 5
    assert card["generated"]["zero_inference_at_demo_time"] is True
