# 🌌 AstroDetect AI

### Astronomical Signal Analysis & Exoplanet Transit Exploration

<p align="center">

**Explore the unknown. Analyse stellar light curves. Investigate potential exoplanet signals.**

</p>

<p align="center">
  <a href="https://astrodetect-ai.onrender.com/app/"><strong>🚀 LAUNCH LIVE APPLICATION</strong></a>
</p>

---

## 🌠 Overview

**AstroDetect AI** is an interactive astronomical data analysis platform developed using Python and modern web technologies.

The platform analyses stellar light-curve observations from NASA's **Kepler and TESS missions** to investigate periodic brightness variations and identify potential exoplanet transit-like signals.

Users can upload astronomical CSV datasets, perform data-quality assessment, preprocess observations, visualise stellar brightness variations and run periodic signal searches using the **Box Least Squares (BLS)** algorithm.

The project aims to make exploratory astronomical signal analysis accessible through an interactive web application.

## 🎯 Project Objectives

- Analyse stellar brightness variations over time.
- Process and clean astronomical light-curve datasets.
- Identify potential periodic transit-like signals.
- Visualise stellar light curves and phase-folded observations.
- Calculate important transit-related parameters.
- Perform preliminary candidate screening.
- Present analytical results through an interactive dashboard.

## ✨ Key Features

### 1. Astronomical Data Upload
- Upload Kepler and TESS light-curve CSV files.
- Validate uploaded datasets.
- Support datasets containing missing or invalid observations.

### 2. Data Preprocessing
- Assess astronomical data quality.
- Identify missing and invalid measurements.
- Filter unusable observations.
- Calculate statistical summaries.
- Generate data-quality metrics.

### 3. Stellar Light-Curve Visualisation
- Visualise stellar brightness variations over time.
- Explore normalised flux measurements.
- Inspect potential transit-like dips.

### 4. Box Least Squares (BLS) Analysis
- Search for periodic transit-like signals.
- Estimate the strongest candidate orbital period.
- Calculate transit duration and depth.
- Evaluate BLS power and signal-to-noise metrics.

### 5. Preliminary Candidate Assessment
- Perform rule-based validation checks.
- Display preliminary signal assessments.
- Identify weak or potentially interesting signals.
- Present analysis metrics and screening results.

### 6. Phase-Folded Light-Curve Visualisation
- Fold observations using the detected period.
- Visualise periodic brightness patterns.
- Inspect potential transit behaviour.

## 🖥️ Application Preview

The application provides an interactive dashboard for uploading, processing and analysing astronomical observations.

**Live application:**

[🚀 Explore AstroDetect AI](https://astrodetect-ai.onrender.com/app/)

*Application screenshots will be added here.*

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Server | Uvicorn |
| Data Processing | Pandas, NumPy |
| Astronomy | Astropy |
| Signal Detection | Box Least Squares (BLS) |
| Frontend | HTML, CSS, JavaScript |
| API Architecture | REST |
| Deployment | Render |
| Version Control | Git, GitHub |

## ⚙️ System Architecture

```text
              USER
                |
                v
       ASTRODETECT WEB UI
                |
                v
         FASTAPI BACKEND
                |
                v
        CSV DATA UPLOAD
                |
                v
       DATA PREPROCESSING
                |
                v
       QUALITY ASSESSMENT
                |
                v
      LIGHT-CURVE ANALYSIS
                |
                v
       BLS SIGNAL DETECTION
                |
                v
      CANDIDATE ASSESSMENT
                |
                v
      RESULTS & VISUALISATIONS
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
│   ├── app.js
│   └── ...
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

## 🚀 Getting Started

Follow these steps to run AstroDetect AI locally.

### Prerequisites

- Python 3.11 or later
- Git
- Modern web browser

### 1. Clone the repository

```bash
git clone https://github.com/antarahpardessi24-stack/AstroDetect-AI.git
```

### 2. Navigate to the project

```bash
cd AstroDetect-AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 6. Start the backend server

```powershell
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 7. Open the application

Open the following address in your browser:

```text
http://127.0.0.1:8000/app/
```

## 🔬 Scientific Methodology

AstroDetect AI uses the **Box Least Squares (BLS)** algorithm to search for periodic transit-like patterns in stellar brightness measurements.

The analysis workflow includes:

1. Astronomical light-curve ingestion.
2. Data validation and quality filtering.
3. Flux preprocessing and normalisation.
4. Periodic signal search using BLS.
5. Estimation of transit-related parameters.
6. Preliminary rule-based candidate assessment.
7. Phase-folded light-curve visualisation.

## ⚠️ Scientific Limitations

AstroDetect AI is an exploratory astronomical analysis platform. Its results should not be interpreted as scientific confirmation of an exoplanet.

- A periodic brightness dip does not necessarily indicate an exoplanet.
- Eclipsing binary stars can produce transit-like signals.
- Instrumental effects and observational noise may affect results.
- BLS identifies the strongest periodic signal within the configured search range.
- Preliminary rule-based checks do not establish astrophysical confirmation.
- Independent validation and additional observations are necessary before confirming an exoplanet.

## 🔭 Future Development

- Machine-learning-based astronomical signal classification.
- Improved transit candidate ranking.
- Expanded support for astronomical datasets.
- Advanced noise and anomaly detection.
- Evaluation using labelled astronomical datasets.
- Enhanced interactive visualisations.
- Scalable cloud-based astronomical data processing.

## 👩‍💻 Author

**Antarah Pardessi**

Data Science Student | AI & Machine Learning Enthusiast

- GitHub: [antarahpardessi24-stack](https://github.com/antarahpardessi24-stack)
- LinkedIn: [Antarah Pardessi](https://www.linkedin.com/in/antarah-pardessi-652a24456/)

---

<p align="center">

**🌌 AstroDetect AI — Exploring the Signals of Distant Worlds**

*Built with Python, Data Science and curiosity about the universe.*

</p>
