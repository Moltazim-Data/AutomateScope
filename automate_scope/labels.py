"""User interface text in English and German."""

TEXT = {
    "en": {
        "subtitle": "Which processes should we automate first? Time, money, effort and a suggested low-code tool.",
        "warning": "Prototype with synthetic example data. Results are estimates to start a discussion, not measured savings.",
        "upload": "Upload a process list (CSV)",
        "using_sample": "Showing the example process list. Upload a CSV or edit the table below.",
        "step1": "1. Process list (you can edit cells and add rows)",
        "step2": "2. Assumptions",
        "hourly": "Hourly cost (EUR)",
        "share": "Share of manual time removed",
        "rework": "Minutes to fix one error",
        "build_rate": "Build cost per hour (EUR)",
        "running": "Running cost per automation (EUR / month)",
        "step3": "3. Results",
        "k_processes": "Processes",
        "k_hours": "Manual hours / month",
        "k_saved": "Hours saved / year",
        "k_eur": "Potential savings / year",
        "k_quick": "Quick wins",
        "matrix": "Priority matrix: value vs. feasibility",
        "matrix_help": "Top right = quick wins. Bubble size = savings per year.",
        "ranking": "Ranked automation backlog",
        "by_dept": "Savings potential by department",
        "x_feas": "Feasibility", "y_value": "Value", "eur_year": "EUR / year",
        "download_csv": "Download ranked backlog (CSV)",
        "download_md": "Download report (Markdown)",
        "download_pdf": "Download report (PDF)",
        "errors": "Please fix the data first:",
        "how": "How the scores work",
        "how_text": (
            "**Value score (0-100)**: 80% yearly savings (compared with the biggest process) + 20% error rate.  \n"
            "**Feasibility score (0-100)**: clear rules 35% + digital data 30% + few exceptions 20% + few systems 15%.  \n"
            "**Priority score** = 60% value + 40% feasibility.  \n"
            "**Groups**: Quick win (value and feasibility at least 50), Big bet (high value, hard), "
            "Fill-in (easy, low value), Not now.  \n"
            "**Payback** = build cost / (monthly savings - running cost)."
        ),
    },
    "de": {
        "subtitle": "Welche Prozesse automatisieren wir zuerst? Zeit, Kosten, Aufwand und ein passendes Low-Code-Tool.",
        "warning": "Prototyp mit synthetischen Beispieldaten. Die Ergebnisse sind Schätzungen als Diskussionsbasis, keine gemessenen Einsparungen.",
        "upload": "Prozessliste hochladen (CSV)",
        "using_sample": "Beispiel-Prozessliste wird angezeigt. CSV hochladen oder Tabelle unten bearbeiten.",
        "step1": "1. Prozessliste (Zellen bearbeiten und Zeilen hinzufügen möglich)",
        "step2": "2. Annahmen",
        "hourly": "Kosten pro Stunde (EUR)",
        "share": "Anteil der eingesparten manuellen Zeit",
        "rework": "Minuten pro Fehlerkorrektur",
        "build_rate": "Entwicklungskosten pro Stunde (EUR)",
        "running": "Laufende Kosten pro Automatisierung (EUR / Monat)",
        "step3": "3. Ergebnisse",
        "k_processes": "Prozesse",
        "k_hours": "Manuelle Stunden / Monat",
        "k_saved": "Gesparte Stunden / Jahr",
        "k_eur": "Mögliche Einsparung / Jahr",
        "k_quick": "Quick Wins",
        "matrix": "Prioritäten-Matrix: Nutzen vs. Umsetzbarkeit",
        "matrix_help": "Oben rechts = Quick Wins. Blasengröße = Einsparung pro Jahr.",
        "ranking": "Priorisiertes Automatisierungs-Backlog",
        "by_dept": "Einsparpotenzial nach Abteilung",
        "x_feas": "Umsetzbarkeit", "y_value": "Nutzen", "eur_year": "EUR / Jahr",
        "download_csv": "Backlog herunterladen (CSV)",
        "download_md": "Bericht herunterladen (Markdown)",
        "download_pdf": "Bericht herunterladen (PDF)",
        "errors": "Bitte zuerst die Daten korrigieren:",
        "how": "So funktionieren die Scores",
        "how_text": (
            "**Nutzen-Score (0-100)**: 80 % Einsparung pro Jahr (im Vergleich zum größten Prozess) + 20 % Fehlerquote.  \n"
            "**Umsetzbarkeits-Score (0-100)**: klare Regeln 35 % + digitale Daten 30 % + wenige Ausnahmen 20 % + wenige Systeme 15 %.  \n"
            "**Prioritäts-Score** = 60 % Nutzen + 40 % Umsetzbarkeit.  \n"
            "**Gruppen**: Quick Win (Nutzen und Umsetzbarkeit mindestens 50), Großes Projekt (hoher Nutzen, schwer), "
            "Nebenbei (einfach, wenig Nutzen), Später.  \n"
            "**Amortisation** = Entwicklungskosten / (monatliche Einsparung - laufende Kosten)."
        ),
    },
}

# Column headers shown in the tables (the data itself keeps the English column names)
COLUMNS = {
    "en": {
        "process_id": "ID", "process_name": "Process", "department": "Department",
        "minutes_per_run": "Minutes per run", "runs_per_month": "Runs per month",
        "error_rate_pct": "Error rate %", "rule_based": "Rule-based (1-5)",
        "data_digital": "Data digital (1-5)", "exceptions": "Exceptions (1-5)",
        "systems_count": "Systems", "input_type": "Input type",
        "priority_group": "Group", "priority_score": "Priority score",
        "value_score": "Value score", "feasibility_score": "Feasibility score",
        "hours_per_month": "Hours / month", "savings_eur_per_year": "Savings / year",
        "build_cost_eur": "Build cost", "payback_months": "Payback (months)",
        "suggested_tool": "Suggested tool",
    },
    "de": {
        "process_id": "ID", "process_name": "Prozess", "department": "Abteilung",
        "minutes_per_run": "Minuten pro Durchlauf", "runs_per_month": "Durchläufe pro Monat",
        "error_rate_pct": "Fehlerquote %", "rule_based": "Regelbasiert (1-5)",
        "data_digital": "Daten digital (1-5)", "exceptions": "Ausnahmen (1-5)",
        "systems_count": "Systeme", "input_type": "Eingabeart",
        "priority_group": "Gruppe", "priority_score": "Prioritäts-Score",
        "value_score": "Nutzen-Score", "feasibility_score": "Umsetzbarkeits-Score",
        "hours_per_month": "Stunden / Monat", "savings_eur_per_year": "Einsparung / Jahr",
        "build_cost_eur": "Entwicklungskosten", "payback_months": "Amortisation (Monate)",
        "suggested_tool": "Empfohlenes Tool",
    },
}

# Priority groups as shown on screen (calculations use the English names)
GROUPS = {
    "en": {"Quick win": "Quick win", "Big bet": "Big bet", "Fill-in": "Fill-in", "Not now": "Not now"},
    "de": {"Quick win": "Quick Win", "Big bet": "Großes Projekt", "Fill-in": "Nebenbei", "Not now": "Später"},
}

# Tool suggestions in German
TOOLS_DE = {
    "Simplify the process first": "Zuerst den Prozess vereinfachen",
    "Power Apps + Power Automate": "Power Apps + Power Automate",
    "Power Automate (+ Power BI report)": "Power Automate (+ Power-BI-Bericht)",
    "Power Automate (+ AI Builder for classification)": "Power Automate (+ AI Builder zur Klassifizierung)",
    "AI Builder document processing + Power Automate": "AI Builder Dokumentverarbeitung + Power Automate",
    "Power Automate Desktop (RPA)": "Power Automate Desktop (RPA)",
    "Power Automate with connectors / API": "Power Automate mit Konnektoren / API",
}
