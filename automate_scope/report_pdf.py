"""PDF report for AutomateScope (German or English).

Page 1  Management summary: key figures, problem today, solution, next steps
Page 2  Analysis: priority matrix, savings by department, groups, assumptions
Page 3  Prioritised backlog: the full ranked table on one page, plus limitations
"""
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
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

from automate_scope.labels import GROUPS, TOOLS_DE
from automate_scope.scoring import business_case, group_overview

# ---------- colours ----------
NAVY = colors.HexColor("#1F3A5F")
TEAL = colors.HexColor("#2A7F8F")
GREEN = colors.HexColor("#2E7D4F")
RED = colors.HexColor("#B5452F")
LIGHT = colors.HexColor("#F2F5F8")
GRID = colors.HexColor("#D5DDE5")
GREY = colors.HexColor("#5B6B7B")
GROUP_HEX = {"Quick win": "#2E7D4F", "Big bet": "#2A7F8F", "Fill-in": "#C9A227", "Not now": "#9AA5B1"}

PAGE_W, PAGE_H = landscape(A4)
MARGIN = 14 * mm
CONTENT_W = PAGE_W - 2 * MARGIN

# ---------- text ----------
TXT = {
    "en": {
        "title": "AutomateScope", "subtitle": "Automation backlog report",
        "date": "Created on", "page": "Page",
        "summary": "Management summary",
        "kpi": ["Manual work today", "Cost of manual work", "Potential savings", "Quick wins", "ROI year 1 (quick wins)"],
        "kpi_sub": ["hours / month · {fte} FTE", "per year", "per year · {fte} FTE freed",
                    "{share}% of all savings", "payback Ø {pb} months"],
        "problem": "Problem today",
        "problem_lines": [
            "<b>{h} hours</b> of manual work per month in <b>{n} processes</b> – about <b>{fte} full-time employees</b>.",
            "This manual work costs about <b>{cost}</b> per year.",
            "Errors cause <b>{rh} hours</b> of rework per month (<b>{rc}</b> per year).",
            "<b>{he}</b> processes have an error rate of 10% or more.",
            "<b>{ld}</b> processes still run mostly on paper or phone.",
        ],
        "solution": "Solution",
        "solution_lines": [
            "Low-code automation could save <b>{hs} hours</b> per year (<b>{ff} FTE</b>), worth <b>{sav}</b>.",
            "Start with <b>{q} quick wins</b>: <b>{qs}</b> savings per year for <b>{qb}</b> build cost.",
            "Net benefit of the quick wins in year 1: <b>{qn}</b> (ROI <b>{roi}%</b>).",
            "The quick wins deliver <b>{share}%</b> of the total savings potential.",
            "Processes with many exceptions are simplified first, not automated.",
        ],
        "next": "Recommended next steps – top 3 quick wins",
        "next_cols": ["#", "Process", "Savings / year", "Payback", "First tool"],
        "months": "months",
        "analysis": "Analysis",
        "matrix": "Priority matrix: value vs. feasibility",
        "matrix_note": "Top right = quick wins. Bubble size = savings per year. Numbers = rank 1-3.",
        "dept": "Savings potential by department (EUR / year)",
        "groups_t": "Priority groups",
        "groups_cols": ["Group", "Processes", "Savings / year", "Build cost", "Meaning"],
        "group_meaning": {"Quick win": "High value, easy – do first", "Big bet": "High value, harder – plan as a project",
                          "Fill-in": "Easy, lower value – when there is time", "Not now": "Low value or too complex – later"},
        "assump": "Assumptions",
        "a": ["Hourly cost", "Share of manual time removed", "Minutes to fix one error",
              "Build cost per hour", "Running cost per automation / month"],
        "backlog": "Prioritised automation backlog",
        "cols": ["#", "Process", "Department", "Group", "Hours / month", "Savings / year",
                 "Build cost", "Payback (months)", "Suggested tool"],
        "x": "Feasibility", "y": "Value",
        "limits": "Limitations",
        "lim": ["Example data is synthetic. Results are estimates from inputs and assumptions, not measured savings.",
                "Scores are a simple, transparent heuristic to start a discussion with the process owner.",
                "Check data protection, licences and IT rules before building any automation. After go-live, measure real savings."],
    },
    "de": {
        "title": "AutomateScope", "subtitle": "Bericht Automatisierungs-Backlog",
        "date": "Erstellt am", "page": "Seite",
        "summary": "Management Summary",
        "kpi": ["Manuelle Arbeit heute", "Kosten manuelle Arbeit", "Mögliche Einsparung", "Quick Wins", "ROI Jahr 1 (Quick Wins)"],
        "kpi_sub": ["Stunden / Monat · {fte} VZÄ", "pro Jahr", "pro Jahr · {fte} VZÄ frei",
                    "{share} % der Einsparung", "Amortisation Ø {pb} Monate"],
        "problem": "Problem heute",
        "problem_lines": [
            "<b>{h} Stunden</b> manuelle Arbeit pro Monat in <b>{n} Prozessen</b> – etwa <b>{fte} Vollzeitstellen</b>.",
            "Diese manuelle Arbeit kostet rund <b>{cost}</b> pro Jahr.",
            "Fehler verursachen <b>{rh} Stunden</b> Nacharbeit pro Monat (<b>{rc}</b> pro Jahr).",
            "<b>{he}</b> Prozesse haben eine Fehlerquote von 10 % oder mehr.",
            "<b>{ld}</b> Prozesse laufen noch hauptsächlich auf Papier oder per Telefon.",
        ],
        "solution": "Lösung",
        "solution_lines": [
            "Low-Code-Automatisierung kann <b>{hs} Stunden</b> pro Jahr sparen (<b>{ff} VZÄ</b>), im Wert von <b>{sav}</b>.",
            "Start mit <b>{q} Quick Wins</b>: <b>{qs}</b> Einsparung pro Jahr bei <b>{qb}</b> Entwicklungskosten.",
            "Netto-Nutzen der Quick Wins im 1. Jahr: <b>{qn}</b> (ROI <b>{roi} %</b>).",
            "Die Quick Wins bringen <b>{share} %</b> des gesamten Einsparpotenzials.",
            "Prozesse mit vielen Ausnahmen werden zuerst vereinfacht, nicht automatisiert.",
        ],
        "next": "Empfohlene nächste Schritte – Top 3 Quick Wins",
        "next_cols": ["#", "Prozess", "Einsparung / Jahr", "Amortisation", "Erstes Tool"],
        "months": "Monate",
        "analysis": "Analyse",
        "matrix": "Prioritäten-Matrix: Nutzen vs. Umsetzbarkeit",
        "matrix_note": "Oben rechts = Quick Wins. Blasengröße = Einsparung pro Jahr. Zahlen = Rang 1-3.",
        "dept": "Einsparpotenzial nach Abteilung (EUR / Jahr)",
        "groups_t": "Prioritätsgruppen",
        "groups_cols": ["Gruppe", "Prozesse", "Einsparung / Jahr", "Entwicklungs-kosten", "Bedeutung"],
        "group_meaning": {"Quick win": "Hoher Nutzen, einfach – zuerst umsetzen",
                          "Big bet": "Hoher Nutzen, aufwendiger – als Projekt planen",
                          "Fill-in": "Einfach, weniger Nutzen – wenn Zeit ist",
                          "Not now": "Wenig Nutzen oder zu komplex – später"},
        "assump": "Annahmen",
        "a": ["Kosten pro Stunde", "Anteil der eingesparten manuellen Zeit", "Minuten pro Fehlerkorrektur",
              "Entwicklungskosten pro Stunde", "Laufende Kosten pro Automatisierung / Monat"],
        "backlog": "Priorisiertes Automatisierungs-Backlog",
        "cols": ["#", "Prozess", "Abteilung", "Gruppe", "Stunden / Monat", "Einsparung / Jahr",
                 "Entwicklungs-kosten", "Amortisation (Monate)", "Empfohlenes Tool"],
        "x": "Umsetzbarkeit", "y": "Nutzen",
        "limits": "Grenzen",
        "lim": ["Die Beispieldaten sind synthetisch. Die Ergebnisse sind Schätzungen aus Eingaben und Annahmen, keine gemessenen Einsparungen.",
                "Die Scores sind eine einfache, transparente Heuristik als Diskussionsbasis mit der Fachabteilung.",
                "Vor jeder Automatisierung Datenschutz, Lizenzen und IT-Vorgaben prüfen. Nach dem Go-live die echte Einsparung messen."],
    },
}


# ---------- small helpers ----------
def _num(x, lang, dec=0):
    text = f"{x:,.{dec}f}"
    if lang == "de":  # German format: 1.234,5
        text = text.replace(",", "X").replace(".", ",").replace("X", ".")
    return text


def _eur(x, lang):
    return f"€ {_num(x, lang)}"


def _style(name, **kw):
    base = dict(fontName="Helvetica", fontSize=9, leading=12, textColor=colors.black)
    base.update(kw)
    return ParagraphStyle(name, **base)


H1 = _style("h1", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=NAVY, spaceAfter=6)
H2 = _style("h2", fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=NAVY, spaceAfter=4)
BODY = _style("body", fontSize=9, leading=12.5)
SMALL = _style("small", fontSize=7.5, leading=9.5, textColor=GREY)
CELL = _style("cell", fontSize=8, leading=10)
CELL_B = _style("cellb", fontName="Helvetica-Bold", fontSize=8, leading=10)
HEAD = _style("head", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=colors.white)
KPI_NUM = _style("kpin", fontName="Helvetica-Bold", fontSize=19, leading=23, textColor=colors.white)
KPI_LAB = _style("kpil", fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white)
KPI_SUB = _style("kpis", fontSize=7.5, leading=10, textColor=colors.HexColor("#E6EEF5"))


def _grid_table(rows, widths, header_color=NAVY, zebra=True):
    t = Table(rows, colWidths=widths, repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), header_color),
          ("LINEBELOW", (0, 0), (-1, -1), 0.4, GRID),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if zebra:
        st += [("BACKGROUND", (0, i), (-1, i), LIGHT) for i in range(2, len(rows), 2)]
    t.setStyle(TableStyle(st))
    return t


def _panel(title, lines, accent):
    """A box with a coloured title bar and bullet lines."""
    rows = [[Paragraph(title, KPI_LAB)]] + [[Paragraph(f"•&nbsp;&nbsp;{line}", BODY)] for line in lines]
    t = Table(rows, colWidths=[(CONTENT_W - 6 * mm) / 2])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), accent),
        ("BACKGROUND", (0, 1), (-1, -1), LIGHT),
        ("LINEBEFORE", (0, 1), (0, -1), 3, accent),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


# ---------- charts ----------
def _png(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=200)
    plt.close(fig)
    buf.seek(0)
    return buf


def _matrix_chart(scored, t, groups):
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    ax.axvspan(50, 100, ymin=0.5, ymax=1, color="#2E7D4F", alpha=0.06)
    biggest = max(scored["savings_eur_per_year"].max(), 1)
    for g, col in GROUP_HEX.items():
        part = scored[scored["priority_group"] == g]
        if not part.empty:
            ax.scatter(part["feasibility_score"], part["value_score"],
                       s=40 + 650 * part["savings_eur_per_year"] / biggest, c=col, alpha=0.85,
                       label=groups[g], edgecolors="white", linewidths=0.8)
    for rank, (_, r) in enumerate(scored.head(3).iterrows(), 1):  # label the top 3
        ax.annotate(str(rank), (r["feasibility_score"], r["value_score"]),
                    ha="center", va="center", fontsize=7, color="white", fontweight="bold")
    ax.axvline(50, color="#9AA5B1", ls="--", lw=0.8)
    ax.axhline(50, color="#9AA5B1", ls="--", lw=0.8)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.set_xlabel(t["x"], fontsize=8); ax.set_ylabel(t["y"], fontsize=8)
    ax.tick_params(labelsize=7)
    for side in ["top", "right"]:
        ax.spines[side].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="lower left", markerscale=0.45, ncol=2)
    fig.tight_layout()
    return _png(fig)


def _dept_chart(scored, lang):
    d = scored.groupby("department")["savings_eur_per_year"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(5.0, 3.9))
    bars = ax.barh(d.index, d.values, color="#2A7F8F", height=0.6)
    for b, v in zip(bars, d.values):
        ax.text(v + d.max() * 0.01, b.get_y() + b.get_height() / 2, _eur(v, lang),
                va="center", fontsize=6.5, color="#333333")
    ax.set_xlim(0, d.max() * 1.3)
    ax.xaxis.set_visible(False)
    ax.tick_params(labelsize=7, length=0)
    for side in ["top", "right", "bottom"]:
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return _png(fig)


# ---------- page decoration ----------
def _decorate(t):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(NAVY)  # header band
        canvas.rect(0, PAGE_H - 16 * mm, PAGE_W, 16 * mm, stroke=0, fill=1)
        canvas.setFillColor(TEAL)
        canvas.rect(0, PAGE_H - 17.2 * mm, PAGE_W, 1.2 * mm, stroke=0, fill=1)
        canvas.setFillColor(colors.white)
        canvas.setFont("Helvetica-Bold", 14)
        canvas.drawString(MARGIN, PAGE_H - 10.5 * mm, t["title"])
        canvas.setFont("Helvetica", 10)
        canvas.drawString(MARGIN + 38 * mm, PAGE_H - 10.5 * mm, "|   " + t["subtitle"])
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 10.5 * mm, f"{t['date']} {date.today():%d.%m.%Y}")
        canvas.setStrokeColor(GRID)  # footer
        canvas.line(MARGIN, 10 * mm, PAGE_W - MARGIN, 10 * mm)
        canvas.setFillColor(GREY)
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(MARGIN, 6.5 * mm, "AutomateScope · github.com/Moltazim-Data/AutomateScope")
        canvas.drawRightString(PAGE_W - MARGIN, 6.5 * mm, f"{t['page']} {doc.page}")
        canvas.restoreState()
    return draw


# ---------- main ----------
def build_pdf_report(scored: pd.DataFrame, settings: dict, lang: str = "en", max_rows: int = 20) -> bytes:
    """Return the report as PDF bytes, ready for st.download_button."""
    t = TXT[lang]
    groups = GROUPS[lang]
    bc = business_case(scored, settings)
    tool = (lambda x: TOOLS_DE.get(x, x)) if lang == "de" else (lambda x: x)

    def n(x, d=0):
        return _num(x, lang, d)

    def e(x):
        return _eur(x, lang)

    story = []

    # ===== Page 1: management summary =====
    story.append(Paragraph(t["summary"], H1))
    roi = bc["quick_win_roi_year1_pct"]
    kpis = [
        (n(bc["manual_hours_per_month"]), t["kpi_sub"][0].format(fte=n(bc["manual_fte"], 1)), RED),
        (e(bc["manual_cost_eur_per_year"]), t["kpi_sub"][1], RED),
        (e(bc["savings_eur_per_year"]), t["kpi_sub"][2].format(fte=n(bc["fte_freed"], 1)), GREEN),
        (str(bc["quick_wins"]), t["kpi_sub"][3].format(share=n(bc["quick_win_share_of_savings_pct"])), TEAL),
        (f"{n(roi)} %" if roi is not None else "-",
         t["kpi_sub"][4].format(pb=n(bc["quick_win_avg_payback_months"] or 0, 1)), NAVY),
    ]
    gap = 3 * mm
    card_w = (CONTENT_W - 4 * gap) / 5
    cards = []
    for (num, sub, col), label in zip(kpis, t["kpi"]):
        c = Table([[Paragraph(label, KPI_LAB)], [Paragraph(num, KPI_NUM)], [Paragraph(sub, KPI_SUB)]],
                  colWidths=[card_w])
        c.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), col),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 3),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        cards.append(c)
    row = Table([cards], colWidths=[card_w + gap] * 4 + [card_w])
    row.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story += [row, Spacer(1, 6 * mm)]

    problem = [line.format(h=n(bc["manual_hours_per_month"]), n=len(scored), fte=n(bc["manual_fte"], 1),
                           cost=e(bc["manual_cost_eur_per_year"]), rh=n(bc["rework_hours_per_month"]),
                           rc=e(bc["rework_cost_eur_per_year"]), he=bc["high_error_processes"],
                           ld=bc["low_digital_processes"]) for line in t["problem_lines"]]
    solution = [line.format(hs=n(bc["hours_saved_per_year"]), ff=n(bc["fte_freed"], 1),
                            sav=e(bc["savings_eur_per_year"]), q=bc["quick_wins"],
                            qs=e(bc["quick_win_savings_eur_per_year"]), qb=e(bc["quick_win_build_cost_eur"]),
                            qn=e(bc["quick_win_net_year1_eur"]), roi=n(roi or 0),
                            share=n(bc["quick_win_share_of_savings_pct"])) for line in t["solution_lines"]]
    panels = Table([[_panel(t["problem"], problem, RED), _panel(t["solution"], solution, GREEN)]],
                   colWidths=[CONTENT_W / 2, CONTENT_W / 2])
    panels.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story += [panels, Spacer(1, 6 * mm)]

    quick = scored[scored["priority_group"] == "Quick win"].head(3)
    if quick.empty:
        quick = scored.head(3)
    rows = [[Paragraph(c, HEAD) for c in t["next_cols"]]]
    for i, (_, r) in enumerate(quick.iterrows(), 1):
        pb = "-" if pd.isna(r["payback_months"]) else f"{n(r['payback_months'], 1)} {t['months']}"
        rows.append([Paragraph(str(i), CELL_B), Paragraph(f"<b>{r['process_name']}</b> · {r['department']}", CELL),
                     Paragraph(e(r["savings_eur_per_year"]), CELL_B), Paragraph(pb, CELL),
                     Paragraph(tool(r["suggested_tool"]), CELL)])
    w = [8 * mm, 108 * mm, 32 * mm, 30 * mm]
    w.append(CONTENT_W - sum(w))
    story.append(KeepTogether([Paragraph(t["next"], H2), _grid_table(rows, w, header_color=GREEN)]))

    # ===== Page 2: analysis =====
    story += [PageBreak(), Paragraph(t["analysis"], H1)]
    charts = Table([[Paragraph(t["matrix"], H2), Paragraph(t["dept"], H2)],
                    [Image(_matrix_chart(scored, t, groups), width=146 * mm, height=88 * mm),
                     Image(_dept_chart(scored, lang), width=116 * mm, height=88 * mm)],
                    [Paragraph(t["matrix_note"], SMALL), ""]],
                   colWidths=[CONTENT_W * 0.56, CONTENT_W * 0.44])
    charts.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    story += [charts, Spacer(1, 3 * mm)]

    go = group_overview(scored)
    g_rows = [[Paragraph(c, HEAD) for c in t["groups_cols"]]]
    for _, r in go.iterrows():
        g = r["priority_group"]
        g_rows.append([Paragraph(f'<font color="{GROUP_HEX[g]}">■</font> {groups[g]}', CELL_B),
                       Paragraph(str(r["processes"]), CELL), Paragraph(e(r["savings_eur_per_year"]), CELL),
                       Paragraph(e(r["build_cost_eur"]), CELL), Paragraph(t["group_meaning"][g], CELL)])
    a_vals = [e(settings["hourly_cost_eur"]), f"{n(settings['automation_share'] * 100)} %",
              n(settings["rework_minutes"]), e(settings["build_cost_per_hour_eur"]),
              e(settings["running_cost_eur_per_month"])]
    a_rows = [[Paragraph(a, CELL), Paragraph(v, CELL_B)] for a, v in zip(t["a"], a_vals)]
    gt = _grid_table(g_rows, [32 * mm, 18 * mm, 28 * mm, 34 * mm, 62 * mm])
    at = Table(a_rows, colWidths=[64 * mm, 24 * mm])
    at.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.4, GRID), ("LINEABOVE", (0, 0), (-1, 0), 2, NAVY),
                            ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
                           + [("BACKGROUND", (0, i), (-1, i), LIGHT) for i in range(0, len(a_rows), 2)]))
    bottom = Table([[[Paragraph(t["groups_t"], H2), gt], [Paragraph(t["assump"], H2), at]]],
                   colWidths=[CONTENT_W - 92 * mm, 92 * mm])
    bottom.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(bottom)

    # ===== Page 3: full backlog on one page =====
    story.append(PageBreak())
    long_list = len(scored.head(max_rows)) > 14
    b_rows = [[Paragraph(c, HEAD) for c in t["cols"]]]
    for i, (_, r) in enumerate(scored.head(max_rows).iterrows(), 1):
        g = r["priority_group"]
        pb = "-" if pd.isna(r["payback_months"]) else n(r["payback_months"], 1)
        b_rows.append([Paragraph(str(i), CELL_B), Paragraph(str(r["process_name"]), CELL),
                       Paragraph(str(r["department"]), CELL),
                       Paragraph(f'<font color="{GROUP_HEX[g]}"><b>■ {groups[g]}</b></font>', CELL),
                       Paragraph(n(r["hours_per_month"]), CELL), Paragraph(e(r["savings_eur_per_year"]), CELL_B),
                       Paragraph(e(r["build_cost_eur"]), CELL), Paragraph(pb, CELL),
                       Paragraph(tool(r["suggested_tool"]), CELL)])
    widths = [x * mm for x in [7, 74, 26, 29, 17, 23, 22, 21]]
    widths.append(CONTENT_W - sum(widths))
    table = _grid_table(b_rows, widths)
    if long_list:  # tighter rows so the whole list stays on one page
        table.setStyle(TableStyle([("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    title = t["backlog"] + (f" (Top {max_rows} / {len(scored)})" if len(scored) > max_rows else f" ({len(scored)})")
    story += [KeepTogether([Paragraph(title, H1), table]), Spacer(1, 4 * mm),
              KeepTogether([Paragraph(t["limits"], H2)] + [Paragraph(f"•&nbsp;&nbsp;{x}", SMALL) for x in t["lim"]])]

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4), leftMargin=MARGIN, rightMargin=MARGIN,
                            topMargin=24 * mm, bottomMargin=14 * mm,
                            title=f"{t['title']} – {t['subtitle']}", author="AutomateScope")
    deco = _decorate(t)
    doc.build(story, onFirstPage=deco, onLaterPages=deco)
    return buf.getvalue()
