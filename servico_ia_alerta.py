import json
import joblib
import paho.mqtt.client as mqtt
import ssl
import numpy as np
import pandas as pd
from pathlib import Path

# CONFIGURAÇÕES MQTT
MQTT_BROKER = "f10884adbd964a17a1aedbed6eeabc0d.s1.eu.hivemq.cloud"
MQTT_PORT = 8883
MQTT_USER = "grupoUnisinos"
MQTT_PASSWORD = "iOT2025!"

TOPIC_INPUT = "fusion/patient_076/dados"
TOPIC_ALERT = "alerts/patient_076"

# LIMITES CLÍNICOS
LIM_INF = 70
LIM_SUP = 180

# ARQUIVO DE LOG
LOG_PATH = Path("predicoes_alertas.csv")

# CARREGA MODELO TREINADO
MODEL_PATH = "modelo_glicemia.pkl"
model = joblib.load(MODEL_PATH)

print("✅ Modelo carregado com sucesso.")

# AVALIA RISCO
def avaliar_risco(valor):
    if valor < LIM_INF:
        return "HIPOGLICEMIA"
    elif valor > LIM_SUP:
        return "HIPERGLICEMIA"
    else:
        return "NORMAL"

def append_log(resultado):
    # Converte em DataFrame de uma linha
    df_row = pd.DataFrame([resultado])
    # Se arquivo não existe, cria com cabeçalho
    if not LOG_PATH.exists():
        df_row.to_csv(LOG_PATH, index=False)
    else:
        df_row.to_csv(LOG_PATH, mode="a", header=False, index=False)

# CALLBACK MQTT
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("🔌 Conectado ao broker MQTT com sucesso.")
        client.subscribe(TOPIC_INPUT)
        print(f"📡 Assinado ao tópico: {TOPIC_INPUT}")
    else:
        print("❌ Erro ao conectar ao broker, código:", rc)

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())

        features = np.array([[
            data["glucose"],
            data["hr"],
            data["hrv"],
            data["temp"],
            data["sleep_stage"]
        ]])

        # Inferência
        pred = model.predict(features)[0]
        risco = avaliar_risco(pred)

        resultado = {
            "timestamp": data["timestamp"],
            "patient_id": data["patient_id"],
            "glicose_atual": round(float(data["glucose"]), 1),
            "glicose_prevista": round(float(pred), 1),
            "estado": risco
        }

        print("📊 Resultado:", resultado)

        # Log em CSV p/ dashboard
        append_log(resultado)

        # Publica alerta se necessário
        if risco != "NORMAL":
            client.publish(TOPIC_ALERT, json.dumps(resultado))
            print("🚨 ALERTA PUBLICADO!", resultado)

    except Exception as e:
        print("❌ Erro ao processar mensagem:", e)

# CONEXÃO MQTT
client = mqtt.Client("servico_ia_patient_076")
client.username_pw_set(MQTT_USER, MQTT_PASSWORD)
client.tls_set(tls_version=ssl.PROTOCOL_TLS)

client.on_connect = on_connect
client.on_message = on_message

client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)

print("🚀 Serviço de IA iniciado. Aguardando dados...")

client.loop_forever()
