import pandas as pd
import random
import glob
import os

# PASTA COM OS CSVs DE TREINAMENTO
PASTA = "dadosTreino/"

# Busca todos os CSVs da pasta
arquivos = glob.glob(os.path.join(PASTA, "*.csv"))

if not arquivos:
    print("Nenhum arquivo CSV encontrado na pasta:", PASTA)
    exit()

print("Arquivos encontrados para treino:")
for arq in arquivos:
    print(" -", arq)

dfs = []

for file in arquivos:
    df = pd.read_csv(file)
    df.columns = [c.strip() for c in df.columns]

    # Converte para datetime
    df["DeviceDtTm"] = pd.to_datetime(df["DeviceDtTm"], errors="coerce")
    df = df.dropna(subset=["DeviceDtTm"])

    # Extrai patient_id do nome do arquivo
    nome = os.path.basename(file)
    patient_id = nome.split("_")[2] if "_" in nome else nome.replace(".csv", "")

    df["patient_id"] = patient_id

    # Mantém só o essencial
    df = df[["DeviceDtTm", "Glucose", "patient_id"]]

    dfs.append(df)

# Junta tudo em um único DF
df_all = pd.concat(dfs, ignore_index=True)

# Ordena por tempo
df_all = df_all.sort_values("DeviceDtTm").reset_index(drop=True)

# GERA VARIÁVEIS DA SMART RING
sleep = ["awake", "light", "deep", "rem"]

df_all["hr"] = [random.randint(60, 105) for _ in range(len(df_all))]
df_all["hrv"] = [random.randint(25, 80) for _ in range(len(df_all))]
df_all["temp"] = [round(random.uniform(36.0, 37.5), 2) for _ in range(len(df_all))]
df_all["sleep_stage"] = [random.choice(sleep) for _ in range(len(df_all))]

# SALVA DATASETS
df_all.to_csv("dataset_multimodal_treino.csv", index=False)
print("✅ dataset_multimodal_treino.csv gerado.")
print(f"📊 Total de registros: {len(df_all)}")
