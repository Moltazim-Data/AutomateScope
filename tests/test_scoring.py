import math

import pandas as pd
import pytest

from automate_scope.scoring import (classify, feasibility_score, score_processes,
                                    suggest_tool, summary, validate_processes)


def one_process(**changes):
    row = {"process_name": "Test", "department": "Ops", "minutes_per_run": 6,
           "runs_per_month": 100, "error_rate_pct": 0, "rule_based": 5,
           "data_digital": 5, "exceptions": 1, "systems_count": 1, "input_type": "form"}
    row.update(changes)
    return pd.DataFrame([row])


def test_time_and_savings_are_calculated_correctly():
    # 6 min x 100 runs = 10 h per month; 70% saved = 7 h; x 12 = 84 h; x 35 EUR = 2,940 EUR
    result = score_processes(one_process())
    assert result.loc[0, "hours_per_month"] == 10
    assert result.loc[0, "hours_saved_per_year"] == 84
    assert result.loc[0, "savings_eur_per_year"] == 2940


def test_errors_add_rework_savings():
    no_errors = score_processes(one_process(error_rate_pct=0)).loc[0, "savings_eur_per_year"]
    with_errors = score_processes(one_process(error_rate_pct=10)).loc[0, "savings_eur_per_year"]
    assert with_errors > no_errors


def test_feasibility_limits():
    assert feasibility_score(5, 5, 1, 1) == 100
    assert feasibility_score(1, 1, 5, 5) == 0


def test_priority_groups():
    assert classify(80, 80) == "Quick win"
    assert classify(80, 20) == "Big bet"
    assert classify(20, 80) == "Fill-in"
    assert classify(20, 20) == "Not now"


def test_tool_suggestion():
    assert suggest_tool("desktop_app", 70) == "Power Automate Desktop (RPA)"
    assert suggest_tool("form", 20) == "Simplify the process first"


def test_payback_is_empty_when_running_cost_is_higher_than_savings():
    result = score_processes(one_process(runs_per_month=1), {"running_cost_eur_per_month": 1000})
    assert math.isnan(result.loc[0, "payback_months"])


def test_validation_finds_bad_values():
    bad = one_process(rule_based=9, input_type="fax")
    problems = validate_processes(bad)
    assert any("between 1 and 5" in p for p in problems)
    assert any("Unknown input_type" in p for p in problems)
    with pytest.raises(ValueError):
        score_processes(bad)


def test_sample_data_runs_and_is_sorted():
    result = score_processes(pd.read_csv("data/sample_processes.csv"))
    assert list(result["priority_score"]) == sorted(result["priority_score"], reverse=True)
    assert summary(result)["processes"] == 16


def test_german_sample_matches_english_sample():
    en = score_processes(pd.read_csv("data/sample_processes.csv"))
    de = score_processes(pd.read_csv("data/sample_processes_de.csv"))
    assert list(en["savings_eur_per_year"]) == list(de["savings_eur_per_year"])
    assert summary(en)["quick_wins"] == summary(de)["quick_wins"]


def test_pdf_report_is_created_in_both_languages():
    from automate_scope.report_pdf import build_pdf_report
    from automate_scope.scoring import DEFAULT_SETTINGS
    scored = score_processes(pd.read_csv("data/sample_processes_de.csv"))
    for lang in ["de", "en"]:
        pdf = build_pdf_report(scored, DEFAULT_SETTINGS, lang)
        assert pdf.startswith(b"%PDF") and len(pdf) > 10_000


def test_business_case_numbers():
    from automate_scope.scoring import business_case, group_overview
    scored = score_processes(one_process())          # 10 h/month, no errors, 1 quick win
    bc = business_case(scored)
    assert bc["manual_fte"] == round(10 / 160, 1)
    assert bc["manual_cost_eur_per_year"] == 10 * 12 * 35
    assert bc["quick_wins"] == 1
    assert bc["quick_win_share_of_savings_pct"] == 100
    groups = group_overview(scored)
    assert list(groups["priority_group"]) == ["Quick win", "Big bet", "Fill-in", "Not now"]
    assert groups["processes"].sum() == 1
