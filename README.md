# Strength Performance Intelligence System

An end-to-end machine learning platform for forecasting powerlifting performance and exploring athlete progression trends using more than four million competition records from the OpenPowerlifting database.

This project combines data engineering, machine learning, explainable AI, interactive visualization, and cloud deployment into a production-style analytics platform built with Python, XGBoost, SHAP, Streamlit, Docker, and GitHub.

---

## Live application

🔗 Streamlit application:

https://powerliftingforecasting-9ryykjvyh2eg3q4m93tcet.streamlit.app/

---

## Project overview

The goal of this project is to predict future athlete performance while providing coaches, athletes, and analysts with tools to explore historical trends and identify the factors that most strongly influence future competition results.

The platform consists of two major components:

- Forecasting and prediction engine
- Athlete analytics dashboard

---

## Features

### Performance forecasting

- Predict an athlete's future competition total
- Estimate expected performance improvements
- Generate personalized forecasts using historical competition data
- Explore feature importance and model behavior using SHAP values

### Athlete analytics

- Analyze historical performance trends
- Compare athletes across multiple competitions
- Visualize progress over time
- Explore equipment, federation, weight class, and age-related trends

### Deployment and engineering

- Interactive Streamlit interface
- Dockerized environment for reproducibility
- Optimized deployment pipeline using compressed Parquet files
- Git-based version control and cloud deployment

---

## Dataset

Source:

- OpenPowerlifting database

Dataset statistics:

| Metric | Value |
|------|------|
| Total records | 3,971,009 |
| Unique athletes | 817,588 |
| Competitions analyzed | Hundreds of thousands |
| Original dataset size | ~810 MB |
| Processed deployment dataset | ~68 MB |

---

## Machine learning workflow

### Data ingestion

- Raw OpenPowerlifting data
- Data validation and cleaning
- Missing value handling
- Feature engineering
- Feature encoding and transformation

### Modeling

Algorithms explored:

- Linear regression
- Random forest
- XGBoost

Evaluation methods:

- Cross-validation
- Error analysis
- Feature importance analysis
- SHAP explainability

### Deployment optimization

To reduce memory consumption and improve application responsiveness:

- Removed unnecessary columns
- Filtered redundant observations
- Converted string variables to categorical types
- Downcast numeric data types
- Implemented compressed Parquet storage

Memory usage was reduced substantially while preserving application functionality.

---

## Technology stack

| Category | Technologies |
|------|------|
| Programming | Python |
| Data manipulation | pandas, NumPy |
| Machine learning | scikit-learn, XGBoost |
| Visualization | Matplotlib, Plotly, SHAP |
| Application framework | Streamlit |
| Data storage | Parquet |
| Deployment | Docker, Streamlit Community Cloud |
| Version control | Git, GitHub |

---

## Repository structure

```text
powerlifting-forecasting/
│
├── Home.py
├── data/
├── models/
├── notebooks/
├── pages/
├── reports/
├── src/
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## Local installation

Clone the repository:

```bash
git clone <repository-url>
cd powerlifting-forecasting
```

Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
streamlit run Home.py
```

---

## Docker deployment

Build the image:

```bash
docker build -t powerlifting-forecasting .
```

Run the container:

```bash
docker run -p 8501:8501 powerlifting-forecasting
```

---

## Future improvements

- Time-series forecasting models
- Deep learning approaches (LSTM architectures)
- Automated retraining pipelines
- Athlete similarity clustering
- Recommendation systems
- Expanded explainability dashboards

---

## Author

**Ray Cirko**

Mechanical Engineer → Product Quality Engineer → Data Scientist

Master of Science in Data Science (in progress)

University of Colorado Boulder