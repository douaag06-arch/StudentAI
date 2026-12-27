# 🦉 StudentAI – Assistant pédagogique intelligent

## 📌 Présentation

StudentAI est une application pédagogique intelligente conçue pour accompagner les étudiants dans leur apprentissage à l'aide de l'intelligence artificielle.

Elle permet d'interagir avec des supports de cours au format PDF, de poser des questions, de générer des résumés et des questionnaires interactifs, ainsi que de suivre sa progression.

L'application utilise le principe du **Retrieval-Augmented Generation (RAG)** pour fournir des réponses contextualisées à partir des documents de cours.

## ✨ Fonctionnalités principales

- **Gestion des cours PDF :** importation et extraction du contenu des documents PDF, y compris les documents numérisés grâce à l'OCR.
- **Assistant intelligent :** questions-réponses basées sur le contenu des cours.
- **Recherche documentaire :** récupération des passages pertinents à l'aide de la recherche lexicale et sémantique.
- **Résumés automatiques :** génération de résumés de cours avec l'IA.
- **Quiz interactifs :** génération de QCM, correction automatique et calcul des scores.
- **Suivi de progression :** consultation des résultats et de l'historique des tentatives.
- **Historique des conversations :** sauvegarde et récupération des échanges avec l'assistant.

## 🧠 Partie Data Science : évaluation des méthodes de recherche

StudentAI intègre une composante Data Science permettant de comparer deux approches de recherche documentaire :

1. **TF-IDF :** recherche lexicale basée sur la fréquence des termes.
2. **Embeddings :** recherche sémantique basée sur les représentations vectorielles des textes.

Les deux méthodes sont évaluées à partir des mêmes questions et du même corpus de passages.

Les métriques utilisées sont :

- Precision@K
- Recall@K
- Mean Reciprocal Rank (MRR@K)
- Temps de réponse

La pertinence des passages récupérés est annotée manuellement afin de comparer les performances des deux approches.

## 🛠️ Technologies utilisées

| Domaine | Technologies |
|---|---|
| Langage | Python |
| Interface | Streamlit |
| Intelligence artificielle | Google Gemini API |
| Architecture IA | RAG |
| Traitement du langage | TF-IDF, Sentence Transformers |
| Recherche vectorielle | pgvector |
| Base de données relationnelle | Supabase PostgreSQL |
| Historique des conversations | MongoDB |
| Traitement PDF | PyMuPDF |
| OCR | Tesseract |
| Data Science | Scikit-learn |

## 🗂️ Structure du projet

```text
StudentAI/
│
├── app.py
├── assets/
├── data/
│   ├── mongodb_client.py
│   └── supabase_client.py
│
├── src/
│   ├── database/
│   ├── pdf_processing/
│   └── rag/
│
├── tests_des_fonctions/
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation et exécution

### 1. Cloner le dépôt

```bash
git clone https://github.com/douaag06-arch/StudentAI.git
cd StudentAI
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 3. Activer l'environnement

Sous Windows :

```bash
.venv\Scripts\activate
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 5. Configurer les variables d'environnement

Créer un fichier `.env` à la racine du projet :

```env
GEMINI_API_KEY=votre_cle_gemini
SUPABASE_URL=votre_url_supabase
SUPABASE_PUBLISHABLE_KEY=votre_cle_supabase
MONGODB_URI=votre_uri_mongodb
```

### 6. Lancer l'application

```bash
streamlit run app.py
```

## 🔐 Sécurité

Les clés API, les identifiants des bases de données et les informations sensibles doivent être conservés dans le fichier `.env`, qui ne doit jamais être publié sur GitHub.

## 👩‍💻 Auteure

**Douaa Guetleni**

Étudiante en Master Sciences des Données.

GitHub : [douaag06-arch](https://github.com/douaag06-arch)

---

*StudentAI – Rendre l'apprentissage plus intelligent grâce à l'intelligence artificielle.*
