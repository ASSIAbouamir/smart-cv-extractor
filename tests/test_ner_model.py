import pytest

pytest.importorskip("spacy")

from evaluate_ner import evaluate  # noqa: E402


def test_bundled_model_keeps_its_validation_score():
    count, scores = evaluate()
    assert count == 4
    assert scores["ents_f"] == pytest.approx(0.939, abs=0.01)
