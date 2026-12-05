import altair as alt
import pandas as pd
import streamlit as st

from automate_scope.labels import TEXT
from automate_scope.scoring import (DEFAULT_SETTINGS, INPUT_TYPES, build_markdown_report,
                                    score_processes, summary, validate_processes)

st.set_page_config(page_title="AutomateScope | Automation priorities", page_icon="⚙️", layout="wide")

lang = st.sidebar.radio("Language / Sprache", ["Deutsch", "English"], horizontal=True)
T = TEXT["de" if lang == "Deutsch" else "en"]

st.title("⚙️ AutomateScope")
st.caption(T["subtitle"])
st.warning(T["warning"])

# ---------- 1. Data ----------
uploaded = st.file_uploader(T["upload"], type=["csv"])
if uploaded:
    try:
        source = pd.read_csv(uploaded)
    except Exception as exc:
        st.error(f"Could not read CSV: {exc}")
        st.stop()
else:
    st.info(T["using_sample"])
    source = pd.read_csv("data/sample_processes.csv")

st.subheader(T["step1"])
processes = st.data_editor(
    source,
    num_rows="dynamic",
    width="stretch",
    hide_index=True,
    column_config={
        "input_type": st.column_config.SelectboxColumn(options=INPUT_TYPES),
        "rule_based": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
        "data_digital": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
        "exceptions": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
        "error_rate_pct": st.column_config.NumberColumn(min_value=0, max_value=100),
    },
)

# ---------- 2. Assumptions ----------
st.sidebar.header(T["step2"])
settings = {
    "hourly_cost_eur": st.sidebar.number_input(T["hourly"], 10.0, 200.0, DEFAULT_SETTINGS["hourly_cost_eur"], 1.0),
    "automation_share": st.sidebar.slider(T["share"], 0.1, 1.0, DEFAULT_SETTINGS["automation_share"], 0.05),
    "rework_minutes": st.sidebar.number_input(T["rework"], 0.0, 240.0, DEFAULT_SETTINGS["rework_minutes"], 1.0),
    "build_cost_per_hour_eur": st.sidebar.number_input(T["build_rate"], 0.0, 300.0, DEFAULT_SETTINGS["build_cost_per_hour_eur"], 5.0),
    "running_cost_eur_per_month": st.sidebar.number_input(T["running"], 0.0, 5000.0, DEFAULT_SETTINGS["running_cost_eur_per_month"], 10.0),
    "value_weight_savings": DEFAULT_SETTINGS["value_weight_savings"],
}

problems = validate_processes(processes)
if problems:
    st.error(T["errors"])
    for p in problems:
        st.write(f"- {p}")
    st.stop()

scored = score_processes(processes, settings)
k = summary(scored)

# ---------- 3. Results ----------
st.subheader(T["step3"])
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(T["k_processes"], k["processes"])
c2.metric(T["k_hours"], f"{k['manual_hours_per_month']:,.0f}")
c3.metric(T["k_saved"], f"{k['potential_hours_saved_per_year']:,.0f}")
c4.metric(T["k_eur"], f"€ {k['potential_savings_eur_per_year']:,.0f}")
c5.metric(T["k_quick"], k["quick_wins"])

group_colors = alt.Scale(domain=["Quick win", "Big bet", "Fill-in", "Not now"],
                         range=["#2E7D4F", "#2A7F8F", "#C9A227", "#9AA5B1"])

left, right = st.columns([3, 2])
with left:
    st.markdown(f"#### {T['matrix']}")
    st.caption(T["matrix_help"])
    points = alt.Chart(scored).mark_circle(opacity=0.8).encode(
        x=alt.X("feasibility_score:Q", title="Feasibility / Umsetzbarkeit", scale=alt.Scale(domain=[0, 100])),
        y=alt.Y("value_score:Q", title="Value / Nutzen", scale=alt.Scale(domain=[0, 100])),
        size=alt.Size("savings_eur_per_year:Q", legend=None, scale=alt.Scale(range=[60, 900])),
        color=alt.Color("priority_group:N", scale=group_colors, title=None),
        tooltip=["process_name", "department", "priority_group",
                 alt.Tooltip("savings_eur_per_year:Q", format=",.0f"),
                 "payback_months", "suggested_tool"],
    )
    rule_x = alt.Chart(pd.DataFrame({"x": [50]})).mark_rule(strokeDash=[4, 4], color="gray").encode(x="x:Q")
    rule_y = alt.Chart(pd.DataFrame({"y": [50]})).mark_rule(strokeDash=[4, 4], color="gray").encode(y="y:Q")
    st.altair_chart((points + rule_x + rule_y).properties(height=380), width="stretch")
with right:
    st.markdown(f"#### {T['by_dept']}")
    by_dept = scored.groupby("department", as_index=False)["savings_eur_per_year"].sum()
    bars = alt.Chart(by_dept).mark_bar(color="#2A7F8F").encode(
        x=alt.X("savings_eur_per_year:Q", title="EUR / year"),
        y=alt.Y("department:N", sort="-x", title=None),
        tooltip=["department", alt.Tooltip("savings_eur_per_year:Q", format=",.0f")],
    )
    st.altair_chart(bars.properties(height=380), width="stretch")

st.markdown(f"#### {T['ranking']}")
show = ["process_name", "department", "priority_group", "priority_score", "value_score",
        "feasibility_score", "hours_per_month", "savings_eur_per_year", "build_cost_eur",
        "payback_months", "suggested_tool"]
st.dataframe(scored[show], width="stretch", hide_index=True,
             column_config={"savings_eur_per_year": st.column_config.NumberColumn(format="€ %.0f"),
                            "build_cost_eur": st.column_config.NumberColumn(format="€ %.0f")})

with st.expander(T["how"]):
    st.markdown(T["how_text"])

d1, d2 = st.columns(2)
d1.download_button(T["download_csv"], scored.to_csv(index=False).encode("utf-8"),
                   "automatescope_backlog.csv", "text/csv")
d2.download_button(T["download_md"], build_markdown_report(scored, settings),
                   "automatescope_report.md", "text/markdown")
