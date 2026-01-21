import json
import random
import time
import paho.mqtt.client as mqtt

# =========================
# CONFIGURATION
# =========================
MQTT_BROKER = "localhost"  # Mosquitto local
MQTT_PORT = 1884        # ou 1884 si tu changes le port
MQTT_TOPIC = "aircraft/engine/sensors"

# =========================
# SIMULATION ENGINE
# =========================
engine_health = 100.0
degradation_rate = 0.15

# =========================
# MQTT CLIENT
# =========================
client = mqtt.Client()
client.connect(MQTT_BROKER, MQTT_PORT, 60)
print("MQTT connected!")

# =========================
# LOOP
# =========================
while True:
    engine_health -= degradation_rate
    engine_health = max(engine_health, 0)

    temperature = 600 + (100 - engine_health)*2 + random.uniform(-5,5)
    vibration = 2.5 + (100 - engine_health)*0.03 + random.uniform(0,0.2)
    rpm = 10000 - (100 - engine_health)*15
    pressure = 48 - (100 - engine_health)*0.05

    payload = {
        "temperature": round(temperature,2),
        "vibration": round(vibration,2),
        "rpm": int(rpm),
        "pressure": round(pressure,2),
        "health": round(engine_health,2)
    }

    client.publish(MQTT_TOPIC, json.dumps(payload))
    print("Published:", payload)
    time.sleep(3)  # envoie toutes les 3 secondes
