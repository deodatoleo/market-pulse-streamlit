from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard_logic import (
    AGE_ORDER,
    STATUS_ORDER,
    apply_filters,
    calculate_correlation,
    calculate_kpis,
    export_view,
    format_brl,
    generate_insights,
    prepare_data,
)


APP_DIR = Path(__file__).resolve().parent
DATA_PATH = APP_DIR / "data" / "respondentes_raw.csv"

NAVY = "#102A43"
BLUE = "#2563EB"
CYAN = "#06B6D4"
GREEN = "#10B981"
ORANGE = "#F59E0B"
RED = "#EF4444"
MUTED = "#64748B"
GRID = "rgba(148, 163, 184, 0.18)"


st.set_page_config(
    page_title="Market Pulse | Data Viz",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      .stApp { background: #F4F7FB; }
      [data-testid="stHeader"] { background: rgba(244,247,251,.88); }
      [data-testid="stSidebar"] { background: linear-gradient(180deg, #0B1F33 0%, #102A43 100%); }
      [data-testid="stSidebar"] * { color: #E2E8F0; }
      [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.12); }
      .block-container { max-width: 1480px; padding-top: 1.4rem; padding-bottom: 3rem; }
      .hero {
        padding: 28px 32px; border-radius: 22px; margin-bottom: 18px;
        background: radial-gradient(circle at 85% 20%, rgba(6,182,212,.30), transparent 28%),
                    linear-gradient(120deg, #102A43 0%, #173B63 62%, #155E75 100%);
        box-shadow: 0 18px 40px rgba(15, 42, 67, .18); color: white;
      }
      .hero-kicker { letter-spacing: .16em; font-size: .72rem; font-weight: 700; color: #67E8F9; }
      .hero h1 { margin: 7px 0 6px; font-size: 2.35rem; line-height: 1.05; }
      .hero p { max-width: 780px; margin: 0; color: #D7E7F5; font-size: 1.02rem; }
      .section-label { color: #64748B; font-size: .75rem; font-weight: 700; letter-spacing: .12em; margin: 4px 0 3px; }
      .section-title { color: #102A43; font-size: 1.35rem; font-weight: 700; margin: 0 0 12px; }
      [data-testid="stMetric"] {
        background: white; border: 1px solid #E2E8F0; border-radius: 16px;
        padding: 17px 18px; box-shadow: 0 8px 22px rgba(15, 42, 67, .06);
      }
      [data-testid="stMetricLabel"] { color: #64748B; font-weight: 600; }
      [data-testid="stMetricValue"] { color: #102A43; font-weight: 700; }
      .insight-card {
        background: white; border: 1px solid #E2E8F0; border-left: 5px solid #06B6D4;
        border-radius: 15px; padding: 15px 17px; margin: 8px 0;
        box-shadow: 0 8px 20px rgba(15,42,67,.05); color: #334155;
      }
      .profile-card {
        background: white; border: 1px solid #E2E8F0; border-radius: 18px;
        padding: 20px 22px; box-shadow: 0 10px 24px rgba(15,42,67,.06);
      }
      .profile-id { color:#64748B; font-size:.76rem; font-weight:700; letter-spacing:.1em; }
      .profile-name { color:#102A43; font-size:1.45rem; font-weight:700; margin:5px 0 12px; }
      .status-pill { display:inline-block; padding:6px 11px; border-radius:999px; font-weight:700; font-size:.82rem; }
      .status-ok { background:#D1FAE5; color:#047857; }
      .status-warn { background:#FEF3C7; color:#B45309; }
      div[data-testid="stTabs"] button { font-weight: 650; }
      div[data-testid="stDataFrame"] { border: 1px solid #E2E8F0; border-radius: 14px; overflow: hidden; }
      .audit-step { background:white; border:1px solid #E2E8F0; border-radius:14px; padding:14px 16px; min-height:105px; }
      .audit-step b { color:#102A43; }
      .audit-ok { color:#059669; font-weight:700; }
      .footer { color:#64748B; text-align:center; padding-top:24px; font-size:.82rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data() -> tuple[pd.DataFrame, object]:
    raw = pd.read_csv(DATA_PATH)
    return prepare_data(raw)


def chart_layout(fig: go.Figure, *, height: int = 390, legend: bool = True) -> go.Figure:
    bottom_margin = 78 if legend else 18
    fig.update_layout(
        height=height,
        autosize=True,
        margin=dict(l=10, r=12, t=62, b=bottom_margin),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, Arial", color="#334155", size=12),
        title=dict(font=dict(size=17, color=NAVY), x=0.01, xanchor="left"),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.16,
            xanchor="center",
            x=0.5,
            title_text="",
            font=dict(size=11),
            itemsizing="constant",
        ),
        showlegend=legend,
        hoverlabel=dict(bgcolor="white", font_color=NAVY),
    )
    fig.update_xaxes(showgrid=False, linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    return fig


def brl_delta(current: float, baseline: float) -> str | None:
    if baseline == 0:
        return None
    difference = current - baseline
    return f"{difference / baseline:+.1%} vs. base"


data, quality = load_data()
baseline_kpis = calculate_kpis(data)

st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">MARKET RESEARCH · PRODUCT EXPERIENCE</div>
      <h1>Market Pulse</h1>
      <p>Dashboard interativo para explorar perfil, renda, satisfação e intenção de recomendação dos respondentes.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## Painel de filtros")
    st.caption("Aplique recortes e acompanhe todos os indicadores em tempo real.")

    genders_all = sorted(data["Gênero"].dropna().unique().tolist())
    statuses_all = [item for item in STATUS_ORDER if item in data["Status_Satisfação"].unique()]
    recommendations_all = sorted(data["Recomendaria_Produto"].dropna().unique().tolist())

    def reset_filters() -> None:
        st.session_state["age_filter"] = AGE_ORDER
        st.session_state["gender_filter"] = genders_all
        st.session_state["status_filter"] = statuses_all
        st.session_state["recommend_filter"] = recommendations_all
        st.session_state["satisfaction_filter"] = (2, 5)

    selected_age = st.multiselect("Faixa etária", AGE_ORDER, default=AGE_ORDER, key="age_filter")
    selected_gender = st.multiselect("Gênero", genders_all, default=genders_all, key="gender_filter")
    selected_status = st.multiselect("Status de satisfação", statuses_all, default=statuses_all, key="status_filter")
    selected_recommendation = st.multiselect(
        "Recomendaria o produto", recommendations_all, default=recommendations_all, key="recommend_filter"
    )
    satisfaction_range = st.slider("Nota de satisfação", 2, 5, (2, 5), key="satisfaction_filter")

    st.button("Limpar filtros", width="stretch", on_click=reset_filters)

    st.divider()
    st.caption("BASE ANALISADA")
    st.markdown(f"**{quality.clean_rows} respondentes únicos**")
    st.caption(f"{quality.duplicate_rows} duplicatas removidas de {quality.raw_rows} registros brutos")

filtered = apply_filters(
    data,
    selected_age,
    selected_gender,
    selected_status,
    selected_recommendation,
    satisfaction_range,
)
kpis = calculate_kpis(filtered)

if filtered.empty:
    st.warning("Nenhum respondente corresponde aos filtros selecionados. Ajuste os filtros para continuar.")
    st.stop()

st.markdown('<div class="section-label">VISÃO ATUAL</div><div class="section-title">Indicadores principais</div>', unsafe_allow_html=True)
metric_columns = st.columns(5)
metric_columns[0].metric("Respondentes", f"{kpis['respondents']}", f"{kpis['respondents'] - quality.clean_rows:+d} vs. base")
metric_columns[1].metric(
    "Renda média",
    format_brl(kpis["average_income"]),
    brl_delta(kpis["average_income"], baseline_kpis["average_income"]),
)
metric_columns[2].metric("Satisfação média", f"{kpis['average_satisfaction']:.1f} / 5")
metric_columns[3].metric("Satisfeitos", f"{kpis['satisfied_pct']:.0f}%")
metric_columns[4].metric("Recomendariam", f"{kpis['recommend_pct']:.0f}%")

tab_overview, tab_profiles, tab_satisfaction, tab_lookup, tab_audit = st.tabs(
    ["Visão executiva", "Perfis e renda", "Satisfação", "Consulta por ID", "Auditoria"]
)

with tab_overview:
    st.markdown("### O que os dados estão dizendo")
    for insight in generate_insights(filtered):
        st.markdown(f'<div class="insight-card">{insight}</div>', unsafe_allow_html=True)

    left, right = st.columns(2)
    with left:
        income_age = (
            filtered.groupby("Faixa_Etária", observed=True)["Renda_Mensal"]
            .mean()
            .reindex(AGE_ORDER)
            .dropna()
            .reset_index()
        )
        fig = px.line(
            income_age,
            x="Faixa_Etária",
            y="Renda_Mensal",
            markers=True,
            title="Renda média por faixa etária",
            labels={"Faixa_Etária": "Faixa etária", "Renda_Mensal": "Renda média"},
        )
        fig.update_traces(line=dict(color=BLUE, width=4), marker=dict(size=11, color=CYAN))
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(
            chart_layout(fig, legend=False),
            config={"displayModeBar": False, "responsive": True},
        )

    with right:
        satisfaction_gender = (
            filtered.groupby(["Satisfação_Produto", "Gênero"], observed=True)
            .size()
            .rename("Respondentes")
            .reset_index()
        )
        fig = px.bar(
            satisfaction_gender,
            x="Satisfação_Produto",
            y="Respondentes",
            color="Gênero",
            barmode="group",
            title="Distribuição da satisfação por gênero",
            color_discrete_map={"Feminino": BLUE, "Masculino": ORANGE},
            labels={"Satisfação_Produto": "Nota de satisfação"},
            text_auto=True,
        )
        st.plotly_chart(
            chart_layout(fig),
            config={"displayModeBar": False, "responsive": True},
        )

    left, right = st.columns([1.05, 0.95])
    with left:
        income_status = (
            filtered.groupby("Status_Satisfação", observed=True)["Renda_Mensal"]
            .mean()
            .reindex(STATUS_ORDER)
            .dropna()
            .reset_index()
        )
        fig = px.bar(
            income_status,
            x="Status_Satisfação",
            y="Renda_Mensal",
            color="Status_Satisfação",
            title="Renda média por status de satisfação",
            color_discrete_map={"Satisfeito": GREEN, "Insatisfeito": ORANGE},
            labels={"Status_Satisfação": "Status", "Renda_Mensal": "Renda média"},
            text_auto=".2s",
        )
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(
            chart_layout(fig, legend=False),
            config={"displayModeBar": False, "responsive": True},
        )
    with right:
        status_counts = filtered["Status_Satisfação"].value_counts().reset_index()
        status_counts.columns = ["Status", "Respondentes"]
        fig = px.pie(
            status_counts,
            names="Status",
            values="Respondentes",
            hole=0.62,
            title="Composição da satisfação",
            color="Status",
            color_discrete_map={"Satisfeito": GREEN, "Insatisfeito": ORANGE},
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(
            chart_layout(fig, legend=False),
            config={"displayModeBar": False, "responsive": True},
        )

with tab_profiles:
    left, right = st.columns(2)
    with left:
        fig = px.scatter(
            filtered,
            x="Idade",
            y="Renda_Mensal",
            color="Status_Satisfação",
            size="Satisfação_Produto",
            size_max=18,
            title="Idade, renda e satisfação",
            color_discrete_map={"Satisfeito": GREEN, "Insatisfeito": ORANGE},
            hover_data=["ID_Respondente", "Gênero", "Satisfação_Produto"],
            labels={
                "Renda_Mensal": "Renda mensal",
                "Status_Satisfação": "Status",
                "Satisfação_Produto": "Nota",
            },
        )
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(
            chart_layout(fig),
            config={"displayModeBar": False, "responsive": True},
        )
    with right:
        fig = px.box(
            filtered,
            x="Gênero",
            y="Renda_Mensal",
            color="Gênero",
            points="all",
            title="Distribuição de renda por gênero",
            color_discrete_map={"Feminino": BLUE, "Masculino": ORANGE},
            labels={"Renda_Mensal": "Renda mensal"},
        )
        fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
        st.plotly_chart(
            chart_layout(fig, legend=False),
            config={"displayModeBar": False, "responsive": True},
        )

    st.markdown("### Base filtrada")
    table = export_view(filtered).rename(
        columns={
            "ID_Respondente": "ID",
            "Renda_Mensal": "Renda mensal",
            "Satisfação_Produto": "Satisfação",
            "Recomendaria_Produto": "Recomendaria",
            "Faixa_Etária": "Faixa etária",
            "Status_Satisfação": "Status",
        }
    )
    st.dataframe(
        table,
        width="stretch",
        hide_index=True,
        column_config={
            "Renda mensal": st.column_config.NumberColumn(format="R$ %.2f"),
            "Satisfação": st.column_config.ProgressColumn(min_value=0, max_value=5, format="%d / 5"),
        },
    )

with tab_satisfaction:
    left, right = st.columns([1.1, 0.9])
    with left:
        recommendation = (
            filtered.groupby(["Satisfação_Produto", "Recomendaria_Produto"], observed=True)
            .size()
            .rename("Respondentes")
            .reset_index()
        )
        fig = px.bar(
            recommendation,
            x="Satisfação_Produto",
            y="Respondentes",
            color="Recomendaria_Produto",
            barmode="stack",
            title="Recomendação por nota de satisfação",
            color_discrete_map={"Sim": GREEN, "Não": RED},
            labels={"Satisfação_Produto": "Nota", "Recomendaria_Produto": "Recomendaria"},
            text_auto=True,
        )
        st.plotly_chart(
            chart_layout(fig),
            config={"displayModeBar": False, "responsive": True},
        )
    with right:
        correlation = calculate_correlation(filtered)
        correlation_text = "Indisponível" if correlation is None else f"{correlation:.2f}"
        st.markdown(
            f"""
            <div class="profile-card">
              <div class="profile-id">RELAÇÃO ESTATÍSTICA</div>
              <div class="profile-name">Correlação: {correlation_text}</div>
              <p>Quanto mais próximo de 1, mais forte é a relação positiva entre renda e satisfação no recorte.</p>
              <span class="status-pill status-ok">Leitura: relação positiva</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption("Correlação de Pearson; descreve associação e não comprova causalidade.")

    satisfaction_summary = (
        filtered.groupby("Satisfação_Produto", observed=True)
        .agg(
            Respondentes=("ID_Respondente", "nunique"),
            Renda_média=("Renda_Mensal", "mean"),
            Recomendação=("Recomendaria_Flag", "mean"),
        )
        .reset_index()
    )
    satisfaction_summary["Recomendação"] *= 100
    st.markdown("### Resumo por nota")
    st.dataframe(
        satisfaction_summary,
        width="stretch",
        hide_index=True,
        column_config={
            "Satisfação_Produto": st.column_config.NumberColumn("Nota", format="%d"),
            "Renda_média": st.column_config.NumberColumn("Renda média", format="R$ %.2f"),
            "Recomendação": st.column_config.ProgressColumn("Recomendação", min_value=0, max_value=100, format="%.0f%%"),
        },
    )

with tab_lookup:
    st.markdown("### Consulta individual de respondente")
    st.caption("Selecione um ID para visualizar o perfil completo sem procurar manualmente na base.")
    selected_id = st.selectbox(
        "ID do respondente",
        options=filtered["ID_Respondente"].astype(int).tolist(),
        format_func=lambda value: f"Respondente #{value:03d}",
    )
    respondent = filtered.loc[filtered["ID_Respondente"].eq(selected_id)].iloc[0]
    status_class = "status-ok" if respondent["Status_Satisfação"] == "Satisfeito" else "status-warn"

    profile, metrics = st.columns([1.15, 1.85])
    with profile:
        st.markdown(
            f"""
            <div class="profile-card">
              <div class="profile-id">RESPONDENTE #{int(respondent['ID_Respondente']):03d}</div>
              <div class="profile-name">{respondent['Gênero']} · {int(respondent['Idade'])} anos</div>
              <span class="status-pill {status_class}">{respondent['Status_Satisfação']}</span>
              <p style="margin-top:16px;color:#64748B">Faixa etária: <b>{respondent['Faixa_Etária']}</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with metrics:
        cols = st.columns(3)
        cols[0].metric("Renda mensal", format_brl(respondent["Renda_Mensal"]))
        cols[1].metric("Satisfação", f"{int(respondent['Satisfação_Produto'])} / 5")
        cols[2].metric("Recomendaria", respondent["Recomendaria_Produto"])

with tab_audit:
    st.markdown("### Auditoria e qualidade dos dados")
    cols = st.columns(4)
    cols[0].metric("Registros brutos", quality.raw_rows)
    cols[1].metric("Duplicatas removidas", quality.duplicate_rows)
    cols[2].metric("Registros válidos", quality.clean_rows)
    cols[3].metric("Valores ausentes", quality.missing_values)

    steps = [
        ("01", "Validação do esquema", "6 colunas obrigatórias conferidas"),
        ("02", "Deduplicação", f"{quality.duplicate_rows} IDs repetidos removidos"),
        ("03", "Enriquecimento", "Faixa etária e status criados"),
        ("04", "Controle final", f"{quality.unique_ids} IDs únicos e sem ausências"),
    ]
    step_cols = st.columns(4)
    for column, (number, title, detail) in zip(step_cols, steps):
        column.markdown(
            f'<div class="audit-step"><span class="audit-ok">ETAPA {number}</span><br><b>{title}</b><br><small>{detail}</small></div>',
            unsafe_allow_html=True,
        )

    with st.expander("Ver regras de transformação"):
        st.code(
            """1. Remover duplicatas pelo ID_Respondente, mantendo o primeiro registro.
2. Faixa etária: 20–29, 30–39 e 40–49 anos.
3. Status: satisfação >= 4 = Satisfeito; abaixo de 4 = Insatisfeito.
4. Calcular indicadores somente após a limpeza da base.""",
            language="text",
        )

    csv_data = export_view(filtered).to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Baixar dados filtrados (.csv)",
        data=csv_data,
        file_name="market_pulse_dados_filtrados.csv",
        mime="text/csv",
        width="stretch",
    )

st.markdown(
    '<div class="footer">Market Pulse · Projeto demonstrativo de Data Viz e Market Research</div>',
    unsafe_allow_html=True,
)
