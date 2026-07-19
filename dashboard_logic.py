from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pandas as pd


REQUIRED_COLUMNS = {
    "ID_Respondente",
    "Idade",
    "Gênero",
    "Renda_Mensal",
    "Satisfação_Produto",
    "Recomendaria_Produto",
}

AGE_ORDER = ["20–29 anos", "30–39 anos", "40–49 anos"]
STATUS_ORDER = ["Satisfeito", "Insatisfeito"]


@dataclass(frozen=True)
class DataQuality:
    raw_rows: int
    duplicate_rows: int
    clean_rows: int
    missing_values: int
    unique_ids: int


def prepare_data(raw: pd.DataFrame) -> tuple[pd.DataFrame, DataQuality]:
    """Validate, deduplicate and enrich the research database."""
    missing_columns = REQUIRED_COLUMNS.difference(raw.columns)
    if missing_columns:
        raise ValueError(f"Colunas ausentes: {', '.join(sorted(missing_columns))}")

    data = raw.copy()
    raw_rows = len(data)
    duplicate_rows = int(data.duplicated(subset=["ID_Respondente"], keep="first").sum())
    data = data.drop_duplicates(subset=["ID_Respondente"], keep="first").copy()

    text_columns = ["Gênero", "Recomendaria_Produto"]
    for column in text_columns:
        data[column] = data[column].astype("string").str.strip()

    numeric_columns = ["ID_Respondente", "Idade", "Renda_Mensal", "Satisfação_Produto"]
    for column in numeric_columns:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data["Faixa_Etária"] = pd.cut(
        data["Idade"],
        bins=[19, 29, 39, 49],
        labels=AGE_ORDER,
        include_lowest=True,
    ).astype("string")
    data["Status_Satisfação"] = data["Satisfação_Produto"].ge(4).map(
        {True: "Satisfeito", False: "Insatisfeito"}
    )
    data["Recomendaria_Flag"] = data["Recomendaria_Produto"].eq("Sim").astype(int)

    data = data.sort_values("ID_Respondente").reset_index(drop=True)
    quality = DataQuality(
        raw_rows=raw_rows,
        duplicate_rows=duplicate_rows,
        clean_rows=len(data),
        missing_values=int(data[list(REQUIRED_COLUMNS)].isna().sum().sum()),
        unique_ids=int(data["ID_Respondente"].nunique()),
    )
    return data, quality


def apply_filters(
    data: pd.DataFrame,
    age_groups: Iterable[str],
    genders: Iterable[str],
    statuses: Iterable[str],
    recommendations: Iterable[str],
    satisfaction_range: tuple[int, int],
) -> pd.DataFrame:
    filtered = data.copy()
    filtered = filtered[filtered["Faixa_Etária"].isin(list(age_groups))]
    filtered = filtered[filtered["Gênero"].isin(list(genders))]
    filtered = filtered[filtered["Status_Satisfação"].isin(list(statuses))]
    filtered = filtered[filtered["Recomendaria_Produto"].isin(list(recommendations))]
    filtered = filtered[
        filtered["Satisfação_Produto"].between(
            satisfaction_range[0], satisfaction_range[1], inclusive="both"
        )
    ]
    return filtered.reset_index(drop=True)


def calculate_kpis(data: pd.DataFrame) -> dict[str, float]:
    if data.empty:
        return {
            "respondents": 0,
            "average_income": 0.0,
            "average_satisfaction": 0.0,
            "satisfied_pct": 0.0,
            "recommend_pct": 0.0,
        }
    return {
        "respondents": int(data["ID_Respondente"].nunique()),
        "average_income": float(data["Renda_Mensal"].mean()),
        "average_satisfaction": float(data["Satisfação_Produto"].mean()),
        "satisfied_pct": float(data["Status_Satisfação"].eq("Satisfeito").mean() * 100),
        "recommend_pct": float(data["Recomendaria_Flag"].mean() * 100),
    }


def calculate_correlation(data: pd.DataFrame) -> float | None:
    if len(data) < 2:
        return None
    correlation = data["Satisfação_Produto"].corr(data["Renda_Mensal"])
    return None if pd.isna(correlation) else float(correlation)


def generate_insights(data: pd.DataFrame) -> list[str]:
    if data.empty:
        return ["Não há respondentes para a combinação atual de filtros."]

    age_income = data.groupby("Faixa_Etária", observed=True)["Renda_Mensal"].mean()
    best_age = age_income.idxmax()
    best_age_income = age_income.max()

    gender_recommendation = data.groupby("Gênero", observed=True)["Recomendaria_Flag"].mean()
    best_gender = gender_recommendation.idxmax()
    best_gender_pct = gender_recommendation.max() * 100

    status_income = data.groupby("Status_Satisfação", observed=True)["Renda_Mensal"].mean()
    if {"Satisfeito", "Insatisfeito"}.issubset(status_income.index):
        income_gap = status_income["Satisfeito"] - status_income["Insatisfeito"]
        income_text = (
            f"Os satisfeitos apresentam renda média {format_brl(abs(income_gap))} "
            f"{'maior' if income_gap >= 0 else 'menor'} que os insatisfeitos."
        )
    else:
        income_text = "O recorte atual não contém os dois status para comparação de renda."

    return [
        f"A faixa {best_age} lidera em renda média, com {format_brl(best_age_income)}.",
        f"{best_gender} apresenta a maior recomendação no recorte: {best_gender_pct:.0f}%.",
        income_text,
    ]


def format_brl(value: float) -> str:
    formatted = f"{value:,.2f}"
    formatted = formatted.replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {formatted}"


def export_view(data: pd.DataFrame) -> pd.DataFrame:
    columns = [
        "ID_Respondente",
        "Idade",
        "Gênero",
        "Renda_Mensal",
        "Satisfação_Produto",
        "Recomendaria_Produto",
        "Faixa_Etária",
        "Status_Satisfação",
    ]
    return data[columns].copy()
