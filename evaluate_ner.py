"""Measure the bundled NER model on the validation CVs.

The split is the one used for training in `01_generate_synthetic_cvs.ipynb` (seed 42, 10 %).
The notebook mixed training examples into its score, so its figure (0.985) is not a
validation score. This script uses the validation CVs only.

    python evaluate_ner.py
"""

import json
import random
from pathlib import Path

import spacy
from spacy.tokens import Doc
from spacy.training import Example

ROOT = Path(__file__).parent


def load_documents(path: Path) -> list[Doc]:
    """Read the Label Studio export. Shorter spans win when two overlap."""
    blank = spacy.blank("fr")
    documents = []
    for task in json.loads(path.read_text(encoding="utf-8")):
        doc = blank.make_doc(task["data"]["text"])
        values = [result["value"] for result in task["annotations"][0]["result"]]
        spans, used = [], set()
        for value in sorted(values, key=lambda v: v["end"] - v["start"]):
            span = doc.char_span(value["start"], value["end"], label=value["labels"][0], alignment_mode="contract")
            if span and used.isdisjoint(range(span.start, span.end)):
                spans.append(span)
                used.update(range(span.start, span.end))
        doc.ents = spans
        documents.append(doc)
    return documents


def evaluate() -> tuple[int, dict]:
    """Return the number of validation CVs and the spaCy scores."""
    documents = load_documents(ROOT / "dataset_labeled_cvs.json")
    random.Random(42).shuffle(documents)
    validation = documents[: max(1, int(len(documents) * 0.1))]
    nlp = spacy.load(ROOT / "spacy_ner_model")
    return len(validation), nlp.evaluate([Example(nlp.make_doc(doc.text), doc) for doc in validation])


if __name__ == "__main__":
    count, scores = evaluate()
    print(f"Validation CVs: {count}")
    print(f"Precision {scores['ents_p']:.3f} | Recall {scores['ents_r']:.3f} | F1 {scores['ents_f']:.3f}")
    for label, values in sorted(scores["ents_per_type"].items()):
        print(f"  {label:18s} F1 {values['f']:.2f}")
