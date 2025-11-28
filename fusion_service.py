import json
import time
from datetime import datetime, timedelta
import pandas as pd
import paho.mqtt.client as mqtt
import ssl

# ================================
# CONFIGURAÇÕES MQTT
# ================================
MQTT_BROKER = "f10884adbd964a17a1aedbed6eeabc0d.s1.eu.hivemq.cloud"
MQTT_PORT = 8883

MQTT_USER = "grupoUnisinos"
MQTT_PASSWORD = "iOT2025!"

TOPIC_CGM = "cgm/patient_076/glucose"
TOPIC_RING = "ring/patient_076/physio"
TOPIC_FUSION = "fusion/patient_076/dados"

# ================================
# CONFIG PIPELINE
# ================================
BUFFER_SIZE = 300
TIME_TOLERANCE_SEC = 180   # tolerância de sincronização (3 minutos)
EXPORT_INTERVAL = 5       # grava CSV a cada X segundos

# ================================
# BUFFERS EM MEMÓRIA
# ================================
buffers = {
    "cgm": [],
    "ring": []
}

dataset_fused = []

# ================================
# FUNÇÕES AUXILIARES
# ================================
def parse_ts(ts):
    return datetime.fromisoformat(ts)

def clean_buffer(name):
    while len(buffers[name]) > BUFFER_SIZE:
        buffers[name].pop(0)

def find_closest(ts, buffer_name):
    ts_ref = parse_ts(ts)
    best = None
    best_diff = timedelta(seconds=TIME_TOLERANCE_SEC)

    for item in buffers[buffer_name]:
        diff = abs(parse_ts(item["timestamp"]) - ts_ref)
        if diff <= best_diff:
            best = item
            best_diff = diff

    return best

def sleep_to_num(stage):
    mapping = {"awake": 0, "light": 1, "deep": 2, "rem": 3}
    return mapping.get(stage, -1)

def fuse_data(cgm, ring):
    return {
        "timestamp": cgm["timestamp"],
        "patient_id": cgm["patient_id"],
        "glucose": cgm["glucose"],
        "hr": ring["hr"],
        "hrv": ring["hrv"],
        "temp": ring["temp"],
        "sleep_stage": sleep_to_num(ring["sleep_stage"])
    }

# ================================
# CALLBACK MQTT
# ================================
def on_message(client, userdata, msg):

    payload = json.loads(msg.payload.decode())
    topic = msg.topic

    if topic == TOPIC_CGM:
        buffers["cgm"].append(payload)
        clean_buffer("cgm")
        ring = find_closest(payload["timestamp"], "ring")

        if ring:
            fused = fuse_data(payload, ring)

            # publica para o modelo de IA
            client.publish(TOPIC_FUSION, json.dumps(fused), qos=0)

            dataset_fused.append(fused)
            print("✅ FUSÃO (CGM+RING) → publicada:", fused)

    elif topic == TOPIC_RING:
        buffers["ring"].append(payload)
        clean_buffer("ring")
        cgm = find_closest(payload["timestamp"], "cgm")

        if cgm:
            fused = fuse_data(cgm, payload)

            # publica para o modelo de IA
            client.publish(TOPIC_FUSION, json.dumps(fused), qos=0)

            dataset_fused.append(fused)
            print("✅ FUSÃO (RING+CGM) → publicada:", fused)

# ================================
# EXPORTA CSV
# ================================
def export_csv():
    if not dataset_fused:
        return
    df = pd.DataFrame(dataset_fused)
    df.to_csv("dataset_multimodal_online.csv", index=False)
    print(f"Dataset salvo ({len(df)} registros)")

# ================================
# CONEXÃO MQTT
# ================================
client = mqtt.Client("fusion_service_patient_076", protocol=mqtt.MQTTv311)
client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
client.tls_set(tls_version=ssl.PROTOCOL_TLS)
client.on_message = on_message

print("🔌 Conectando ao broker MQTT...")
client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

client.subscribe(TOPIC_CGM)
client.subscribe(TOPIC_RING)

client.loop_start()
print("fusion_service iniciado. Aguardando dados...")

# ================================
# LOOP PRINCIPAL
# ================================
try:
    while True:
        export_csv()
        time.sleep(EXPORT_INTERVAL)

except KeyboardInterrupt:
    print("🛑 Encerrando serviço...")

finally:
    export_csv()
    client.loop_stop()
    client.disconnect()
    print("✅ fusion_service finalizado.")
