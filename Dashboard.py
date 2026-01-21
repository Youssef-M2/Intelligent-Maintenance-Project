import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import joblib
import json
import time
import paho.mqtt.client as mqtt
from datetime import datetime
from queue import Queue
import smtplib
from email.mime.text import MIMEText
from streamlit_autorefresh import st_autorefresh
import warnings

warnings.filterwarnings("ignore", category=UserWarning)

# =========================
# 1. CONFIGURATION & STYLE
# =========================
EMAIL_SENDER = "benyahiayoussef63@gmail.com"
EMAIL_PASSWORD = "kbbgokwnrdtsffrd"
EMAIL_RECEIVER = "benyahiayoussef49@gmail.com"
MQTT_BROKER = "localhost"
MQTT_PORT = 1884
MQTT_TOPIC = "aircraft/engine/sensors"
FEATURES = ["temperature", "vibration", "RPM", "pressure"]
TEMP_CRITICAL = 750
ALERT_COOLDOWN = 300 

st.set_page_config(page_title="TurboFan Engine Dashboard", layout="wide")

st.markdown("""
    <style>
    .main { background-color: #F8FAFC; }
    [data-testid="stMetricValue"] { font-size: 32px; font-weight: bold; color: #1E3A8A; }
    .stMetric { background-color: white; border: 1px solid #E2E8F0; padding: 20px; border-radius: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }
    .chart-card { background-color: white; border: 1px solid #E2E8F0; padding: 15px; border-radius: 12px; }
    div.stButton > button:first-child { width: 100%; border-radius: 8px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# =========================
# 2. LOAD MODELS
# =========================
@st.cache_resource
def load_models():
    try:
        r_model = joblib.load("RUL_RandomForest.pkl")
        a_model = joblib.load("Anomaly_Model.pkl")
        return r_model, a_model
    except:
        return None, None

rul_model, anomaly_model = load_models()

# =========================
# 3. MQTT & SESSION STATE
# =========================
if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=["time"] + FEATURES)
if "queue" not in st.session_state:
    st.session_state.queue = Queue()
if "last_alert_time" not in st.session_state:
    st.session_state.last_alert_time = 0

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        if 'rpm' in payload: payload['RPM'] = payload.pop('rpm')
        userdata.put(payload)
    except: pass

if "mqtt_client" not in st.session_state:
    client = mqtt.Client(userdata=st.session_state.queue)
    client.on_message = on_message
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.subscribe(MQTT_TOPIC)
        client.loop_start()
        st.session_state.mqtt_client = client
        st.session_state.mqtt_connected = True
    except:
        st.session_state.mqtt_connected = False

# =========================
# 4. EMAIL ALERT FUNCTION
# =========================
def send_email_alert(subject, message):
    try:
        msg = MIMEText(message)
        msg["Subject"] = subject
        msg["From"] = EMAIL_SENDER
        msg["To"] = EMAIL_RECEIVER
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=5) as server:
            server.starttls()
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.send_message(msg)
    except: pass

# =========================
# 5. DATA UPDATE LOOP
# =========================
st_autorefresh(interval=2000, key="refresh")

while not st.session_state.queue.empty():
    payload = st.session_state.queue.get()
    payload["time"] = datetime.now().strftime("%H:%M:%S")
    new_df = pd.DataFrame([payload])
    st.session_state.data = pd.concat([st.session_state.data, new_df], ignore_index=True).tail(50)

df = st.session_state.data

# =========================
# 6. DASHBOARD
# =========================
st.sidebar.title("🛡️ AeroHealth Control")
st.sidebar.write(f"**MQTT:** {'🟢 Connected' if st.session_state.get('mqtt_connected') else '🔴 Offline'}")
if st.sidebar.button("🔄 Reset Data Logs"):
    st.session_state.data = pd.DataFrame(columns=["time"] + FEATURES)
    st.rerun()
st.sidebar.caption("Predictive Maintenance Engine v3.0")

st.title("✈️ TurboFan Engine Dashboard")

if df.empty:
    st.info("🛰️ Waiting for MQTT data...")
else:
    latest = df.iloc[-1]

    # ====== PREDICTIONS ======
    try:
        X_input = df[FEATURES].tail(1)
        rul = int(rul_model.predict(X_input)[0]) if rul_model else 0
        anomaly = anomaly_model.predict(X_input)[0] if anomaly_model else 1
    except:
        rul = 0
        anomaly = 1

    is_critical = (anomaly == -1 or latest.temperature > TEMP_CRITICAL)

    # ====== ALERT ======
    if is_critical:
        st.error(f"🚨 CRITICAL ALERT! | Time: {latest.time} | Temp: {latest.temperature}°C")
        curr_t = time.time()
        if curr_t - st.session_state.last_alert_time > ALERT_COOLDOWN:
            send_email_alert("🚨 Engine Alert", f"Critical anomaly at {latest.time}\nRUL: {rul}\nTemp: {latest.temperature}°C")
            st.session_state.last_alert_time = curr_t
    else:
        st.success("✅ Engine is operating normally.")

    # ====== GAUGES ======
    st.markdown("### 🎛️ Sensor Gauges")
    g1, g2, g3, g4 = st.columns(4)

    def make_gauge(title, value, min_val, max_val, color="#1E90FF"):
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=value,
            title={"text": title},
            gauge={
                "axis": {"range": [min_val, max_val]},
                "bar": {"color": color},
                "steps": [
                    {"range": [min_val, min_val + (max_val-min_val)*0.7], "color": "#90EE90"},
                    {"range": [min_val + (max_val-min_val)*0.7, max_val], "color": "#FF6347"}
                ]
            }
        ))
        fig.update_layout(height=250)
        return fig

    g1.plotly_chart(make_gauge("Temperature (°C)", latest.temperature, 500, 900, "#EF4444"), use_container_width=True)
    g2.plotly_chart(make_gauge("Vibration (g)", latest.vibration, 0, 6, "#8B5CF6"), use_container_width=True)
    g3.plotly_chart(make_gauge("RPM", latest.RPM, 8000, 12000, "#10B981"), use_container_width=True)
    g4.plotly_chart(make_gauge("Pressure (bar)", latest.pressure, 30, 60, "#3B82F6"), use_container_width=True)

    # ====== KPI CARDS ======
    st.markdown("### 🔧 KPIs")
    k1, k2 = st.columns(2)
    k1.metric("RUL (cycles)", f"{rul}", delta="-12" if rul < 150 else "Stable")
    k2.metric("Anomaly Status", "CRITICAL" if anomaly==-1 else "Normal")

    # ====== TRENDS ======
    st.markdown("### 📊 Sensor Trends")
    tab_temp, tab_vib, tab_rpm, tab_press = st.tabs(["Temperature", "Vibration", "RPM", "Pressure"])

    def plot_sensor(df, col, color, title):
        fig = px.line(df, x="time", y=col, title=title, template="plotly_white")
        fig.update_traces(line_color=color, line_width=2)
        fig.update_layout(height=300, margin=dict(l=0,r=0,t=40,b=0))
        return fig

    with tab_temp:
        st.plotly_chart(plot_sensor(df, "temperature", "#EF4444", "Temperature Trend (°C)"), use_container_width=True)
    with tab_vib:
        st.plotly_chart(plot_sensor(df, "vibration", "#8B5CF6", "Vibration Trend (g)"), use_container_width=True)
    with tab_rpm:
        st.plotly_chart(plot_sensor(df, "RPM", "#10B981", "RPM Trend"), use_container_width=True)
    with tab_press:
        st.plotly_chart(plot_sensor(df, "pressure", "#3B82F6", "Pressure Trend (bar)"), use_container_width=True)

    # ====== RAW DATA ======
    with st.expander("📋 Maintenance Logs / Raw Data"):
        st.dataframe(df.sort_index(ascending=False), use_container_width=True)
