# 🌪️ AeroPulse — Air Quality Index (AQI) Neural Engine & Deep Learning Platform

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13+-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0+-150458?style=for-the-badge&logo=pandas&logoColor=white)](https://pandas.pydata.org/)
[![Apache Parquet](https://img.shields.io/badge/Parquet-Compressed-339933?style=for-the-badge&logo=apache&logoColor=white)](https://arrow.apache.org/)

**AeroPulse** (Atmospheric Synthesis Core) is an end-to-end Deep Learning framework and interactive visual analytics platform engineered to process multi-station spatiotemporal air quality datasets and forecast Air Quality Index (PM2.5 concentration levels) in real time.

---

## 🌟 Key Features

* **🔬 Automated Data Pipeline:** Multi-station CSV aggregation, common feature detection, and stratified sampling with high-performance **Apache Parquet** storage (Snappy compression).
* **🧠 Deep Learning Benchmarking:** Evaluates **LSTM**, **Bi-LSTM**, **1D-CNN**, and **Artificial Neural Network (ANN)** models using a custom `AQIBenchmarkManager`.
* **⚙️ Feature Engineering & Cleaning:** Grouped temporal/linear interpolation for missing sensor values, time feature extraction (Hour, Month), and custom pollution interaction terms (`Particulate_Interaction`, `Dispersal_Interaction`).
* **📊 Interactive Visual Dashboard:** High-tech Streamlit dark-mode UI powered by **Plotly** for real-time parameter manipulation, station analytics, and neural model inferences.
* **📦 Model Serialization:** Automated evaluation tracking ($R^2$, $RMSE$) and seamless model artifact saving (`.h5` neural models & `.pkl` scalers via Joblib).
* **☁️ Cloud Ready:** Pre-configured for deployment on **Streamlit Cloud**.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Raw Station CSV Data] --> B[Data Pipeline src/data_pipeline.py]
    B --> C[Stratified Sampling & Common Schema Detection]
    C --> D[Parquet Storage data/processed/aqi_processed.parquet]
    D --> E[Preprocessing Pipeline src/preprocessor.py]
    E --> F[Grouped Interpolation & Feature Interaction]
    F --> G[Benchmark Manager src/models.py]
    G --> H1[Dense ANN]
    G --> H2[1D CNN]
    G --> H3[LSTM Sequence Model]
    G --> H4[Bi-LSTM Sequence Model]
    H1 --> I[Evaluation R² & RMSE]
    H2 --> I
    H3 --> I
    H4 --> I
    I --> J[Best Model & Scaler Serialization artifacts/]
    J --> K[Streamlit Web App app.py]
```

---

## 🧠 Model Architectures & Benchmarking

AeroPulse trains and compares four distinct neural architectures to identify the optimal predictor for spatiotemporal air quality data:

| Architecture | Model Description | Key Advantage |
| :--- | :--- | :--- |
| **LSTM** | 64-unit Recurrent Layer + Dropout (0.2) + Dense (32) | Captures long-term temporal dependencies in 10-step sequence windows. |
| **Bi-LSTM** | 64-unit Bidirectional Layer + Dropout (0.2) + Dense (32) | Processes sequence context in both forward and backward temporal directions. |
| **1D-CNN** | Conv1D (64 filters, kernel=3) + MaxPooling1D + Dense (32) | Fast spatial/temporal feature extraction along sequence sliding windows. |
| **ANN** | 4-layer Deep Feedforward Network (128 -> 64 -> 32 -> 1) | High-speed tabular baseline regression on engineered features. |

---

## 🛠️ Tech Stack & Dependencies

* **Language:** Python 3.10+
* **Deep Learning Framework:** TensorFlow / Keras
* **Machine Learning:** Scikit-Learn, Joblib
* **Data Processing:** Pandas, NumPy, PyArrow (Apache Parquet)
* **Visualization:** Plotly, Matplotlib
* **Web UI Framework:** Streamlit
* **Deployment:** Streamlit Cloud / ngrok

---

## 📂 Repository Structure

```text
aqi_framework_deploy/
├── app.py                     # Streamlit Interactive Web Application
├── requirements.txt           # Python Project Dependencies
├── DEPLOY.md                  # Streamlit Cloud Deployment Guide
├── README.md                  # Project Documentation
├── src/                       # Modular Core Source Code
│   ├── config.py              # Centralized Configuration & Hyperparameters
│   ├── data_pipeline.py       # Data Ingestion & Parquet Pipeline
│   ├── preprocessor.py        # Missing Value Imputation & Feature Engineering
│   └── models.py              # Deep Learning Architectures & Benchmark Manager
├── data/                      # Dataset Storage (Git-Ignored / Local)
│   ├── raw/                   # Raw Multi-Station CSV Files
│   └── processed/             # Processed Parquet Datasets
└── artifacts/                 # Saved Neural Models (.h5) & Scalers (.pkl)
```

---

## 🚀 Getting Started

### Prerequisites

Ensure you have **Python 3.10+** and `pip` installed on your machine.

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/aqi_framework_deploy.git
cd aqi_framework_deploy
```

### 2. Create & Activate Virtual Environment

**Windows:**
```bash
python -m venv venv
.\venv\Scripts\activate
```

**Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ⚡ Execution Workflow

### Step 1: Run Data Ingestion Pipeline
Processes raw CSVs from `data/raw/` into Snappy-compressed Parquet:
```bash
python -m src.data_pipeline
```

### Step 2: Run Data Preprocessing & Feature Engineering
Applies linear interpolation, date extraction, and interaction features:
```bash
python -m src.preprocessor
```

### Step 3: Train & Benchmark Neural Networks
Trains ANN, LSTM, Bi-LSTM, and CNN models, logging metrics and saving the top model to `artifacts/`:
```bash
python -m src.models
```

### Step 4: Launch Interactive Web App
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501` to access the dashboard.

---

## ☁️ Deployment

This repository is optimized for deployment on **Streamlit Cloud**.

1. Push your code to **GitHub**.
2. Visit [share.streamlit.io](https://share.streamlit.io/) and connect your GitHub account.
3. Select your repository, set the main branch, and specify `app.py` as the main entry point.
4. Click **Deploy**!

For detailed deployment notes, check [DEPLOY.md](DEPLOY.md).

---

## 📄 License

This project is licensed under the **MIT License** — feel free to use and adapt it for academic or personal projects.

---

## 👨‍💻 Author & Acknowledgments

* **Developer:** 2nd-Year Computer Science / AI Student
* **Project Name:** AeroPulse (Atmospheric Synthesis Core)
* **Framework:** Built with TensorFlow, Streamlit, and Scikit-Learn.
