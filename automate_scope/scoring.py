"""Scoring logic for AutomateScope.

Every function here is plain pandas / Python so it can be tested without the UI
and reused in a notebook or another tool.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = [
    "process_name",
    "department",
    "minutes_per_run",
    "runs_per_month",
    "error_rate_pct",
    "rule_based",      # 1 = needs human judgement, 5 = clear fixed rules
    "data_digital",    # 1 = paper / phone, 5 = all data already digital
    "exceptions",      # 1 = almost no special cases, 5 = many special cases
    "systems_count",   # number of systems / tools the process touches
    "input_type",      # form, email, document, spreadsheet, desktop_app, system
]

INPUT_TYPES = ["form", "email", "document", "spreadsheet", "desktop_app", "system"]

DEFAULT_SETTINGS = {
    "hourly_cost_eur": 35.0,       # average loaded cost of one working hour
    "automation_share": 0.70,      # share of manual time the automation removes
    "rework_minutes": 15.0,        # minutes to fix one error by hand
    "build_cost_per_hour_eur": 60.0,
    "running_cost_eur_per_month": 100.0,  # licences, monitoring, small fixes
    "value_weight_savings": 0.8,   # value score = 80% savings + 20% error rate
}


def validate_processes(df: pd.DataFrame) -> list[str]:
    """Return a list of human-readable problems. Empty list = data is OK."""
    problems: list[str] = []
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return [f"Missing columns: {', '.join(missing)}"]
    if df.empty:
        return ["The table has no rows."]

    numeric = ["minutes_per_run", "runs_per_month", "error_rate_pct",
               "rule_based", "data_digital", "exceptions", "systems_count"]
    for col in numeric:
        values = pd.to_numeric(df[col], errors="coerce")
        if values.isna().any():
            problems.append(f"Column '{col}' has empty or non-numeric values.")
        elif (values < 0).any():
            problems.append(f"Column '{col}' has negative values.")
    for col in ["rule_based", "data_digital", "exceptions"]:
        values = pd.to_numeric(df[col], errors="coerce")
        if values.notna().all() and ((values < 1) | (values > 5)).any():
            problems.append(f"Column '{col}' must be between 1 and 5.")
    rates = pd.to_numeric(df["error_rate_pct"], errors="coerce")
    if rates.notna().all() and (rates > 100).any():
        problems.append("Column 'error_rate_pct' must be between 0 and 100.")
    unknown = sorted(set(df["input_type"].astype(str)) - set(INPUT_TYPES))
    if unknown:
        problems.append(f"Unknown input_type values: {', '.join(unknown)}. "
                        f"Allowed: {', '.join(INPUT_TYPES)}")
    return problems


def feasibility_score(rule_based: float, data_digital: float,
                      exceptions: float, systems_count: float) -> float:
    """0-100: how easy is it to automate this process with low-code?

    Clear rules and digital data make it easier. Many exceptions and many
    systems make it harder. Each 1-5 scale is converted to 0-1 first.
    """
    rules = (rule_based - 1) / 4
    digital = (data_digital - 1) / 4
    few_exceptions = (5 - exceptions) / 4
    few_systems = max(0.0, 1 - (max(systems_count, 1) - 1) / 4)  # 1 system = 1.0, 5+ = 0.0
    score = 0.35 * rules + 0.30 * digital + 0.20 * few_exceptions + 0.15 * few_systems
    return round(score * 100, 1)


def estimate_build_hours(systems_count: float, exceptions: float, input_type: str) -> float:
    """Rough build effort for a first low-code version (hours)."""
    base = {"form": 40, "spreadsheet": 24, "email": 40, "system": 48,
            "document": 80, "desktop_app": 80}.get(input_type, 48)
    return float(base + 12 * max(systems_count - 1, 0) + 10 * max(exceptions - 1, 0))


def suggest_tool(input_type: str, feasibility: float) -> str:
    """Suggest a first tool. A starting point for discussion, not a final decision."""
    if feasibility < 35:
        return "Simplify the process first"
    return {
        "form": "Power Apps + Power Automate",
        "spreadsheet": "Power Automate (+ Power BI report)",
        "email": "Power Automate (+ AI Builder for classification)",
        "document": "AI Builder document processing + Power Automate",
        "desktop_app": "Power Automate Desktop (RPA)",
        "system": "Power Automate with connectors / API",
    }.get(input_type, "Power Automate")


def classify(value: float, feasibility: float, value_cut: float = 50, feas_cut: float = 50) -> str:
    """Put each process in one of four priority groups (2x2 matrix)."""
    if value >= value_cut and feasibility >= feas_cut:
        return "Quick win"
    if value >= value_cut:
        return "Big bet"
    if feasibility >= feas_cut:
        return "Fill-in"
    return "Not now"


def score_processes(df: pd.DataFrame, settings: dict | None = None) -> pd.DataFrame:
    """Add time, money, scores, priority and a tool suggestion to each process."""
    problems = validate_processes(df)
    if problems:
        raise ValueError(" | ".join(problems))
    s = {**DEFAULT_SETTINGS, **(settings or {})}
    out = df.copy()
    num = ["minutes_per_run", "runs_per_month", "error_rate_pct",
           "rule_based", "data_digital", "exceptions", "systems_count"]
    out[num] = out[num].apply(pd.to_numeric)

    # 1) Time and money
    out["hours_per_month"] = out["minutes_per_run"] * out["runs_per_month"] / 60
    out["rework_hours_per_month"] = (out["runs_per_month"] * out["error_rate_pct"] / 100
                                     * s["rework_minutes"] / 60)
    saved_hours = (out["hours_per_month"] * s["automation_share"]
                   + out["rework_hours_per_month"] * s["automation_share"])
    out["hours_saved_per_year"] = saved_hours * 12
    out["savings_eur_per_year"] = out["hours_saved_per_year"] * s["hourly_cost_eur"]

    # 2) Effort and payback
    out["build_hours"] = [estimate_build_hours(sc, ex, it) for sc, ex, it in
                          zip(out["systems_count"], out["exceptions"], out["input_type"])]
    out["build_cost_eur"] = out["build_hours"] * s["build_cost_per_hour_eur"]
    net_monthly = out["savings_eur_per_year"] / 12 - s["running_cost_eur_per_month"]
    out["net_savings_eur_per_year"] = net_monthly * 12
    # payback is empty (NaN) when the automation never pays back
    out["payback_months"] = (out["build_cost_eur"] / net_monthly.where(net_monthly > 0)).round(1)

    # 3) Scores 0-100
    max_sav = out["savings_eur_per_year"].max()
    sav_part = out["savings_eur_per_year"] / max_sav if max_sav > 0 else 0
    err_part = out["error_rate_pct"].clip(upper=20) / 20   # 20%+ errors = full points
    w = s["value_weight_savings"]
    out["value_score"] = ((w * sav_part + (1 - w) * err_part) * 100).round(1)
    out["feasibility_score"] = [feasibility_score(r, d, e, sc) for r, d, e, sc in
                                zip(out["rule_based"], out["data_digital"],
                                    out["exceptions"], out["systems_count"])]
    out["priority_score"] = (0.6 * out["value_score"] + 0.4 * out["feasibility_score"]).round(1)

    # 4) Decision support
    out["priority_group"] = [classify(v, f) for v, f in zip(out["value_score"], out["feasibility_score"])]
    out["suggested_tool"] = [suggest_tool(it, f) for it, f in zip(out["input_type"], out["feasibility_score"])]

    for col in ["hours_per_month", "rework_hours_per_month", "hours_saved_per_year",
                "savings_eur_per_year", "net_savings_eur_per_year", "build_cost_eur"]:
        out[col] = out[col].round(1)
    return out.sort_values("priority_score", ascending=False).reset_index(drop=True)


def summary(scored: pd.DataFrame) -> dict:
    """KPIs for the top of the dashboard and the report."""
    quick = scored[scored["priority_group"] == "Quick win"]
    return {
        "processes": int(len(scored)),
        "manual_hours_per_month": round(float(scored["hours_per_month"].sum()), 1),
        "potential_hours_saved_per_year": round(float(scored["hours_saved_per_year"].sum()), 0),
        "potential_savings_eur_per_year": round(float(scored["savings_eur_per_year"].sum()), 0),
        "quick_wins": int(len(quick)),
        "quick_win_savings_eur_per_year": round(float(quick["savings_eur_per_year"].sum()), 0),
        "top_process": str(scored.iloc[0]["process_name"]) if len(scored) else None,
    }


def build_markdown_report(scored: pd.DataFrame, settings: dict, top_n: int = 10) -> str:
    k = summary(scored)
    lines = [
        "# AutomateScope - automation backlog report", "",
        f"- Processes analysed: {k['processes']}",
        f"- Manual time today: {k['manual_hours_per_month']} hours per month",
        f"- Potential time saved: {k['potential_hours_saved_per_year']:,.0f} hours per year",
        f"- Potential savings: EUR {k['potential_savings_eur_per_year']:,.0f} per year",
        f"- Quick wins: {k['quick_wins']} (EUR {k['quick_win_savings_eur_per_year']:,.0f} per year)", "",
        "## Assumptions",
        f"- Hourly cost: EUR {settings['hourly_cost_eur']}",
        f"- Share of manual time removed by automation: {settings['automation_share']:.0%}",
        f"- Minutes to fix one error: {settings['rework_minutes']}",
        f"- Build cost per hour: EUR {settings['build_cost_per_hour_eur']}",
        f"- Running cost per automation: EUR {settings['running_cost_eur_per_month']} per month", "",
        f"## Top {min(top_n, len(scored))} processes", "",
        "| # | Process | Department | Group | Savings EUR/yr | Payback (months) | Suggested tool |",
        "|---:|---|---|---|---:|---:|---|",
    ]
    for i, r in scored.head(top_n).iterrows():
        lines.append(f"| {i + 1} | {r['process_name']} | {r['department']} | {r['priority_group']} | "
                     f"{r['savings_eur_per_year']:,.0f} | {'-' if pd.isna(r['payback_months']) else r['payback_months']} | {r['suggested_tool']} |")
    lines += ["", "## Limitations",
              "- Estimates are based on the inputs and assumptions above, not measured results.",
              "- Scores are a simple, transparent heuristic to start a discussion with the process owner.",
              "- Check data protection, licences and IT rules before building any automation."]
    return "\n".join(lines) + "\n"


HOURS_PER_FTE_MONTH = 160  # one full-time employee works about 160 hours per month


def business_case(scored: pd.DataFrame, settings: dict | None = None) -> dict:
    """Problem and solution numbers for the report: cost of today vs. effect of automation."""
    s = {**DEFAULT_SETTINGS, **(settings or {})}
    quick = scored[scored["priority_group"] == "Quick win"]
    manual_h = float(scored["hours_per_month"].sum())
    rework_h = float(scored["rework_hours_per_month"].sum())
    saved_h_year = float(scored["hours_saved_per_year"].sum())
    savings = float(scored["savings_eur_per_year"].sum())
    build = float(scored["build_cost_eur"].sum())
    running = s["running_cost_eur_per_month"] * 12 * len(scored)

    q_savings = float(quick["savings_eur_per_year"].sum())
    q_build = float(quick["build_cost_eur"].sum())
    q_running = s["running_cost_eur_per_month"] * 12 * len(quick)
    q_net = q_savings - q_build - q_running

    return {
        # problem today
        "manual_hours_per_month": round(manual_h, 1),
        "manual_fte": round(manual_h / HOURS_PER_FTE_MONTH, 1),
        "manual_cost_eur_per_year": round(manual_h * 12 * s["hourly_cost_eur"], 0),
        "rework_hours_per_month": round(rework_h, 1),
        "rework_cost_eur_per_year": round(rework_h * 12 * s["hourly_cost_eur"], 0),
        "low_digital_processes": int((scored["data_digital"] <= 2).sum()),
        "high_error_processes": int((scored["error_rate_pct"] >= 10).sum()),
        # solution: all processes
        "hours_saved_per_year": round(saved_h_year, 0),
        "fte_freed": round(saved_h_year / 12 / HOURS_PER_FTE_MONTH, 1),
        "savings_eur_per_year": round(savings, 0),
        "build_cost_eur": round(build, 0),
        # solution: quick wins only (the recommended first wave)
        "quick_wins": int(len(quick)),
        "quick_win_savings_eur_per_year": round(q_savings, 0),
        "quick_win_build_cost_eur": round(q_build, 0),
        "quick_win_net_year1_eur": round(q_net, 0),
        "quick_win_roi_year1_pct": round(q_net / q_build * 100, 0) if q_build else None,
        "quick_win_share_of_savings_pct": round(q_savings / savings * 100, 0) if savings else 0,
        "quick_win_avg_payback_months": round(float(quick["payback_months"].mean()), 1) if len(quick) else None,
        "all_net_year1_eur": round(savings - build - running, 0),
    }


def group_overview(scored: pd.DataFrame) -> pd.DataFrame:
    """Count, savings and build cost per priority group (fixed order)."""
    order = ["Quick win", "Big bet", "Fill-in", "Not now"]
    g = (scored.groupby("priority_group")
         .agg(processes=("process_name", "count"),
              savings_eur_per_year=("savings_eur_per_year", "sum"),
              build_cost_eur=("build_cost_eur", "sum"))
         .reindex(order).fillna(0).reset_index())
    g["processes"] = g["processes"].astype(int)
    return g
