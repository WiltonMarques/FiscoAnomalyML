import streamlit as st
import pandas as pd
import json
import plotly.express as px
from sqlalchemy import create_engine

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="FiscoAnomaly | Malha Fina ML", page_icon="🕵️", layout="wide")

# --- CONEXÃO COM O BANCO DE DADOS ---
@st.cache_resource
def conectar_banco():
    with open("db_config.json", 'r') as f:
        cfg = json.load(f)
    db_uri = f"postgresql+psycopg2://{cfg['user']}:{cfg['password']}@{cfg['host']}:{cfg['port']}/{cfg['dbname']}"
    return create_engine(db_uri)

@st.cache_data(ttl=60) # Atualiza os dados a cada 60 segundos
def carregar_dados():
    engine = conectar_banco()
    query = "SELECT * FROM tb_fisco_auditoria_resultados"
    df = pd.read_sql(query, engine)
    return df

# --- MOTOR DE EXPLICABILIDADE (BLOCO 4) ---
def gerar_justificativa_fraude(row):
    motivos = []
    
    if row['z_score_valor'] > 3.0:
        motivos.append(f"**Sobrepreço Severo:** O valor cobrado (R$ {row['valor_reembolso']:.2f}) está {row['z_score_valor']:.1f} desvios-padrão acima da média histórica para este procedimento.")
    elif row['z_score_valor'] > 1.5:
        motivos.append(f"**Valor Atípico:** O valor cobrado está levemente acima do teto de mercado (Z-Score: {row['z_score_valor']:.1f}).")
        
    if row['gap_atendimento'] < 2.0:
        motivos.append(f"**Fracionamento/Atendimento Fantasma:** Identificada frequência biologicamente impossível. Múltiplos registros para este paciente em um intervalo de apenas {row['gap_atendimento']:.1f} dias.")
        
    if row['concentracao_prestador'] > 0.3:
        motivos.append(f"**Concentração de Risco:** Este CNPJ concentra uma fatia anormalmente alta ({row['concentracao_prestador']*100:.1f}%) de todos os reembolsos emitidos.")
        
    if not motivos:
        motivos.append("Anomalia complexa detectada pelo Isolation Forest em múltiplas dimensões simultâneas.")
        
    return "\n\n".join(motivos)

# --- INTERFACE DO DASHBOARD ---
def main():
    st.title("🕵️ FiscoAnomaly ML | Auditoria Contínua")
    st.markdown("Monitoramento não-supervisionado de anomalias em reembolsos médicos e despesas.")
    
    try:
        df = carregar_dados()
    except Exception as e:
        st.error(f"Erro ao conectar ao Data Warehouse: {e}")
        return

    # Filtros e KPIs
    df_alertas = df[df['status_auditoria'] == 'ALERTA: INVESTIGAR']
    valor_em_risco = df_alertas['valor_reembolso'].sum()
    taxa_fraude = (len(df_alertas) / len(df)) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Solicitações Auditadas", f"{len(df):,}")
    col2.metric("Anomalias Bloqueadas", f"{len(df_alertas):,}", f"{taxa_fraude:.1f}% da base", delta_color="inverse")
    col3.metric("Risco Financeiro Retido", f"R$ {valor_em_risco:,.2f}")

    st.divider()

    # Gráficos
    col_grafico1, col_grafico2 = st.columns(2)
    
    with col_grafico1:
        st.subheader("Radar de Superfaturamento (Valor vs Z-Score)")
        fig1 = px.scatter(
            df, x="valor_reembolso", y="z_score_valor", color="status_auditoria",
            color_discrete_map={"NORMAL": "#1f77b4", "ALERTA: INVESTIGAR": "#d62728"},
            hover_data=["id_solicitacao", "cnpj_prestador"]
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col_grafico2:
        st.subheader("Radar de Fracionamento (Gap de Atendimento)")
        fig2 = px.scatter(
            df, x="gap_atendimento", y="valor_reembolso", color="status_auditoria",
            color_discrete_map={"NORMAL": "#1f77b4", "ALERTA: INVESTIGAR": "#d62728"},
            hover_data=["id_solicitacao", "cpf_paciente"]
        )
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # Fila de Investigação Prioritária & Explicabilidade
    st.subheader("📋 Fila de Investigação Prioritária")
    st.markdown("Selecione um alerta abaixo para gerar o relatório do auditor.")
    
    # Ordena pelos casos mais bizarros primeiro
    df_alertas_sorted = df_alertas.sort_values(by='z_score_valor', ascending=False).reset_index(drop=True)
    
    col_tabela, col_relatorio = st.columns([2, 1])
    
    with col_tabela:
        # Exibe uma tabela simplificada para clique
        st.dataframe(
            df_alertas_sorted[['id_solicitacao', 'cnpj_prestador', 'codigo_procedimento', 'valor_reembolso', 'z_score_valor']],
            use_container_width=True,
            hide_index=True
        )

    with col_relatorio:
        st.markdown("### 🔎 Relatório de Justificativa")
        # Pega o ID para inspecionar (usando um selectbox simples para contornar a falta de interatividade nativa em tabelas antigas)
        id_selecionado = st.selectbox("Selecione o ID da Solicitação para analisar:", df_alertas_sorted['id_solicitacao'])
        
        if id_selecionado:
            linha_alvo = df_alertas_sorted[df_alertas_sorted['id_solicitacao'] == id_selecionado].iloc[0]
            
            st.error(f"**STATUS: BLOQUEADO (Fraude Suspeita)**")
            st.markdown(f"**CNPJ Prestador:** {linha_alvo['cnpj_prestador']}")
            st.markdown(f"**CPF Paciente:** {linha_alvo['cpf_paciente']}")
            st.markdown(f"**Valor Pleiteado:** R$ {linha_alvo['valor_reembolso']:,.2f}")
            
            st.markdown("#### ⚖️ Justificativa Algorítmica")
            justificativa = gerar_justificativa_fraude(linha_alvo)
            st.info(justificativa)

if __name__ == "__main__":
    main()