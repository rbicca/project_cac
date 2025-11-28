import pandas as pd
import numpy as np
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

# =====================================
# CONFIGURAÇÕES
# =====================================
DATASET = "makeTrainData/dataset_multimodal_treino.csv"
HORIZONTE = 2
MODELO_SAIDA = "modelo_glicemia.pkl"

# =====================================
# CARREGA BASE
# =====================================
df = pd.read_csv(DATASET)

# Limpa dados
df = df.dropna()

# Converte tempo
df["DeviceDtTm"] = pd.to_datetime(df["DeviceDtTm"])

# Ordena cronologicamente
df = df.sort_values(["patient_id", "DeviceDtTm"])

# =====================================
# ENCODING VARIÁVEL CATEGÓRICA
# =====================================
sleep_map = {"awake": 0, "light": 1, "deep": 2, "rem": 3}
df["sleep_stage"] = df["sleep_stage"].map(sleep_map)

# =====================================
# CRIA VARIÁVEL ALVO (GLICOSE FUTURA)
# =====================================
df["glucose_future"] = df.groupby("patient_id")["Glucose"].shift(-HORIZONTE)

# Remove registros inválidos
df = df.dropna()

# =====================================
# SELEÇÃO DE FEATURES
# =====================================
FEATURES = ["Glucose", "hr", "hrv", "temp", "sleep_stage"]
TARGET = "glucose_future"

X = df[FEATURES]
y = df[TARGET]

# =====================================
# SPLIT SEM VAZAMENTO TEMPORAL
# =====================================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, 
    test_size=0.2, 
    shuffle=False
)

# =====================================
# TREINO DO MODELO
# =====================================
model = RandomForestRegressor(
    n_estimators=150,
    max_depth=10,
    random_state=42,
    n_jobs=-1
)

print("🧠 Treinando modelo...")
model.fit(X_train, y_train)

# =====================================
# AVALIAÇÃO
# =====================================
pred = model.predict(X_test)

mae = mean_absolute_error(y_test, pred)
r2 = r2_score(y_test, pred)

print(f"📊 MAE: {mae:.2f}")
print(f"📈 R²: {r2:.2f}")

# =====================================
# SALVA MODELO
# =====================================
joblib.dump(model, MODELO_SAIDA)
print(f"✅ Modelo salvo em {MODELO_SAIDA}")
