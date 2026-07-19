import pandas as pd

from dashboard_logic import (
    AGE_ORDER,
    apply_filters,
    calculate_correlation,
    calculate_kpis,
    prepare_data,
)


def load_raw():
    return pd.read_csv("data/respondentes_raw.csv")


def test_cleaning_and_enrichment():
    clean, quality = prepare_data(load_raw())
    assert quality.raw_rows == 122
    assert quality.duplicate_rows == 22
    assert quality.clean_rows == 100
    assert quality.unique_ids == 100
    assert quality.missing_values == 0
    assert clean["ID_Respondente"].is_unique


def test_expected_business_metrics():
    clean, _ = prepare_data(load_raw())
    kpis = calculate_kpis(clean)
    assert kpis["respondents"] == 100
    assert kpis["average_income"] == 3295.0
    assert kpis["satisfied_pct"] == 50.0
    assert kpis["recommend_pct"] == 50.0
    assert round(calculate_correlation(clean), 2) == 0.80


def test_filters_are_applied_together():
    clean, _ = prepare_data(load_raw())
    filtered = apply_filters(
        clean,
        age_groups=[AGE_ORDER[0]],
        genders=["Feminino"],
        statuses=["Insatisfeito"],
        recommendations=["Sim"],
        satisfaction_range=(2, 3),
    )
    assert not filtered.empty
    assert filtered["Faixa_Etária"].eq(AGE_ORDER[0]).all()
    assert filtered["Gênero"].eq("Feminino").all()
    assert filtered["Status_Satisfação"].eq("Insatisfeito").all()
