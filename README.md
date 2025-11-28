
# Projeto tCAC — Monitor Multimodal de Glicemia com IoT e IA

Este projeto implementa uma solução completa de monitoramento de saúde baseada em **IoT (Internet das Coisas)** e **Inteligência Artificial**. O sistema simula a fusão de dados de um Sensor Contínuo de Glicose (CGM) e um Anel Inteligente (Smart Ring), processando as informações em tempo real para prever tendências de glicemia e gerar alertas de saúde.

A solução integra:
- Aquisição de dados simulados de sensores
- Fusão multimodal de dados
- Treinamento de modelo preditivo
- Serviço de inferência e alerta
- Dashboard interativo em Streamlit

## Estrutura do Projeto

```
tCAC/
│
├── dashboard.py                 → Dashboard interativo (Streamlit)
├── fusion_service.py            → Fusão dos dados dos sensores
├── sensorCGM.py                 → Simulador de sensor de glicose (CGM)
├── sensorRing.py                → Simulador de Smart Ring
├── servico_ia_alerta.py         → Serviço de inferência e alertas
├── treino_modelo.py             → Treinamento do modelo de IA
├── modelo_glicemia.pkl          → Modelo treinado
│
├── dataset_multimodal_online.csv → Dataset atualizado em tempo quase real
├── predicoes_alertas.csv         → Saída do modelo (predições + alertas)
│
├── makeTrainData/
│   ├── makeTrainMultimodalDataset.py
│   └── dataset_multimodal_treino.csv
│
└── dados/
    └── g5_Patient_76_9.csv       → Exemplo de dados brutos
```

## Requisitos
### Software necessário
- Python 3.9+
- Pip
- Virtualenv (recomendado)

### Bibliotecas Python
```bash
pip install pandas numpy scikit-learn streamlit
```

## Como Executar o Projeto

Como se trata de um sistema distribuído, a ordem de inicialização é importante. Recomenda-se abrir 5 terminais (ou abas) diferentes para rodar todos os componentes simultaneamente.

### Passo 1 -  Criar ambiente virtual (opcional)
```bash
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate # Linux/macOS
```

---

### Passo 2 -  Gerar dataset de treino (se necessário)
```bash
cd makeTrainData
python makeTrainMultimodalDataset.py
```

---

### Passo 3 - Treinar o modelo de IA (opcional)
Antes de iniciar os serviços, verifique se o modelo treinado (modelo_glicemia.pkl) existe. Caso contrário (ou para atualizar o modelo), execute:
```bash
python treino_modelo.py
```

---

### Passo 4 - Iniciar o serviço de fusão (Fusion Service)
Este serviço deve ser o primeiro a rodar para estar pronto para receber e sincronizar os dados dos sensores.
```bash
python fusion_service.py
```
---

### Passo 5 - Iniciar o Serviço de IA (AI Service)
Este serviço monitora os dados fundidos e aplica o modelo de predição.

```bash
python servico_ia_alerta.py
```

---

### Passo 6 - Executar a simulação dos sensores
Agora, inicie os simuladores para começar a enviar dados para o sistema. Execute cada um em um terminal separado:

Abra dois terminais:
```bash
python sensorRing.py
```
```bash
python sensorCGM.py
```
---

### Passo 7 -  Iniciar o Dashboard
```bash
streamlit run dashboard.py
```

Acesse no navegador:
```
http://localhost:8501
```

---

### Funcionalidades do Dashboard
- Série temporal da glicemia
- Frequência cardíaca, temperatura e atividade
- Predição de risco
- Alertas automáticos
- Atualização quase em tempo real

### Pipeline de IA

- Feature Engineering
- Normalização
- Treinamento Supervisionado
- Inferência contínua
- Registro automático de resultados

### Resultados Esperados
- Detecção de risco
- Visualização contínua
- Demonstração prática IoT + IA



## Verificando o Funcionamento
Após iniciar todos os passos acima:
1.	Nos terminais dos sensores: Você verá mensagens como ➡️ Enviado CGM: ... e ➡️ Enviado RING: ....
2.	No terminal Fusion: Verá a confirmação da sincronização:  FUSÃO (CGM+RING) → publicada.
3.	No terminal IA: Verá o resultado da análise:  Resultado: {...} Estado: NORMAL.
4.	No Dashboard: Os gráficos serão atualizados automaticamente a cada poucos segundos, exibindo a glicose atual, dados vitais e alertas de risco.

**Como Encerrar**

Para finalizar a execução, vá em cada terminal aberto e pressione CTRL + C. Os serviços fusion_service.py e servico_ia_alerta.py salvarão automaticamente os arquivos .csv gerados durante a sessão antes de fechar.

**Observações Técnicas**

Broker MQTT: O sistema está configurado para usar o broker público HiveMQ Cloud. As credenciais já estão incluídas no código (fusion_service.py, etc).

Timeouts: Caso a internet esteja instável, pode haver atraso na recepção das mensagens MQTT. O script possui tolerância de tempo configurada.

Permissões: Se tiver problemas ao salvar os arquivos CSV, verifique se a pasta tem permissão de escrita.


## Autores
André Beck Pires
	
Daniel Montenegro de Souza

Ronaldo Melchiades Bicca
