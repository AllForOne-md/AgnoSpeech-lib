from __future__ import annotations

from agnospeech.holistic import HolisticConfig, transform_rows


def _rows():
    return [
        {
            "ID": f"r{i}",
            "author": str(i % 3),
            "text": text,
            "hs": str(label),
            "target": target,
            "rationale": rationale,
        }
        for i, (text, label, target, rationale) in enumerate(
            [
                ("@alpha says migrants are parasites and should leave now", 1, "migrants", "migrants parasites"),
                ("@beta says migrants are parasites and should leave now", 1, "migrants", "migrants parasites"),
                ("@gamma says migrants are parasites and should leave now", 1, "migrants", "migrants parasites"),
                ("I watched a calm documentary about migration policy", 0, "none", ""),
                ("This recipe uses apples and cinnamon in a quiet kitchen", 0, "none", ""),
                ("The local team won after a patient defensive game", 0, "none", ""),
                ("Those refugees are described as criminals in the comment", 1, "refugees", "refugees criminals"),
                ("Some people discussed citizenship paperwork politely", 0, "none", ""),
                ("The post calls refugees criminals and demands removal", 1, "refugees", "refugees criminals"),
                ("A book club talked about history without insulting anyone", 0, "none", ""),
                ("The sentence attacks migrants as parasites again", 1, "migrants", "migrants parasites"),
                ("A neutral note about weather and public transport", 0, "none", ""),
            ]
        )
    ]


def test_holistic_infers_schema_and_adds_edited_text():
    result = transform_rows(_rows(), HolisticConfig(max_preview_rows=20))

    assert result.detected["text"] == "text"
    assert result.detected["label"] == "hs"
    assert "edited_text" in result.output_csv.splitlines()[0]
    assert result.summary["method"] == "learned_evidence_risk_capsule"
    assert result.summary["n_rows"] == 12


def test_holistic_does_not_use_l3_or_hardcoded_hate_lexicon_claims():
    result = transform_rows(_rows(), HolisticConfig(max_preview_rows=5))

    claims = " ".join(result.summary["claims"]).lower()
    assert "no l3" in claims
    assert "no hardcoded hate lexicon" in claims


def test_holistic_redacts_identifiers_and_outputs_preview_rows():
    rows = _rows()
    rows[0]["text"] = "Email alex@example.com because migrants are parasites"

    result = transform_rows(rows, HolisticConfig(max_preview_rows=3))

    assert len(result.rows) == 3
    assert "alex@example.com" not in result.rows[0]["edited"]
    assert "[EMAIL]" in result.rows[0]["edited"]
