"""PDF version of the AutomateScope report (German or English)."""
from __future__ import annotations

import io
from datetime import date

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from automate_scope.labels import GROUPS, TOOLS_DE
from automate_scope.scoring import summary

NAVY = colors.HexColor("#1F3A5F")
LIGHT = colors.HexColor("#EEF3F7")
GROUP_COLORS = {"Quick win": "#2E7D4F", "Big bet": "#2A7F8F", "Fill-in": "#C9A227", "Not now": "#9AA5B1"}

PDF_TEXT = {
    "en": {
        "title": "AutomateScope – Automation backlog report",
        "created": "Created on", "kpis": "Key figures", "assumptions": "Assumptions",
        "matrix": "Priority matrix: value vs. feasibility", "top": "Top processes",
        "limits": "Limitations",
        "k": ["Processes", "Manual hours / month", "Hours saved / year",
              "Potential savings / year", "Quick wins", "Quick-win savings / year"],
        "a": ["Hourly cost", "Share of manual time removed", "Minutes to fix one error",
              "Build cost per hour", "Running cost per automation / month"],
        "cols": ["#", "Process", "Department", "Group", "Savings / year", "Payback (months)", "Suggested tool"],
        "x": "Feasibility", "y": "Value",
        "lim": ["Example data is synthetic. Results are estimates from the inputs and assumptions, not measured savings.",
                "The scores are a simple, transparent heuristic to start a discussion with the process owner.",
                "Check data protection, licences and IT rules before building any automation."],
    },
    "de": {
        "title": "AutomateScope – Bericht Automatisierungs-Backlog",
        "created": "Erstellt am", "kpis": "Kennzahlen", "assumptions": "Annahmen",
        "matrix": "Prioritäten-Matrix: Nutzen vs. Umsetzbarkeit", "top": "Top-Prozesse",
        "limits": "Grenzen",
        "k": ["Prozesse", "Manuelle Stunden / Monat", "Gesparte Stunden / Jahr",
              "Mögliche Einsparung / Jahr", "Quick Wins", "Einsparung Quick Wins / Jahr"],
        "a": ["Kosten pro Stunde", "Anteil der eingesparten manuellen Zeit", "Minuten pro Fehlerkorrektur",
              "Entwicklungskosten pro Stunde", "Laufende Kosten pro Automatisierung / Monat"],
        "cols": ["#", "Prozess", "Abteilung", "Gruppe", "Einsparung / Jahr", "Amortisation (Monate)", "Empfohlenes Tool"],
        "x": "Umsetzbarkeit", "y": "Nutzen",
        "lim": ["Die Beispieldaten sind synthetisch. Die Ergebnisse sind Schätzungen aus Eingaben und Annahmen, keine gemessenen Einsparungen.",
                "Die Scores sind eine einfache, transparente Heuristik als Diskussionsbasis mit der Fachabteilung.",
                "Vor jeder Automatisierung Datenschutz, Lizenzen und IT-Vorgaben prüfen."],
    },
}


def _num(x: float, lang: str = "en") -> str:
    text = f"{x:,.0f}"
    return text.replace(",", ".") if lang == "de" else text


def _eur(x: float, lang: str = "en") -> str:
    text = f"€ {x:,.0f}"
    return text.replace(",", ".") if lang == "de" else text  # German: 1.000 instead of 1,000


def _matrix_png(scored: pd.DataFrame, t: dict, groups: dict) -> io.BytesIO:
    fig, ax = plt.subplots(figsize=(7.5, 3.6), dpi=200)
    biggest = max(scored["savings_eur_per_year"].max(), 1)
    for g, color in GROUP_COLORS.items():
        part = scored[scored["priority_group"] == g]
        if part.empty:
            continue
        ax.scatter(part["feasibility_score"], part["value_score"],
                   s=40 + 500 * part["savings_eur_per_year"] / biggest,
                   c=color, alpha=0.8, label=groups[g], edgecolors="white", linewidths=0.5)
    ax.axvline(50, color="gray", ls="--", lw=0.8)
    ax.axhline(50, color="gray", ls="--", lw=0.8)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.set_xlabel(t["x"], fontsize=8); ax.set_ylabel(t["y"], fontsize=8)
    ax.tick_params(labelsize=7)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="center left", bbox_to_anchor=(1, 0.5), markerscale=0.5)
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close(fig)
    buf.seek(0)
    return buf


def _table(rows, widths, header=True):
    t = Table(rows, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#C9D3DD")),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("FONTSIZE", (0, 0), (-1, -1), 8)]
    if header:
        style += [("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white)]
    for i in range(1 if header else 0, len(rows)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
    t.setStyle(TableStyle(style))
    return t


def build_pdf_report(scored: pd.DataFrame, settings: dict, lang: str = "en", top_n: int = 10) -> bytes:
    """Return the report as PDF bytes, ready for st.download_button."""
    t = PDF_TEXT[lang]
    groups = GROUPS[lang]
    k = summary(scored)

    h1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=16, textColor=NAVY, leading=20)
    h2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11, textColor=NAVY, spaceBefore=8, spaceAfter=4)
    body = ParagraphStyle("b", fontName="Helvetica", fontSize=8.5, leading=11)
    cell = ParagraphStyle("c", fontName="Helvetica", fontSize=7.5, leading=9.5)
    head = ParagraphStyle("hc", parent=cell, fontName="Helvetica-Bold", textColor=colors.white)

    story = [Paragraph(t["title"], h1),
             Paragraph(f"{t['created']} {date.today():%d.%m.%Y}", body), Spacer(1, 4)]

    kpi_values = [str(k["processes"]), _num(k['manual_hours_per_month'], lang),
                  _num(k['potential_hours_saved_per_year'], lang), _eur(k["potential_savings_eur_per_year"], lang),
                  str(k["quick_wins"]), _eur(k["quick_win_savings_eur_per_year"], lang)]
    a_values = [_eur(settings["hourly_cost_eur"]), f"{settings['automation_share']:.0%}",
                f"{settings['rework_minutes']:.0f}", _eur(settings["build_cost_per_hour_eur"]),
                _eur(settings["running_cost_eur_per_month"])]
    left = [[Paragraph(t["kpis"], head), ""]] + [[Paragraph(a, cell), Paragraph(b, cell)] for a, b in zip(t["k"], kpi_values)]
    right = [[Paragraph(t["assumptions"], head), ""]] + [[Paragraph(a, cell), Paragraph(b, cell)] for a, b in zip(t["a"], a_values)]
    lt, rt = _table(left, [60, 35]), _table(right, [70, 30])
    for tb in (lt, rt):
        tb.setStyle(TableStyle([("SPAN", (0, 0), (1, 0))]))
    story += [Table([[lt, rt]], colWidths=[105 * mm, 105 * mm], style=[("VALIGN", (0, 0), (-1, -1), "TOP")])]

    story += [Paragraph(t["matrix"], h2), Image(_matrix_png(scored, t, groups), width=150 * mm, height=72 * mm)]

    rows = [[Paragraph(c, head) for c in t["cols"]]]
    for i, r in scored.head(top_n).iterrows():
        tool = TOOLS_DE.get(r["suggested_tool"], r["suggested_tool"]) if lang == "de" else r["suggested_tool"]
        payback = "-" if pd.isna(r["payback_months"]) else f"{r['payback_months']:.1f}"
        rows.append([Paragraph(str(i + 1), cell), Paragraph(str(r["process_name"]), cell),
                     Paragraph(str(r["department"]), cell), Paragraph(groups[r["priority_group"]], cell),
                     Paragraph(_eur(r["savings_eur_per_year"], lang), cell), Paragraph(payback, cell),
                     Paragraph(tool, cell)])
    story += [Paragraph(f"{t['top']} ({min(top_n, len(scored))})", h2),
              _table(rows, [8, 80, 32, 28, 28, 25, 64])]

    story += [Paragraph(t["limits"], h2)] + [Paragraph(f"• {x}", body) for x in t["lim"]]

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=14 * mm, rightMargin=14 * mm,
                            topMargin=12 * mm, bottomMargin=12 * mm, title=t["title"], author="AutomateScope")
    doc.build(story)
    return buf.getvalue()
