import pandas as pd
import json
from sqlalchemy import create_engine
from sklearn.ensemble import IsolationForest
import warnings

warnings.filterwarnings('ignore')

# --- CONFIGURAÇÃO VISUAL ---
VERDE, VERMELHO, CIANO, AMARELO, RESETAR = '\033[92m', '\033[91m', '\033[96m', '\033[93m', '\033[0m'

class FiscoAnomalyML:
    def __init__(self, config_file="db_config.json"):
        self.engine = self._conectar_banco(config_file)
        print(f"{CIANO}{'='*80}\n FISCOANOMALY ML // AUDITORIA QUANTITATIVA E DETECÇÃO DE FRAUDES\n{'='*80}{RESETAR}")

    def _conectar_banco(self, arquivo):
        with open(arquivo, 'r') as f:
            cfg = json.load(f)
        db_uri = f"postgresql+psycopg2://{cfg['user']}:{cfg['password']}@{cfg['host']}:{cfg['port']}/{cfg['dbname']}"
        return create_engine(db_uri)

    def engenharia_de_atributos(self, df):
        print(f"{AMARELO}[+] Aplicando métricas de auditoria contábil (Feature Engineering)...{RESETAR}")
        
        # 1. Z-Score (Anomalia de Preço): O quanto o valor foge da média daquele procedimento específico
        df['z_score_valor'] = (df['valor_reembolso'] - df.groupby('codigo_procedimento')['valor_reembolso'].transform('mean')) / \
                               df.groupby('codigo_procedimento')['valor_reembolso'].transform('std')

        # 2. Gap de Atendimento (Anomalia de Volume/Fracionamento): Dias entre atendimentos do mesmo paciente
        df['data_atendimento'] = pd.to_datetime(df['data_atendimento'])
        df = df.sort_values(['cpf_paciente', 'data_atendimento'])
        df['gap_atendimento'] = df.groupby('cpf_paciente')['data_atendimento'].diff().dt.total_seconds() / (3600 * 24)
        df['gap_atendimento'] = df['gap_atendimento'].fillna(365) # Preenche o 1º atendimento com 1 ano
        
        # 3. Concentração de Receita (Risco de Formação de Cartel/Monopólio)
        df['concentracao_prestador'] = df.groupby('cnpj_prestador')['valor_reembolso'].transform('sum') / df['valor_reembolso'].sum()
        
        return df.fillna(0)

    def detectar_anomalias(self, df):
        print(f"{AMARELO}[+] Inicializando Algoritmo Isolation Forest...{RESETAR}")
        
        # O algoritmo vai procurar pontos isolados nestas 4 dimensões
        features = ['valor_reembolso', 'z_score_valor', 'gap_atendimento', 'concentracao_prestador']
        X = df[features]
        
        # Configurando a IA para isolar os 5% mais anômalos da base
        model = IsolationForest(n_estimators=200, contamination=0.05, random_state=42)
        df['anomaly_score'] = model.fit_predict(X)
        
        # Traduzindo o output do scikit-learn (-1 = Fraude/Anomalia, 1 = Normal)
        df['status_auditoria'] = df['anomaly_score'].apply(lambda x: 'ALERTA: INVESTIGAR' if x == -1 else 'NORMAL')
        return df

    def persistir_resultados(self, df):
        print(f"{AMARELO}[+] Persistindo 100% da base auditada no Data Warehouse...{RESETAR}")
        try:
            df.to_sql('tb_fisco_auditoria_resultados', self.engine, if_exists='replace', index=False)
            print(f"{VERDE}[OK] Auditoria concluída e salva na tabela 'tb_fisco_auditoria_resultados'.{RESETAR}")
        except Exception as e:
            print(f"{VERMELHO}[ERRO] Falha ao gravar no banco: {e}{RESETAR}")

if __name__ == "__main__":
    fisco = FiscoAnomalyML()
    query = "SELECT * FROM tb_solicitacoes_reembolso" 
    
    try:
        print(f"{AMARELO}[+] Extraindo dados da tabela 'tb_solicitacoes_reembolso'...{RESETAR}")
        df_bruto = pd.read_sql(query, fisco.engine)
        
        df_processado = fisco.engenharia_de_atributos(df_bruto)
        df_final = fisco.detectar_anomalias(df_processado)
        fisco.persistir_resultados(df_final)
        
        print(f"\n{VERMELHO}>>> TOP 5 ANOMALIAS DETECTADAS PELA IA (MALHA FINA) <<<{RESETAR}")
        # Filtra os alertas e ordena pelos que têm o valor mais atípico (maior z_score)
        alertas = df_final[df_final['status_auditoria'] == 'ALERTA: INVESTIGAR'].sort_values(by='z_score_valor', ascending=False)
        
        for index, row in alertas.head(5).iterrows():
            print(f" {VERMELHO}ID: {row['id_solicitacao']}{RESETAR} | CPF: {row['cpf_paciente']} | CNPJ: {row['cnpj_prestador']}")
            print(f" Risco: {row['status_auditoria']} | Valor Solicitado: R$ {row['valor_reembolso']:.2f} | Z-Score: {row['z_score_valor']:.2f}")
            print("-" * 70)
              
    except Exception as e:
        print(f"{VERMELHO}[X] Erro na execução: {e}{RESETAR}")