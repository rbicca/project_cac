import time
import json
from datetime import datetime
import pandas as pd
import paho.mqtt.client as mqtt
import ssl

# ==== CONFIG MQTT (broker em nuvem) ====
MQTT_BROKER = "f10884adbd964a17a1aedbed6eeabc0d.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_TOPIC = "cgm/patient_076/glucose"
PUBLISH_INTERVAL_SEC = 2  
MQTT_USER = "grupoUnisinos" 
MQTT_PASSWORD = "iOT2025!" 

# ==== CARREGA DATASET CGM ====
CSV_PATH = "dados/g5_Patient_76_9.csv"  
df = pd.read_csv(CSV_PATH)

# Limpa nomes das colunas
df.columns = [c.strip() for c in df.columns]

# Garante ordenação temporal
df["DeviceDtTm"] = pd.to_datetime(df["DeviceDtTm"])
df = df.sort_values("DeviceDtTm").reset_index(drop=True)

# ==== CONFIGURA MQTT ====
client = mqtt.Client(client_id="cgm_patient_076", protocol=mqtt.MQTTv311)
client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
client.tls_set(tls_version=ssl.PROTOCOL_TLS)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Conectado com sucesso!")
    else:
        print(f"Falha na conexão. Código de retorno: {rc}")

client.on_connect = on_connect

print("Conectando ao broker MQTT...")
client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

client.loop_start()
print("Iniciando envio de dados CGM...")

try:
    for _, row in df.iterrows():
        payload = {
            "patient_id": "patient_076",
            "timestamp": row["DeviceDtTm"].isoformat(),
            "glucose": float(row["Glucose"])
        }

        client.publish(MQTT_TOPIC, json.dumps(payload), qos=0)
        print("➡️  Enviado CGM:", payload)

        time.sleep(PUBLISH_INTERVAL_SEC)

except KeyboardInterrupt:
    print("Simulação interrompida pelo usuário.")

finally:
    client.loop_stop()
    client.disconnect()
    print("Cliente MQTT (CGM) desconectado.")
