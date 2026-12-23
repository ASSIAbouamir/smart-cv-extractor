# 📊 Livrables Projet NLP : Analyseur et Parser Intelligent de CV pour RH

[English version](README.md)

Ce projet regroupe un ensemble d'outils et de notebooks basés sur le Traitement du Langage Naturel (NLP) visant à automatiser l'extraction d'informations, l'évaluation et l'aide à la décision pour le recrutement de profils (Ressources Humaines - RH) à partir de CV au format PDF.

Le projet met en œuvre deux approches complémentaires :
1. **Reconnaissance d'Entités Nommées (NER)** avec **SpaCy** combinée à des heuristiques de calcul de score de correspondance (Job Matching Score) à partir des mots-clés du poste.
2. **Extraction Structurée LLM** via un grand modèle de langage local (**Gemma-3-1b-it** hébergé sur LM Studio).

---

## 📂 Structure du Projet

Le workspace s'organise de la manière suivante :

```text
├── spacy_ner_model/                       # Modèle de reconnaissance d'entités (NER) SpaCy entraîné
│   ├── config.cfg                         # Fichier de configuration du modèle SpaCy
│   ├── meta.json                          # Métadonnées du pipeline et labels NER personnalisés
│   ├── ner/                               # Poids et composants de l'extracteur NER
│   ├── tokenizer                          # Configuration du tokenizer
│   └── vocab/                             # Vocabulaire du modèle
├── cv_analyzer/                           # Application Modulaire Streamlit (Approche LLM Gemma)
│   └── cv_analyzer/
│       ├── app.py                         # Point d'entrée de l'application Streamlit
│       ├── config.py                      # Configuration des logs et affichage
│       ├── model.py                       # Initialisation et chargement du modèle Gemma (LM Studio)
│       ├── pdf_processor.py               # Extraction de texte brut avec pdfplumber
│       ├── data_handler.py                # Gestion du prompt système LLM et du parsing JSON
│       └── ui_components.py               # Formulaires candidats et rendus de l'interface graphique
├── cv_extraction.py                       # Extraction des champs du CV, sans interface
├── evaluate_ner.py                        # Mesure du modèle NER
├── app_rh_ner_matcher.py                  # Application Streamlit Tout-en-un (Approche SpaCy/NER & NLP classique)
├── 01_generate_synthetic_cvs.ipynb        # Notebook de génération de CV synthétiques & tests d'entraînement SpaCy
├── 02_train_spacy_ner.ipynb               # Notebook d'annotation de données de CV et d'entraînement NER
├── dataset_labeled_cvs.json               # Dataset labellisé au format d'export Label Studio
├── spacy_ner_model.zip                    # Archive du modèle SpaCy NER personnalisé
├── cv_analyzer_archive.zip                # Archive de l'application modulaire Gemma
└── sample_cvs_archive.rar                 # Archive contenant les fichiers/jeux de CV exemples
```

---

## 🛠️ Description des Composants et Fonctionnalités

### 1. Génération de Données Synthétiques
*   **Fichier concerné** : [01_generate_synthetic_cvs.ipynb](01_generate_synthetic_cvs.ipynb)
*   **Description** : Utilisation de la bibliothèque `reportlab` pour générer automatiquement 100 CV PDF synthétiques cohérents à travers plusieurs catégories (Tech, Finance, Marketing, Éducation, etc.).

### 2. Annotation & Entraînement NER (SpaCy)
*   **Fichiers concernés** :
    *   [02_train_spacy_ner.ipynb](02_train_spacy_ner.ipynb)
    *   [dataset_labeled_cvs.json](dataset_labeled_cvs.json)
    *   [spacy_ner_model](spacy_ner_model)
*   **Description** : Utilise l'outil `spacy_annotator` pour annoter des entités nommées et exporte les jeux de données labellisés. Un modèle SpaCy personnalisé a été entraîné (basé sur la langue française `"fr"`) pour identifier **12 types d'entités** spécifiques :
    *   `NOM` et `PRENOM` (Nom de famille, prénom)
    *   `EMAIL` et `TELEPHONE` (Données de contact)
    *   `PROFIL` (Texte de présentation générale)
    *   `EXPERIENCE` (Description de l'expérience professionnelle)
    *   `FORMATION` (Diplômes, études)
    *   `COMPETENCE` (Compétences professionnelles, hard skills)
    *   `SOFT SKILLS` (Qualités personnelles, soft skills)
    *   `LANGUE` (Langues naturelles parlées)
    *   `CENTRE D'INTERET` (Centres d'intérêt)
    *   `CERTIFICAT` (Certifications)

---

## 💻 Présentation des Applications Streamlit

Le projet intègre deux manières distinctes de traiter et de visualiser les CVs.

### Option A : Application "RH Analytics" (NLP Classique + NER + Plotly)
*   **Fichier** : [app_rh_ner_matcher.py](app_rh_ner_matcher.py)
*   **Principe** :
    *   Lit les CV PDF avec PyMuPDF (`fitz`).
    *   Combine les modèles linguistiques génériques de SpaCy (`fr_core_news_md`, `en_core_web_sm`) avec le modèle NER personnalisé entraîné.
    *   Calcule un **Score de Correspondance** : le pourcentage des mots-clés du poste présents dans le CV.
    *   Catégorise l'expérience (Junior, Intermédiaire, Senior) d'après les mots clés du CV et l'analyse de phrases.
    *   Génère des visualisations interactives d'aide au recrutement (Histogramme de répartition des scores, Diagramme des niveaux d'expérience, Top 15 des compétences détectées).
    *   Propose des boutons d'actions RH fictifs (*Planifier un entretien*, *Contacter par email*, *Rejeter*) associés à des recommandations (⭐⭐⭐ Excellent candidat, ⭐⭐ Bon candidat, etc.).
    *   Permet le téléchargement des résultats extraits au format CSV ou Excel (`xlsxwriter`).

### Option B : Application Modulaire "CV Analyzer" (LLM local Gemma)
*   **Dossier** : [cv_analyzer/cv_analyzer/](cv_analyzer/cv_analyzer)
*   **Principe** :
    *   Lit les fichiers PDF avec `pdfplumber`.
    *   Demande à l'utilisateur de renseigner manuellement dans l'interface Streamlit les données de base (Nom, Genre, Date de naissance).
    *   Envoie le contenu textuel extrait du CV à une instance **LM Studio** locale via une API REST (utilisant le modèle `gemma-3-1b-it` sur `http://localhost:1234`).
    *   Un prompt système (dans `data_handler.py`) contraint le modèle LLM à extraire de façon fiable les entités (`compétences`, `Diplôme`, `autre`, `Langues`) sous la forme d'un objet JSON strict.
    *   Présente les données de synthèse et de temps de calcul avec possibilité d'export CSV / Excel (`xlsxwriter` ou `openpyxl`).

---

## 🚀 Guide d'Installation et d'Utilisation

### Prérequis
*   Python 3.10 ou plus récent.
*   (Optionnel pour l'application LLM) [LM Studio](https://lmstudio.ai/) installé et en cours d'exécution avec le modèle `gemma-3-1b-it` chargé sur le port `1234`.

### 1. Installation des Dépendances
Dans votre terminal, installez l'ensemble des modules requis :

```bash
pip install -r requirements.txt
```

Installez également les modèles linguistiques SpaCy de base :
```bash
python -m spacy download fr_core_news_md
python -m spacy download en_core_web_sm
```

### 2. Démarrage de l'Application Option A (SpaCy / NER / Similarité)
Lancez la commande suivante à la racine :
```bash
streamlit run app_rh_ner_matcher.py
```

### 3. Démarrage de l'Application Option B (LLM Gemma local)
1. Démarrez votre serveur **LM Studio** local.
2. Téléchargez le modèle `gemma-3-1b-it` et démarrez le serveur local (port 1234) en activant les CORS.
3. Lancez l'application Streamlit :
```bash
streamlit run cv_analyzer/cv_analyzer/app.py
```
