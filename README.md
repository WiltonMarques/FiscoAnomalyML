### ⚙️ Configuração de Segurança (Banco de Dados)

Por questões de governança de dados, as credenciais de acesso ao banco PostgreSQL não são versionadas neste repositório. Para executar a esteira de auditoria localmente, siga estes passos:

1. Faça uma cópia do arquivo `db_config.example.json` e renomeie para `db_config.json`.
2. Insira as credenciais locais do seu servidor PostgreSQL no novo arquivo.
3. Certifique-se de que o banco de dados (ex: `fisco_anomaly_ml_db`) está criado e rodando na porta `5432` antes de executar o motor de ingestão.

# 🕵️ FiscoAnomaly ML | Auditoria Quantitativa e Contínua com IA

![Python](https://img.shields.io/badge/Python-3.14-blue?style=for-the-badge&logo=python)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Data_Warehouse-blue?style=for-the-badge&logo=postgresql)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-Machine_Learning-F7931E?style=for-the-badge&logo=scikit-learn)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit)

> **"A verdadeira inovação na gestão pública não é digitalizar o papel, é dar capacidade preditiva a ele."**

O **FiscoAnomaly ML** é um ecossistema GovTech/FinTech de Inteligência Artificial não-supervisionada projetado para atuar como uma "malha fina digital" em fluxos de reembolso de despesas médicas e contratos públicos. 

---

## 📖 A História e a Jornada do Projeto

**O Problema (O Gargalo Humano):** Na administração pública e corporativa, o volume de solicitações de reembolso de saúde torna a conferência humana um verdadeiro gargalo. A dependência histórica da **auditoria por amostragem** (onde apenas 5% a 10% das notas são verificadas) permite que fraudes sofisticadas — como o superfaturamento de tabela, fracionamento de recibos e clínicas de fachada — passem despercebidas. O modelo tradicional é lento, reativo e oneroso.

**A Epifania ("Follow the Money" com Dados):** A virada de chave deste projeto foi unir a "malícia" da contabilidade investigativa com o poder de escala da Ciência de Dados. Ao invés de tentar ensinar a máquina o que é uma fraude (já que os fraudadores mudam de tática constantemente), a estratégia foi inverter a lógica: mapear milimetricamente o comportamento normal do mercado e **isolar matematicamente tudo aquilo que foge da curva**. 

Assim nasceu o FiscoAnomaly ML, marcando a transição da auditoria por amostragem para a **auditoria preditiva em 100% da base**, bloqueando pagamentos indevidos antes mesmo do dinheiro sair do caixa.

---

## 🛠️ Funcionalidades Principais (A Sala de Comando)

* **Malha Fina Digital (100% de Cobertura):** Ingestão resiliente e automatizada de dados via PostgreSQL, eliminando a amostragem manual.
* **Radar de Superfaturamento:** Detecção instantânea de sobrepreço baseada no desvio-padrão histórico de procedimentos médicos específicos.
* **Alerta de Fracionamento de Recibos:** Identificação de "frequências biologicamente impossíveis" (ex: um paciente realizando múltiplas ressonâncias magnéticas no mesmo dia para burlar tetos de reembolso).
* **Mapeamento de Clínicas de Fachada:** Análise de concentração de risco para identificar CNPJs recém-criados que absorvem fatias anormais do orçamento.
* **Explicabilidade Legal (Relatório Automático):** Geração de justificativas em texto plano para cada bloqueio ("O alerta foi gerado pois o valor cobrado está 5 desvios-padrão acima da média"), garantindo segurança jurídica para sindicâncias.

---

## 🧠 Metodologia do Modelo (A Engenharia por Trás)

O motor do FiscoAnomaly ML não utiliza regras fixas (`if/else`), mas sim **Machine Learning Não-Supervisionado**.

### 1. Feature Engineering (A Matemática da Fraude)
Os dados brutos (CPF, CNPJ, Valor, Data) são transformados em vetores de risco contábil:
* `z_score_valor`: Mede a distância do valor cobrado em relação à média de mercado.
* `gap_atendimento`: Mede o tempo em dias/horas entre as solicitações de um mesmo paciente.
* `concentracao_prestador`: Mede a densidade do volume financeiro direcionado a um único CNPJ.

### 2. O Algoritmo: Isolation Forest
Foi escolhido o algoritmo **Isolation Forest** (`scikit-learn`) em detrimento de modelos como SVM ou Redes Neurais. 
* **Por quê?** Fraudes são anomalias (poucas e diferentes). O Isolation Forest constrói árvores de decisão aleatórias focadas em "isolar" pontos. Como um reembolso superfaturado está muito distante do comportamento padrão, ele é isolado nos primeiros cortes da árvore, recebendo um *score* de risco altíssimo de forma extremamente rápida e com baixo custo computacional.

---

## 📊 Indicadores de Performance (KPIs)

O projeto consolida seus resultados em um Dashboard Executivo (Streamlit) focado em **Retorno sobre o Investimento (ROI)** e Governança:

1. **Volume Auditado:** Salto de ~10% (amostragem humana) para **100% da base** de dados.
2. **Tempo de Triagem:** Redução de dias de análise de planilhas para **milissegundos por lote** de inserção.
3. **Risco Financeiro Retido (R$):** KPI dinâmico que soma o valor total de todas as solicitações bloqueadas preventivamente pela IA, comprovando a economia gerada aos cofres públicos.
4. **Precisão de Isolamento:** Configuração de contaminação paramétrica (ex: top 5% mais anômalos), garantindo que a equipe humana foque sua energia analítica apenas nos casos de alto risco (Fila de Investigação Prioritária).

---

## 🚀 Como Executar o Projeto

*(Consulte o arquivo `db_config.example.json` para configurar suas credenciais do PostgreSQL antes de iniciar).*

1. **Crie o ambiente virtual e instale as dependências:**
   ```bash
   pip install -r requirements.txt

   (Opcional) Gere a base sintética de testes com anomalias injetadas:
   python gerar_base_auditoria.py

   Rode o Motor de Auditoria (Isolation Forest):
   python fisco_anomaly_detector.py

   Levante a Sala de Comando (Dashboard):
   streamlit run dashboard_fisco.py

  Projeto desenvolvido por Wilton Marques do Amaral | Unindo Contabilidade Avançada, Data Science e GovTech.