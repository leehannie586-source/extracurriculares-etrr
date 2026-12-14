import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection

st.set_page_config(page_title="Inscrição Oficinas Escolares", layout="wide")

DOMINIO_ESCOLA = "@tecnicarobertorocca.com.br"

OFICINAS_CONFIG = {
    "Manhã": {
        "Robótica Educacional (10:25 - 12:05) - Sala: Ginásio": {"vagas": 20, "resp": "Líder Leandro"},
        "Eletricidade Predial (10:25 - 12:05) - Sala: Lab. Eletrônica": {"vagas": 20, "resp": "Líder Daniel"},
        "Jogos de Tabuleiro (10:25 - 12:05) - Sala: Refeitório 1º andar": {"vagas": 32, "resp": "LARA"},
        "Clube de Leitura - Guilherme (10:25 - 11:15) - Sala: Simuladores industriais": {"vagas": 32, "resp": "Líder Guilherme"},
        "Xadrez (11:15 - 12:05) - Sala: Sala de Estudos": {"vagas": 8, "resp": "Xandy"},
        "Preparação para estudos no exterior (10:25 - 11:15) - Sala: Lab metrologia": {"vagas": 32, "resp": "Carlos"},
        "Clube de Leitura - Hérica (11:15 - 12:05) - Sala: Simuladores industriais": {"vagas": 32, "resp": "Hérica"},
        "Corte a Laser (10:25 - 12:05) - Sala: Lab. Ajustes Mecânicos": {"vagas": 20, "resp": "Rodnei"},
        "Voces de nuestra América (10:25 - 12:05) - Sala: Lab refrigeração": {"vagas": 15, "resp": "Mônica"},
        "Impressora 3D (10:25 - 12:05) - Sala: T-LAB": {"vagas": 20, "resp": "Vargas"},
        "Do ar comprimido ao Código: Integração de pneumática e CLP (10:25 - 12:05) - Sala: Lab. Pneumática": {"vagas": 20, "resp": "Igor / Joelmir"},
    },
    "Tarde": {
        "Robótica Educacional (13:45 - 15:25) - Sala: Ginásio": {"vagas": 20, "resp": "Líder Leandro"},
        "Eletricidade Predial (13:45 - 15:25) - Sala: Lab. Eletrônica": {"vagas": 20, "resp": "Líder Daniel"},
        "Clube de Leitura - Guilherme (13:45 - 15:25) - Sala: Simuladores industriais": {"vagas": 32, "resp": "Líder Guilherme"},
        "Corte a Laser (13:45 - 15:25) - Sala: Lab. Ajustes Mecânicos": {"vagas": 20, "resp": "Rodnei"},
        "Jogos de Tabuleiro (13:45 - 15:25) - Sala: Refeitório 1º andar": {"vagas": 32, "resp": "LARA"},
        "Voces de nuestra América (13:45 - 15:25) - Sala: Lab refrigeração": {"vagas": 15, "resp": "Mônica"},
        "Impressora 3D (13:45 - 15:25) - Sala: T-LAB": {"vagas": 20, "resp": "Vargas"},
        "Do ar comprimido ao Código: Integração de pneumática e CLP (13:45 - 15:25) - Sala: Lab. Pneumática": {"vagas": 20, "resp": "Igor / Joelmir"},
    }
}

TURMAS_DISPONIVEIS = ["1", "2", "3", "4", "5", "6", "E1", "E2", "M1", "M2", "M3", "M4"]

conn = st.connection("gsheets", type=GSheetsConnection)

def carregar_dados():
    df = conn.read(ttl=0)
    if df.empty:
        return pd.DataFrame(columns=["nome", "email", "turma", "turno", "oficina"])
    return df.dropna(how="all")

df_inscricoes = carregar_dados()

st.sidebar.title("Menu de Navegação")
pagina = st.sidebar.radio("Escolha uma opção:", ["Inscrição de Alunos", "Dashboard Administração"])

if pagina == "Inscrição de Alunos":
    st.title("Inscrição em Atividades Extracurriculares")
    st.write(f"Selecione o turno e a oficina desejada. **Atenção:** Cada aluno pode se inscrever em apenas **1 oficina** utilizando o e-mail institucional ({DOMINIO_ESCOLA}).")

    turno = st.selectbox("1. Escolha o Turno:", ["Manhã", "Tarde"])
    oficinas_do_turno = OFICINAS_CONFIG[turno]

    opcoes_formatadas = []
    mapa_nomes = {}

    for nome_oficina, info in oficinas_do_turno.items():
        qtd_inscritos = len(df_inscricoes[(df_inscricoes["turno"] == turno) & (df_inscricoes["oficina"] == nome_oficina)])
        vagas_restantes = info["vagas"] - qtd_inscritos
        
        status = f"({vagas_restantes} vagas disponíveis)" if vagas_restantes > 0 else "(ESGOTADO)"
        texto_opcao = f"{nome_oficina} - Resp: {info['resp']} {status}"
        
        opcoes_formatadas.append(texto_opcao)
        mapa_nomes[texto_opcao] = (nome_oficina, vagas_restantes)

    escolha_usuario = st.selectbox("2. Escolha a Oficina:", opcoes_formatadas)
    oficina_selecionada, vagas_disponiveis = mapa_nomes[escolha_usuario]

    with st.form("form_inscricao", clear_on_submit=True):
        nome_aluno = st.text_input("Nome Completo do Aluno:")
        email_aluno = st.text_input("E-mail Institucional (ex: nome.sobrenome@tecnicarobertorocca.com.br):")
        turma_aluno = st.selectbox("Turma:", TURMAS_DISPONIVEIS)
        submit = st.form_submit_button("Confirmar Inscrição")

        if submit:
            st.session_state.pop("comprovante_aluno", None)
            nome_limpo = nome_aluno.strip()
            email_limpo = email_aluno.strip().lower()

            df_atual = carregar_dados()
            qtd_atual = len(df_atual[(df_atual["turno"] == turno) & (df_atual["oficina"] == oficina_selecionada)])
            limite_oficina = oficinas_do_turno[oficina_selecionada]["vagas"]

            if not nome_limpo or not email_limpo:
                st.error("Por favor, preencha seu nome completo e seu e-mail institucional.")
            elif not email_limpo.endswith(DOMINIO_ESCOLA) or len(email_limpo) <= len(DOMINIO_ESCOLA):
                st.error(f"E-mail inválido. Utilize apenas o seu e-mail da escola terminado em {DOMINIO_ESCOLA}.")
            elif qtd_atual >= limite_oficina:
                st.error("Esta oficina acabou de atingir o limite máximo de vagas neste turno.")
            else:
                emails_cadastrados = df_atual["email"].astype(str).str.strip().str.lower()
                if email_limpo in emails_cadastrados.values:
                    registro = df_atual[emails_cadastrados == email_limpo].iloc[0]
                    st.error(
                        f"Inscrição bloqueada. O e-mail **{email_limpo}** já foi utilizado para inscrever "
                        f"**{registro['nome']}** na oficina **{registro['oficina']}** (Turno: {registro['turno']})."
                    )
                else:
                    nova_linha = pd.DataFrame([{
                        "nome": nome_limpo,
                        "email": email_limpo,
                        "turma": turma_aluno,
                        "turno": turno,
                        "oficina": oficina_selecionada
                    }])
                    df_atualizado = pd.concat([df_atual, nova_linha], ignore_index=True)
                    conn.update(data=df_atualizado)
                    
                    st.session_state["comprovante_aluno"] = (
                        f"**INSCRIÇÃO CONFIRMADA!**\n\n"
                        f"- **Aluno:** {nome_limpo} (Turma {turma_aluno})\n"
                        f"- **Oficina:** {oficina_selecionada}\n"
                        f"- **Turno:** {turno}\n\n"
                        f"Sua vaga já está garantida. Você pode tirar um print desta tela como comprovante."
                    )
                    st.rerun()

    if "comprovante_aluno" in st.session_state:
        st.success(st.session_state["comprovante_aluno"])

elif pagina == "Dashboard Administração":
    st.title("Painel Administrativo - Controle de Vagas")
    
    senha = st.sidebar.text_input("Senha da Administração:", type="password")
    
    if senha != st.secrets["senha_admin"]:
        st.info("Digite a senha da administração no menu lateral para visualizar os dados.")
    else:
        total_inscritos = len(df_inscricoes)
        total_vagas = sum(info["vagas"] for t in OFICINAS_CONFIG.values() for info in t.values())
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total de Inscrições", total_inscritos)
        col2.metric("Capacidade Total da Escola", total_vagas)
        col3.metric("Vagas Restantes", total_vagas - total_inscritos)

        st.divider()

        st.subheader("Ocupação por Oficina e Turno")
        resumo = []
        for turno, oficinas in OFICINAS_CONFIG.items():
            for nome_oficina, info in oficinas.items():
                qtd = len(df_inscricoes[(df_inscricoes["turno"] == turno) & (df_inscricoes["oficina"] == nome_oficina)])
                resumo.append({
                    "Turno": turno,
                    "Oficina": nome_oficina,
                    "Responsável": info["resp"],
                    "Inscritos": qtd,
                    "Limite de Vagas": info["vagas"],
                    "Disponíveis": info["vagas"] - qtd,
                    "Status": "Aberta" if qtd < info["vagas"] else "Lotada"
                })
        
        st.dataframe(pd.DataFrame(resumo), use_container_width=True, hide_index=True)

        st.divider()

        st.subheader("Lista de Inscritos por Oficina")
        col_f1, col_f2 = st.columns(2)
        
        with col_f1:
            filtro_turno = st.selectbox("Filtrar por Turno:", ["Todos", "Manhã", "Tarde"])
        with col_f2:
            lista_todas_oficinas = ["Todas"] + list({o for t in OFICINAS_CONFIG.values() for o in t.keys()})
            filtro_oficina = st.selectbox("Filtrar por Oficina:", lista_todas_oficinas)

        df_filtrado = df_inscricoes.copy()

        if not df_filtrado.empty:
            if filtro_turno != "Todos":
                df_filtrado = df_filtrado[df_filtrado["turno"] == filtro_turno]
            if filtro_oficina != "Todas":
                df_filtrado = df_filtrado[df_filtrado["oficina"] == filtro_oficina]

            st.dataframe(df_filtrado, use_container_width=True, hide_index=True)

            csv = df_filtrado.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="Baixar Lista em Excel (CSV)",
                data=csv,
                file_name="lista_inscritos_oficinas.csv",
                mime="text/csv",
            )
        else:
            st.warning("Nenhuma inscrição registrada até o momento.")
