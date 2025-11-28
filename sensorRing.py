import time
import json
from datetime import datetime
import pandas as pd
import paho.mqtt.client as mqtt
import ssl
import random

# ==== CONFIG MQTT (broker em nuvem) ====
MQTT_BROKER = "f10884adbd964a17a1aedbed6eeabc0d.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_TOPIC = "ring/patient_076/physio"
PUBLISH_INTERVAL_SEC = 2
MQTT_USER = "grupoUnisinos"
MQTT_PASSWORD = "iOT2025!"

# ==== CARREGA O MESMO CSV DO CGM PARA PEGAR O TEMPO REAL ====
CSV_PATH = "dados/g5_Patient_76_9.csv"
df = pd.read_csv(CSV_PATH)

# Limpa nomes das colunas
df.columns = [c.strip() for c in df.columns]

# Garante ordenação temporal
df["DeviceDtTm"] = pd.to_datetime(df["DeviceDtTm"])
df = df.sort_values("DeviceDtTm").reset_index(drop=True)

# ==== MQTT CLIENT ====
client = mqtt.Client(client_id="ring_patient_076", protocol=mqtt.MQTTv311)
client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
client.tls_set(tls_version=ssl.PROTOCOL_TLS)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Smart Ring conectado ao broker com sucesso!")
    else:
        print(f"Erro ao conectar no broker. Código: {rc}")

client.on_connect = on_connect

print("Conectando ao broker MQTT...")
client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

client.loop_start()
print("Iniciando envio de dados da smart ring com timestamps reais do CGM...")

sleep_stages = ["awake", "light", "deep", "rem"]

try:
    for _, row in df.iterrows():

        timestamp = row["DeviceDtTm"].isoformat()

        hr = random.randint(60, 105)
        hrv = random.randint(20, 80)
        temp = round(random.uniform(36.0, 37.5), 2)
        sleep_stage = random.choice(sleep_stages)

        payload = {
            "patient_id": "patient_076",
            "timestamp": timestamp,
            "hr": hr,
            "hrv": hrv,
            "temp": temp,
            "sleep_stage": sleep_stage
        }

        client.publish(MQTT_TOPIC, json.dumps(payload), qos=0)
        print("➡️  Enviado RING:", payload)

        time.sleep(PUBLISH_INTERVAL_SEC)

except KeyboardInterrupt:
    print("Simulação interrompida pelo usuário.")
    

finally:
    client.loop_stop()
    client.disconnect()
    print("Cliente MQTT (ring) desconectado.")
