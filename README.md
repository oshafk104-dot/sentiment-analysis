<h1 align="center">✨ SentimentAI</h1>

<p align="center">
  <strong>Understand the sentiment behind every review.</strong>
</p>

<p align="center">
  An NLP-powered movie review sentiment analysis application built with Machine Learning, FastAPI, React and TypeScript.
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"></a>
  <a href="https://scikit-learn.org/"><img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn"></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"></a>
  <a href="https://react.dev/"><img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React"></a>
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript"></a>
  <a href="https://vite.dev/"><img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite"></a>
  <a href="#-how-sentimentai-works"><img src="https://img.shields.io/badge/NLP-TF--IDF-blue?style=for-the-badge" alt="TF-IDF"></a>
</p>

<p align="center">
  <a href="#-about-the-project">About</a> •
  <a href="#-features">Features</a> •
  <a href="#-getting-started">Getting Started</a> •
  <a href="#-contributing">Contributing</a> •
  <a href="#-project-roadmap">Roadmap</a>
</p>

---

## 📌 About the Project

**SentimentAI** is a machine-learning-powered application that analyzes movie reviews and identifies their underlying sentiment.

The project uses Natural Language Processing (NLP), TF-IDF feature extraction and a Logistic Regression classifier trained on IMDb movie reviews.

The original ML pipeline learns two sentiment classes:

- Positive
- Negative

A prediction layer uses the model's positive-class probability to additionally identify reviews as Neutral when their score falls within a defined threshold.

The project has evolved from a standalone Python machine-learning pipeline into a web application with a FastAPI backend and a modern React frontend.

---

## ✨ Features

### 🤖 Machine Learning

- Text preprocessing while preserving common negations.
- Removal of conflicting-label records and exact duplicate reviews.
- TF-IDF feature extraction.
- Logistic Regression classification.
- Stratified training and testing split.
- Saved model and vectorizer using Joblib.
- Single-review and batch prediction support.
- Held-out evaluation and confusion matrix generation.

### 🖥️ Frontend

- Modern React 19 and TypeScript interface.
- Individual review analysis.
- Batch sentiment analysis.
- Visual sentiment meter.
- Prediction score and confidence display.
- Light, Dark and System themes.
- Responsive user interface.
- Browser-based analysis history using local storage.

### ⚙️ Backend

- FastAPI REST API.
- Integration with the existing ML prediction pipeline.
- Structured prediction responses.
- Separation of frontend, API and machine-learning logic.

---

## 🧠 How SentimentAI Works

The application follows this machine-learning pipeline:

```text
             Movie Review
                  |
                  v
             Text Input
                  |
                  v
           Text Preprocessing
                  |
                  v
            TF-IDF Vectorizer
                  |
                  v
          Logistic Regression
                  |
                  v
       Positive-Class Probability
                  |
                  v
         Threshold Classification
                  |
           +------+------+ 
           |      |      |
           v      v      v
        Negative Neutral Positive
                  |
                  v
          Display Prediction
```

### Understanding the Neutral classification

An important distinction: **Neutral is not a separately trained class in the current production model.**

The Logistic Regression model is trained to distinguish Positive and Negative reviews. The prediction module applies thresholds to its positive-class probability.

| Positive-class score | Prediction |
| -------------------- | ---------- |
| Below 0.40           | Negative   |
| 0.40–0.60 inclusive  | Neutral    |
| Above 0.60           | Positive   |

The `confidence` field for Neutral is a threshold-derived measure, not the probability of belonging to a separately trained Neutral class.

---

## 🛠️ Tech Stack

| Category | Technology |
| --- | --- |
| 🐍 Programming language | <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"> |
| 🤖 Machine Learning | <img src="https://img.shields.io/badge/Scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" alt="Scikit-learn"> |
| 🔤 NLP / Feature extraction | <img src="https://img.shields.io/badge/TF--IDF-1F6FEB?style=for-the-badge" alt="TF-IDF"> |
| 🎯 Classification algorithm | <img src="https://img.shields.io/badge/Logistic_Regression-8250DF?style=for-the-badge" alt="Logistic Regression"> |
| 🧮 Data processing | <img src="https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white" alt="Pandas"> |
| 💾 Model serialization | <img src="https://img.shields.io/badge/Joblib-57606A?style=for-the-badge" alt="Joblib"> |
| ⚙️ Backend | <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"> |
| 🖥️ Frontend | <img src="https://img.shields.io/badge/React_19-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" alt="React 19"> |
| 📘 Frontend language | <img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript"> |
| ⚡ Build tool | <img src="https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite"> |
| 🎨 Styling | <img src="https://img.shields.io/badge/CSS-663399?style=for-the-badge&logo=css&logoColor=white" alt="CSS"> |
| 🧪 Testing | <img src="https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white" alt="Pytest"> |
| 🔀 Version control | <img src="https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white" alt="Git"> <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"> |

---

## 📂 Project Structure

```text
sentiment-analysis/
│
├── api/                         # FastAPI application
│
├── app/                         # Streamlit application (if available)
│
├── data/                        # Local datasets (not tracked by Git)
│   ├── raw/
│   │   └── IMDB Dataset.csv     # Required for model training
│   └── processed/
│       └── test.csv             # Generated held-out dataset
│
├── docs/                        # Project documentation
│   ├── LLD.md
│   └── TESTING.md
│
├── frontend/                    # React + TypeScript application
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── lib/
│   │   ├── pages/
│   │   └── styles/
│   ├── package.json
│   └── vite.config.ts
│
├── models/                      # Saved ML artifacts
│   ├── logistic_regression.joblib
│   └── tfidf_vectorizer.joblib
│
├── reports/                     # Evaluation reports
│
├── src/                         # Machine-learning pipeline
│   ├── evaluate.py
│   ├── predict.py
│   ├── preprocess.py
│   ├── summarize_data.py
│   └── train.py
│
├── tests/                       # Automated tests
│
├── requirements.txt
└── README.md
```

---

## 🚀 Getting Started

New to the project? Follow these steps to set up SentimentAI on your computer.

### Prerequisites

Install the following before proceeding:

- [Python](https://www.python.org/downloads/)
- [Node.js and npm](https://nodejs.org/)
- [Git](https://git-scm.com/downloads/)
- [Visual Studio Code](https://code.visualstudio.com/) (recommended)

### Step 1: Clone the repository

Open your terminal:

```bash
git clone https://github.com/oshafk104-dot/sentiment-analysis.git

cd sentiment-analysis
```

### Step 2: Set up the Python environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

On macOS/Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

> [!NOTE]
> If you are using an existing checkout with missing model artifacts, you may need to train the model before running the prediction API. Training requires the IMDb CSV dataset described below.

### Step 3: Start the FastAPI backend

From the repository root:

```bash
python -m uvicorn api.main:app --reload
```

The backend runs at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Keep this terminal running.

### Step 4: Start the React frontend

Open a second terminal:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local URL printed by Vite, normally:

```text
http://localhost:5173
```

You should now have the frontend and backend running locally.

**That's it!** You can start analyzing movie reviews through the SentimentAI interface.

---

## 📊 Training the Machine Learning Model

The raw IMDb dataset is not included in this repository.

If you want to reproduce the training pipeline, provide:

```text
data/raw/IMDB Dataset.csv
```

The CSV must contain:

| Column      | Description                    |
| ----------- | ------------------------------ |
| `review`    | Movie review text              |
| `sentiment` | `positive` or `negative` label |

From the repository root, run the following commands.

### 1. Summarize the dataset

```bash
python -m src.summarize_data
```

### 2. Train the model

```bash
python -m src.train
```

This generates:

- `models/tfidf_vectorizer.joblib`
- `models/logistic_regression.joblib`
- `data/processed/test.csv`

### 3. Evaluate the model

```bash
python -m src.evaluate
```

Evaluation generates:

- `reports/evaluation_report.md`
- `reports/confusion_matrix.png`

The checked-in evaluation report records an accuracy of **90.51%**. This is a previously reported result, not a guarantee that a fresh training run will reproduce exactly the same figure.

---

## 🐍 Using the Prediction Module

You can also use the prediction module directly from Python.

```python
from src.predict import predict, predict_batch

# Analyze a single review
single_result = predict(
    "A moving film with excellent performances."
)

print(single_result)

# Analyze multiple reviews
batch_results = predict_batch([
    "A moving film with excellent performances.",
    "A dull film with terrible performances."
])

print(batch_results)
```

Each prediction returns:

| Field        | Description                                                                             |
| ------------ | --------------------------------------------------------------------------------------- |
| `sentiment`  | Positive, Negative or threshold-derived Neutral                                         |
| `score`      | Logistic Regression positive-class probability                                          |
| `confidence` | Selected-class probability for positive/negative; threshold-derived measure for neutral |

Both functions raise `ValueError` for invalid input. Batch predictions preserve the order of the input reviews.

> [!IMPORTANT]
> The saved model and vectorizer must exist before importing `src.predict`, because the module loads the artifacts at import time.

---

## 🧪 Testing

We use Pytest for backend and ML pipeline testing.

From the repository root:

```bash
python -m pytest -q
```

To build the frontend:

```bash
cd frontend
npm run build
```

The frontend build runs TypeScript compilation and the Vite production build.

The project has previously had separate test reports from different development stages. Refer to [docs/TESTING.md](docs/TESTING.md) for the available testing documentation rather than treating historical test counts as a single current result.

---

## 🔌 Legacy Streamlit Application

An earlier development stage included a Streamlit interface connected to `src.predict.predict()`.

The reported command was:

```bash
streamlit run app/app.py
```

However, the Streamlit source and dependency declaration are not present in the current `origin/main` checkout described by the project documentation. This is a legacy development reference, not the recommended way to run the current React + FastAPI application.

---

## 🤝 Contributing

Contributions are welcome!

Whether you're interested in machine learning, frontend development, backend engineering, testing or documentation, you can help improve SentimentAI.

We use Git branches and Pull Requests to keep development organized.

### 🆕 New contributors: Start here

If you are completely new to GitHub or this repository, follow this workflow.

**1. Fork or clone the repository**

```bash
git clone https://github.com/oshafk104-dot/sentiment-analysis.git

cd sentiment-analysis
```

**2. Get the latest code**

```bash
git fetch origin
git switch main
git pull --ff-only origin main
```

**3. Create your own feature branch**

```bash
git switch -c feature/your-feature-name
```

Examples:

```text
feature/improve-model
feature/better-ui
feature/api-validation
fix/prediction-bug
docs/update-documentation
```

**4. Make your changes**

Work on your assigned feature or improvement.

**5. Run the relevant tests**

```bash
python -m pytest -q
```

For frontend changes:

```bash
cd frontend
npm run build
```

**6. Commit your work**

```bash
git add .
git commit -m "feat: describe your changes"
```

**7. Push your branch**

```bash
git push -u origin feature/your-feature-name
```

**8. Create a Pull Request**

Open the repository on GitHub and create a Pull Request targeting:

```text
base: main
compare: feature/your-feature-name
```

Describe what you changed, why you changed it and how you tested it.

---

### 🔄 Already cloned the repository but several commits behind?

This is especially important if you cloned the project before recent Pull Requests were merged.

You do **not** need to manually download or recreate every previous PR.

Git can synchronize your local repository with the latest remote branch.

#### Case 1: Your local repository has no unfinished changes

First, check your current state:

```bash
git status
git branch --show-current
```

If you have no uncommitted changes:

```bash
git fetch origin
git switch main
git pull --ff-only origin main
```

Your local `main` is now synchronized with GitHub.

Create a fresh feature branch:

```bash
git switch -c feature/your-new-feature
```

You can now start working on the latest project version.

#### Case 2: You have local changes that are not committed

Do not discard your work.

Save it temporarily:

```bash
git stash push -u -m "Save local work before updating"
```

Update your local main:

```bash
git fetch origin
git switch main
git pull --ff-only origin main
```

Create a new branch:

```bash
git switch -c feature/your-new-feature
```

When you are ready to restore your saved changes:

```bash
git stash list
git stash pop
```

Review the resulting files carefully, especially if the same files have changed upstream.

#### Case 3: You already have commits on an older feature branch

If you have committed work that has not been merged, don't reset or delete your branch blindly.

First, preserve the branch and push it if necessary:

```bash
git status
git branch
git push -u origin your-existing-branch
```

Then synchronize `main`:

```bash
git fetch origin
git switch main
git pull --ff-only origin main
```

Create a new branch from the updated main:

```bash
git switch -c feature/your-new-feature
```

If you need your earlier commits, coordinate with the maintainers before cherry-picking or rebasing them.

> [!IMPORTANT]
> Never use `git reset --hard` or force-push simply because your local repository is behind. These operations can discard work or rewrite shared history.

### 🧹 Useful Git commands

| Command                               | Purpose                                     |
| ------------------------------------- | ------------------------------------------- |
| `git status`                          | Check working tree changes                  |
| `git branch`                          | List local branches                         |
| `git branch -a`                       | List local and remote branches              |
| `git fetch origin`                    | Retrieve latest remote references           |
| `git pull --ff-only origin main`      | Update main without creating a merge commit |
| `git log --oneline --graph --all -15` | Inspect recent Git history                  |
| `git stash list`                      | View saved local changes                    |
| `git diff`                            | Review unstaged changes                     |

---

## 🌱 Project Roadmap

The project is actively evolving.

- [x] Initial IMDb sentiment classification pipeline.
- [x] Text preprocessing and TF-IDF feature extraction.
- [x] Logistic Regression model training.
- [x] Single and batch prediction support.
- [x] FastAPI backend integration.
- [x] React frontend integration.
- [x] Batch sentiment analysis interface.
- [x] Theme system with Light, Dark and System modes.
- [x] Improved review analysis interface.
- [ ] Improve Neutral sentiment classification.
- [ ] Explore additional ML approaches and evaluation methods.
- [ ] Expand automated test coverage.
- [ ] Improve deployment and hosting.
- [ ] Explore authentication and persistent user accounts.

---

## 📚 Documentation

Additional project documentation:

- [Low-Level Design](docs/LLD.md)
- [Testing Documentation](docs/TESTING.md)

---

## 👨‍💻 Contributors

Built collaboratively through experimentation, development, testing and continuous improvement.

Contributions from developers and learners are welcome.

If you contribute to the project, feel free to add your name through a Pull Request.

---

## 📄 License

No license has currently been specified in this README. Check the repository for a `LICENSE` file before assuming permissions for reuse or redistribution.

---

## ⭐ Support the Project

If you find SentimentAI interesting, consider giving the repository a star!

Bug reports, suggestions, improvements and contributions are always appreciated.

<p align="center">
  <strong>Built with curiosity, code and machine learning. 🚀</strong>
</p>

<p align="center">
  <a href="https://github.com/oshafk104-dot/sentiment-analysis">View Repository on GitHub</a>
</p>
