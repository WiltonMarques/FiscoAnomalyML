import pandas as pd
import random
from datetime import datetime, timedelta
import json
from sqlalchemy import create_engine

# --- CONFIGURAÇÃO VISUAL ---
VERDE, CIANO, RESETAR = '\033[92m', '\033[96m', '\033[0m'

def _conectar_banco():
    with open("db_config.json", 'r') as f:
        cfg = json.load(f)
    db_uri = f"postgresql+psycopg2://{cfg['user']}:{cfg['password']}@{cfg['host']}:{cfg['port']}/{cfg['dbname']}"
    return create_engine(db_uri)

def gerar_dados_auditoria(num_registros=2000):
    print(f"{CIANO}[+] Gerando matriz sintética de reembolsos médicos...{RESETAR}")
    
    # Tabela de preços de mercado (Média TUSS/CBHPM)
    procedimentos = {
        '10101012': {'desc': 'Consulta Clinica', 'preco_base': 250.0},
        '20101201': {'desc': 'Eletrocardiograma', 'preco_base': 150.0},
        '40901122': {'desc': 'Ultrassonografia', 'preco_base': 350.0},
        '41101010': {'desc': 'Ressonancia Magnetica', 'preco_base': 1200.0}
    }
    
    # Gerando simulacros de CNPJs (Clínicas) e CPFs (Pacientes)
    cnpjs = [f"00.000.000/0001-{str(i).zfill(2)}" for i in range(1, 21)]
    cpfs = [f"111.222.333-{str(i).zfill(2)}" for i in range(1, 101)]
    
    dados = []
    data_inicial = datetime(2026, 1, 1)
    
    # 1. GERANDO FLUXO NORMAL E SUPERFATURAMENTOS
    for i in range(num_registros):
        is_anomaly = random.random() < 0.05  # 5% de chance de ser uma nota superfaturada
        
        cpf = random.choice(cpfs)
        cnpj = random.choice(cnpjs)
        codigo = random.choice(list(procedimentos.keys()))
        data_atendimento = data_inicial + timedelta(days=random.randint(0, 150))
        
        if not is_anomaly:
            # Comportamento Normal: Variação de 10% no preço de mercado
            valor = procedimentos[codigo]['preco_base'] * random.uniform(0.9, 1.1)
        else:
            # FRAUDE 1 (Sobrepreço): Clínica cobra até 5x o valor normal
            valor = procedimentos[codigo]['preco_base'] * random.uniform(3.0, 5.0)
            
        dados.append({
            'id_solicitacao': i + 1,
            'cpf_paciente': cpf,
            'cnpj_prestador': cnpj,
            'data_atendimento': data_atendimento,
            'codigo_procedimento': codigo,
            'valor_reembolso': round(valor, 2)
        })
        
    # 2. GERANDO ATENDIMENTOS FANTASMAS (Fracionamento)
    # Mesmo paciente na mesma clínica fazendo o mesmo exame caro 4 vezes no mesmo dia
    for _ in range(5): 
        cpf_alvo = random.choice(cpfs)
        cnpj_alvo = random.choice(cnpjs)
        data_base = data_inicial + timedelta(days=random.randint(0, 100))
        
        for j in range(4): 
            dados.append({
                'id_solicitacao': num_registros + random.randint(100, 900),
                'cpf_paciente': cpf_alvo,
                'cnpj_prestador': cnpj_alvo,
                'data_atendimento': data_base + timedelta(hours=random.randint(1, 12)),
                'codigo_procedimento': '41101010', # RM
                'valor_reembolso': 1250.00 # Preço normal, a fraude é o volume!
            })
            
    df = pd.DataFrame(dados)
    
    print(f"{CIANO}[+] Conectando ao Data Warehouse...{RESETAR}")
    engine = _conectar_banco()
    
    print(f"{CIANO}[+] Persistindo {len(df)} registros no banco PostgreSQL...{RESETAR}")
    df.to_sql('tb_solicitacoes_reembolso', engine, if_exists='replace', index=False)
    print(f"{VERDE}[OK] Matriz de auditoria injetada com sucesso na tabela 'tb_solicitacoes_reembolso'!{RESETAR}")

if __name__ == "__main__":
    gerar_dados_auditoria()