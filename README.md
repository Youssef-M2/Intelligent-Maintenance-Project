# ✈️ AeroHealth – Predictive Maintenance Dashboard

AeroHealth is an AI-powered predictive maintenance system for aircraft turbofan engines.  
It combines Machine Learning, IoT (MQTT), and an interactive **Streamlit** dashboard to monitor engine health in real time, detect anomalies, estimate **Remaining Useful Life (RUL)**, and trigger alerts.

---

## 🚀 Project Overview

This project aims to:

- Monitor engine sensor data in real time (temperature, vibration, RPM, pressure)  
- Detect anomalies using a trained ML model  
- Predict Remaining Useful Life (RUL) using a **Random Forest** model  
- Visualize data and predictions via a **Streamlit** dashboard  
- Send email alerts when critical conditions are detected  

This system is suitable for **predictive maintenance** in aerospace and industrial environments.

---

## 📂 Project Structure

├── Dashboard.py # Streamlit real-time monitoring dashboard

├── RUL_RandomForest.pkl # Random Forest model for RUL prediction

├── Anomaly_Model.pkl # Anomaly detection model

├── README.md # Project documentation

---

## 🧠 Machine Learning Models

### 1️⃣ Remaining Useful Life (RUL) Model
- **File:** `RUL_RandomForest.pkl`  
- **Algorithm:** Random Forest Regressor  
- **Output:** Remaining Useful Life (cycles)  
- **Input Features:** Temperature, Vibration, RPM, Pressure  

### 2️⃣ Anomaly Detection Model
- **File:** `Anomaly_Model.pkl`  
- **Output:**  
  - `-1` → Anomaly detected  
  - `1` → Normal operation  

> Models are loaded using **joblib** for efficiency.

---

## 📊 Dashboard Features

The Streamlit dashboard provides:

- 🛰️ **Real-time MQTT data ingestion**  
- 🎛️ **Sensor gauges:** Temperature, Vibration, RPM, Pressure  
- 📈 **Live trend visualization** (Plotly)  
- 🧮 **Key Performance Indicators (KPIs):**  
  - Remaining Useful Life (RUL)  
  - Anomaly status  
- 🚨 **Critical alerts for:**  
  - Detected anomalies  
  - Temperature threshold exceedance  
- 📧 **Email notifications** with cooldown protection  
- 📋 **Raw sensor data logs**

---

## 🛰️ MQTT Communication

- **Broker:** localhost  
- **Port:** 1884  
- **Topic:** `aircraft/engine/sensors`  

---

## ⚙️ Installation & Setup

1. Install dependencies:
```bash
pip install streamlit pandas plotly joblib paho-mqtt streamlit-autorefresh
```
Run an MQTT broker (example using Mosquitto):
```bash
mosquitto -p 1884
```
Launch the dashboard:
```bash
streamlit run Dashboard.py
```
## 🔐 Email Alerts Configuration

Email alerts are sent when critical conditions are detected.  

Configure the following variables in `Dashboard.py`:

- `EMAIL_SENDER`  
- `EMAIL_PASSWORD`  
- `EMAIL_RECEIVER`  

### ⚠️ Security Best Practices

- Use a **Gmail App Password**  
- Do **NOT** commit real credentials  
- Use **environment variables** in production  

---

## 🛠️ Technologies Used

- Python  
- Scikit-learn  
- Joblib  
- Streamlit  
- Plotly  
- MQTT (Paho)  
- SMTP (Email alerts)  

---

## 📌 Use Cases

- Aircraft engine predictive maintenance  
- Industrial rotating machinery monitoring  
- PHM (Prognostics & Health Management) research  
- AI + IoT real-time dashboards  
- Final Year / PFE projects  

---
## Dashboard
<img width="2140" height="1039" alt="image" src="https://github.com/user-attachments/assets/391ec023-5240-4e46-97e4-7dc8ac40a416" />

---

## 👤 Author

**Youssef Benyahia**  
🎓 Electronics & Intelligent Systems Engineer  
💡 Interests: AI, IoT, AR/VR, Predictive Maintenance  

---

## 📄 License

This project is intended for **educational and research purposes**.  
You are free to use, modify, and extend it with proper attribution.
