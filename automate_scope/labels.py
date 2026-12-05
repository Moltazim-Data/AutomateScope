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
        "download_csv": "Download ranked backlog (CSV)",
        "download_md": "Download report (Markdown)",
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
        "download_csv": "Backlog herunterladen (CSV)",
        "download_md": "Bericht herunterladen (Markdown)",
        "errors": "Bitte zuerst die Daten korrigieren:",
        "how": "So funktionieren die Scores",
        "how_text": (
            "**Nutzen-Score (0-100)**: 80 % Einsparung pro Jahr (im Vergleich zum größten Prozess) + 20 % Fehlerquote.  \n"
            "**Umsetzbarkeits-Score (0-100)**: klare Regeln 35 % + digitale Daten 30 % + wenige Ausnahmen 20 % + wenige Systeme 15 %.  \n"
            "**Prioritäts-Score** = 60 % Nutzen + 40 % Umsetzbarkeit.  \n"
            "**Gruppen**: Quick Win (Nutzen und Umsetzbarkeit mindestens 50), Big Bet (hoher Nutzen, schwer), "
            "Fill-in (einfach, wenig Nutzen), Not now (später).  \n"
            "**Amortisation** = Entwicklungskosten / (monatliche Einsparung - laufende Kosten)."
        ),
    },
}
