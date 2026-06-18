from __future__ import annotations

from agnospeech.holistic.placeholders import ReadablePlaceholderRenderer


def _render_all(text: str) -> str:
    renderer = ReadablePlaceholderRenderer()
    toks = renderer.tokenize(text)
    return renderer.render(toks, [True] * len(toks)).text


def _render_none(text: str) -> str:
    renderer = ReadablePlaceholderRenderer()
    toks = renderer.tokenize(text)
    return renderer.render(toks, [False] * len(toks)).text


def test_uses_typed_target_placeholders_without_numbering():
    edited = _render_all("John said Muslims are bad, then John blamed Christians too.")

    assert "[PERSON_1]" not in edited
    assert "[RELIGIOUS_GROUP_1]" not in edited
    assert edited.count("[PERSON]") == 2
    assert edited.count("[RELIGIOUS_GROUP]") == 2


def test_abstracts_all_community_mentions_not_only_targets():
    edited = _render_all("I am Muslim and I hate Christians.")

    assert "Muslim" not in edited
    assert "Christians" not in edited
    assert edited.count("[RELIGIOUS_GROUP]") == 2


def test_uses_category_only_placeholders():
    edited = _render_all("Muslims are bad. A Muslim is bad.")

    assert "[RELIGIOUS_GROUP_PLURAL]" not in edited
    assert "[RELIGIOUS_GROUP_PERSON]" not in edited
    assert edited.count("[RELIGIOUS_GROUP]") == 2


def test_renders_semantic_spans_even_when_ordinary_text_is_dropped():
    edited = _render_none("I honestly think John is completely wrong about Muslims.")

    assert edited == "[PERSON] [RELIGIOUS_GROUP]"


def test_replaces_handles_with_user_placeholder():
    edited = _render_all("@alpha keeps talking about Hungarians.")

    assert "@alpha" not in edited
    assert "[USER]" in edited
    assert "[NATIONALITY_GROUP]" in edited

