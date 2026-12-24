# Smart CV Extractor

[![CI](https://github.com/ASSIAbouamir/smart-cv-extractor/actions/workflows/ci.yml/badge.svg)](https://github.com/ASSIAbouamir/smart-cv-extractor/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![spaCy](https://img.shields.io/badge/spaCy-custom%20NER-09A3D5)

Turns PDF resumes into structured data for recruiters: contact details, skills, education, languages and a match with the job keywords. Works in French and English. [Version française](README.fr.md)

- [Two approaches](#two-approaches)
- [Architecture](#architecture)
- [Quick start](#quick-start)
- [Results](#results)
- [Responsible use](#responsible-use)

## Two approaches

| | RH Analytics | CV Analyzer |
| --- | --- | --- |
| Method | Rules + spaCy + custom NER model | Local language model (Gemma) |
| Output | Fields, statistics, match score | Fields as JSON |
| Needs | Nothing else | [LM Studio](https://lmstudio.ai/) running locally |
| Start with | `app_rh_ner_matcher.py` | `cv_analyzer/cv_analyzer/app.py` |

Both run on your computer, so resumes are not sent to an outside service.

## Architecture

```mermaid
flowchart LR
    P[PDF resumes] --> T[Text extraction]
    T --> S[Section rules<br/>cv_extraction.py]
    T --> N[spaCy + custom NER<br/>12 entity types]
    S --> F[Structured profile]
    N --> F
    K[Job keywords] --> M[Match score]
    F --> D[Dashboard<br/>CSV and Excel export]
    M --> D
    T --> G[Gemma via LM Studio] --> J[JSON profile<br/>CSV and Excel export]
```

| Path | Role |
| --- | --- |
| `cv_extraction.py` | Field extraction, without interface |
| `app_rh_ner_matcher.py` | RH Analytics app |
| `cv_analyzer/` | CV Analyzer app |
| `spacy_ner_model/` | Trained NER model |
| `evaluate_ner.py` | Measures the NER model |
| `dataset_labeled_cvs.json` | 49 synthetic resumes, labelled |
| `01_generate_synthetic_cvs.ipynb` | Synthetic resumes and training of the bundled model |
| `02_train_spacy_ner.ipynb` | Second training experiment |

## Quick start

```bash
git clone https://github.com/ASSIAbouamir/smart-cv-extractor.git
cd smart-cv-extractor
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download fr_core_news_md
python -m spacy download en_core_web_sm
streamlit run app_rh_ner_matcher.py
```

For the language model version, load `gemma-3-1b-it` in LM Studio, start its local server, then run:

```bash
streamlit run cv_analyzer/cv_analyzer/app.py
```

`LM_STUDIO_URL` and `LM_STUDIO_MODEL` change the server address and the model.

## Results

Measured with `python evaluate_ner.py` on the 4 validation resumes:

| Bundled NER model | Precision | Recall | F1 |
| --- | --- | --- | --- |
| All entities | 0.934 | 0.944 | **0.939** |

Read this score with care. The resumes are synthetic and share one layout, there are only 4 of them, and they were also used to choose the best training epoch. The `CERTIFICAT` label is not recognised (F1 of 0).

The training notebook shows 0.985, but that figure mixes training examples into the score.

The second experiment (`02_train_spacy_ner.ipynb`, 362 validation resumes) reached an F1 of 0.80. Its labels came from automatic rules, and that model is not included here.

### Match score

The score is the percentage of job keywords found in the resume. It ignores case and accents, and does not recognise synonyms.

## Responsible use

- The score is a sorting aid, not a hiring decision. A person should read every resume.
- Do not use gender or date of birth, which CV Analyzer asks for, to rank candidates.
- Resumes are personal data. Get consent, and delete the files when you no longer need them.

## Limitations

- Scanned PDFs have no readable text and are skipped.
- Section detection relies on common French and English headings.
- Accuracy on real resumes has not been measured.

## Development

```bash
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
pytest
```

## Roadmap

- [ ] Measure accuracy on real, anonymised resumes
- [ ] Add OCR for scanned files
- [ ] Improve the `CERTIFICAT` label
- [ ] Match synonyms with sentence embeddings

## Author

**Assia Bouamir** · [GitHub](https://github.com/ASSIAbouamir) · [LinkedIn](https://www.linkedin.com/in/assiabouamir)

No license has been chosen yet, so all rights are reserved for now.
