# 🌌 AstroDetect AI

### AI-Powered Astronomical Signal Analysis & Exoplanet Transit Exploration

<p align="center">
  <strong>Explore the unknown. Analyse stellar light curves. Investigate potential exoplanet signals.</strong>
</p>

<p align="center">
  <a href="https://astrodetect-ai.onrender.com/app/">🚀 Live Application</a> •
  <a href="https://astrodetect-ai.onrender.com/docs">📚 API Documentation</a> •
  <a href="https://github.com/antarahpardessi24-stack/AstroDetect-AI">💻 GitHub Repository</a>
</p>

---

## 🌠 Overview

**AstroDetect AI** is a Python-based astronomical signal analysis platform designed to process and investigate stellar light-curve data from NASA's Kepler and TESS missions.

The application enables users to upload astronomical CSV datasets, perform data-quality assessment and preprocessing, visualise stellar brightness variations, and search for periodic transit-like signals using the Box Least Squares (BLS) algorithm.

The goal is to make exploratory astronomical data analysis more accessible through an interactive web application.

## 🎯 Project Objectives

- Analyse stellar brightness variations over time.
- Process and clean astronomical light-curve datasets.
- Identify potential periodic transit-like signals.
- Visualise stellar light curves and phase-folded signals.
- Present preliminary candidate assessments and analysis metrics.
- Provide an accessible interface for exploring astronomical datasets.

## ✨ Key Features

### 1. Astronomical Data Upload
- Upload Kepler and TESS light-curve CSV files.
- Validate uploaded datasets.
- Handle missing and invalid observations.

### 2. Data Preprocessing
- Assess data quality.
- Identify invalid observations.
- Filter unusable measurements.
- Calculate statistical summaries.

### 3. Light-Curve Visualisation
- Plot stellar brightness variations over time.
- Explore normalised flux measurements.
- Visualise potential transit-like dips.

### 4. BLS Transit Detection
- Apply the Box Least Squares algorithm.
- Search for periodic transit-like signals.
- Estimate orbital period, transit duration and depth.
- Calculate BLS power and signal-to-noise metrics.

### 5. Candidate Assessment
- Perform preliminary rule-based validation checks.
- Display screening results and confidence-related metrics.
- Distinguish weak signals from more promising candidates.

### 6. Phase-Folded Visualisation
- Fold observations using the detected period.
- Visualise periodic signal patterns.
- Inspect potential transit behaviour.

## 🖥️ Live Application

Try AstroDetect AI:

**[Launch AstroDetect AI →](https://astrodetect-ai.onrender.com/app/)**

API documentation:

**[Explore FastAPI Docs →](https://astrodetect-ai.onrender.com/docs)**

The application is deployed using Render and supports access through desktop and mobile browsers.

> Note: The free hosting instance may take additional time to respond after periods of inactivity.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | FastAPI, Uvicorn |
| Data Processing | Pandas, NumPy |
| Astronomy | Astropy |
| Signal Detection | Box Least Squares (BLS) |
| Frontend | HTML, CSS, JavaScript |
| Visualisation | JavaScript-based charts |
| API | REST API |
| Deployment | Render |
| Version Control | Git, GitHub |

## ⚙️ System Architecture

```text
             USER
               |
               v
       AstroDetect Web UI
               |
               v
          FastAPI Backend
               |
               v
        CSV Data Upload
               |
               v
       Data Preprocessing
               |
               v
       Quality Assessment
               |
               v
       Light-Curve Analysis
               |
               v
        BLS Signal Search
               |
               v
      Candidate Assessment
               |
               v
     Results & Visualisations
```

## 📂 Project Structure

```text
AstroDetect-AI/
│
├── backend/
│   ├── main.py
│   ├── preprocessing.py
│   ├── bls_detection.py
│   ├── schemas.py
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
├── reports/
├── src/
├── frontend_backup/
│
├── .gitignore
└── README.md
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.10 or later
- Git
- A modern web browser

### 1. Clone the repository

```bash
git clone https://github.com/antarahpardessi24-stack/AstroDetect-AI.git
```

### 2. Navigate into the project

```bash
cd AstroDetect-AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 5. Start the application

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 6. Open the application

- Dashboard: http://127.0.0.1:8000/app/
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## 🔬 Scientific Methodology

AstroDetect AI uses the Box Least Squares (BLS) method to search for periodic transit-like signals in stellar brightness measurements.

The analysis workflow includes:

1. Light-curve data ingestion.
2. Data validation and quality filtering.
3. Flux preprocessing and normalisation.
4. Periodic signal search using BLS.
5. Estimation of transit-related parameters.
6. Preliminary candidate screening.
7. Phase-folded light-curve visualisation.

## ⚠️ Scientific Limitations

AstroDetect AI is an exploratory analysis platform, not an automated scientific confirmation system.

- A periodic dip in stellar brightness does not necessarily indicate an exoplanet.
- Eclipsing binary stars and instrumental effects can mimic transit signals.
- BLS identifies promising periodic transit-like patterns within its configured search range.
- Rule-based validation checks do not establish astrophysical confirmation.
- Independent validation and additional observations are necessary before confirming an exoplanet.

## 🔭 Future Improvements

- Machine-learning-based astronomical signal classification.
- Expanded support for additional astronomical datasets.
- Improved candidate ranking and validation.
- More advanced noise and anomaly detection.
- Model evaluation using labelled astronomical datasets.
- Enhanced interactive scientific visualisations.
- Cloud-based scalable data processing.

## 👩‍💻 Author

**Antarah Pardessi**

Data Science Student | Machine Learning & AI Enthusiast

- GitHub: [@antarahpardessi24-stack](https://github.com/antarahpardessi24-stack)
- LinkedIn: [Antarah Pardessi](https://www.linkedin.com/in/antarah-pardessi-b0bb773a6/)

---

<p align="center">
  <strong>🌌 AstroDetect AI — Exploring the Signals of Distant Worlds</strong>
</p>

<p align="center">
  Built with Python, Data Science and a curiosity for the universe.
</p>
