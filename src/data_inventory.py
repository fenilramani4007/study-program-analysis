"""Source log: every data source we used, tried or left out, in one table.

Run from the project folder:  python src/data_inventory.py

For each source: who publishes it, where it is, when we accessed it, HOW we got it (script, API, by hand,
JSON address), which script reads it, what it is used for (score, test, context, check) and its
status (used, partly used, left out, blocked). The column rows_in_output counts the rows of the processed file,
so the table also shows how much data each source gave.

Rules we followed for every source (see docs/documentation.md, section 2): robots.txt checked before any
script, an honest User-Agent naming the student project, waits between requests, no API keys or app
identities of others, no personal data (no lecturer names), raw files kept out of the public repository.

Output:
  data/processed/data_inventory.csv
  docs/data_inventory.md   the same table for the report
"""

import pandas as pd

from scoring import DATA, PROJECT_DIR

USED, PART, LEFT, BLOCKED = "used", "partly used", "left out", "blocked"

# (topic, source, publisher, url, accessed, how, script or file, output file, use, status, note)
SOURCES = [
    ("AI baseline", "Answers of GPT-6, Claude Opus 5.5, Gemini (9 runs)", "OpenAI, Anthropic, Google",
     "", "2026-12-02, 2026-12-05", "by hand (chat, web search on)", "baseline/", "", "question to check", USED,
     "all 9 runs chose Cybersecurity"),
    ("Demand", "GENESIS tables 21311-0012, 21311-0015", "Destatis", "https://www-genesis.destatis.de",
     "2026-12-02", "API with free personal token", "genesis_download.py, genesis_clean.py",
     "first_year_by_subject.csv", "score (demand)", USED, "first-years per subject 1998-2025"),
    ("Demand", "Report table 21311-13", "Destatis",
     "https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bildung-Forschung-Kultur/", "2026-12-02",
     "download", "genesis_download.py", "first_year_by_type_subject.csv", "score (demand)", USED, ""),
    ("Demand", "Report tables 21311-17, WS 2022/23-2025/26 (Master students per subject)", "Destatis",
     "https://www.destatis.de/DE/Themen/Gesellschaft-Umwelt/Bildung-Forschung-Kultur/", "2026-12-31",
     "report files already downloaded, read by script", "master_analysis.py", "master_raw.csv",
     "M.Sc. score (demand)", USED, "all students in the Master, German and international together"),
    ("Demand", "Admission statutes (Zulassungszahlsatzungen)", "TH Ingolstadt, OTH Regensburg, TH Nuernberg, "
     "OTH Amberg-Weiden", "university websites (links in admission_caps.py)", "2026-12-05", "download, read by hand",
     "admission_caps.py", "admission_caps.csv", "score (NC share)", USED, ""),
    ("Demand", "Statistical report B III 1 (WS 2019/20-2024/25)", "Bavarian statistics office",
     "https://www.statistik.bayern.de", "2026-12-18", "download of public Excel files", "bavaria_reports.py",
     "bavaria_first_years.csv", "test", USED, ""),
    ("Demand", "Statistics database statistikdaten.bayern.de", "Bavarian statistics office",
     "https://www.statistikdaten.bayern.de", "2026-12-05", "-", "-", "", "-", BLOCKED,
     "robots.txt forbids /genesis/online/; not used"),
    ("Demand", "Pageviews API, German and English Wikipedia", "Wikimedia Foundation",
     "https://wikimedia.org/api/rest_v1/metrics/pageviews", "2026-12-29", "official API, 1 request per article",
     "wikipedia_interest.py", "wikipedia_views.csv", "test", USED, "interest signal not borrowed from Informatik"),
    ("Demand", "Student numbers per programme", "15 universities (statistics, annual and accreditation reports)",
     "links in programme_intake.csv", "2026-12-06", "by hand", "data/manual/programme_intake.csv",
     "", "test", USED, "few universities publish them"),
    ("Demand", "Trends per programme", "Univ. des Saarlandes, Ruhr-Univ. Bochum, TU Dortmund",
     "links in programme_trends.csv", "2026-12-10", "by hand", "data/manual/programme_trends.csv", "",
     "evidence", USED, ""),
    ("Demand", "Forecast of first-years 2024-2035 (table annex 17.09.2025)", "KMK",
     "https://www.kmk.org/downloads-dokumente/statistik/hochschulstatistik/"
     "vorausberechnung-der-studienanfaenger-und-studierendenzahlen-2024-bis-2035.html",
     "2026-12-30", "download by hand", "kmk_demand.py", "kmk_bavaria.csv", "context", USED, ""),
    ("Demand", "Dokumentation 251, school leavers 2025-2040", "KMK",
     "https://www.kmk.org/downloads-dokumente/statistik/schulstatistik/"
     "vorausberechnung-der-schueler-und-absolventenzahlen.html", "2026-12-30", "download by hand",
     "kmk_demand.py", "kmk_bavaria.csv", "context", USED, "confirms the G9 dip in Bavaria 2025"),
    ("Demand", "Klemm (2026): Demografie und Schuelerzahlenentwicklung", "pedocs (DIPF)",
     "https://www.pedocs.de/volltexte/2026/35482/pdf/Klemm_2026_Demografie_und_Schuelerzahlenentwicklung.pdf",
     "2026-12-30", "download by hand", "-", "", "context", USED, "critical view: KMK forecasts too high"),
    ("Demand", "Press release PD26_413_21", "Destatis",
     "https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/11/PD26_413_21.html", "2026-12", "read by hand",
     "-", "", "context", USED, "Informatik first-years 2026: -4 %"),
    ("Risk", "DZHW Brief 03/2020 and 05/2022 (dropout rates)", "DZHW",
     "https://www.dzhw.eu/pdf/pub_brief/dzhw_brief_05_2022.pdf", "2026-12-30", "download, typed in by hand",
     "data/manual/dzhw_dropout.csv", "", "context", USED, "subject groups only"),
    ("Competition", "Study directory studieren-studium.com", "studieren-studium.com",
     "https://www.studieren-studium.com", "2026-12-05", "script (robots.txt checked, waits)",
     "competition_analysis.py, competition_public.py", "competition_public.csv", "score (competition)", USED, ""),
    ("Competition", "Study directory studis-online.de, today and on archive.org", "studis-online.de, Internet Archive",
     "https://www.studis-online.de", "2026-12-10", "by hand", "data/manual/programme_supply_germany.csv", "",
     "test", USED, "programmes in Germany then and now"),
    ("Competition", "13 programme pages of Bavarian universities", "universities",
     "links in competition_analysis.py", "2026-12-05", "by hand", "competition_analysis.py",
     "competition_programs.csv", "score (check)", USED, ""),
    ("Competition", "DAAD list of all degree programmes (22,565)", "DAAD (based on Hochschulkompass)",
     "https://api.daad.de/api/ajax/hsk/list/en", "2026-12-07 (collected), 2026-12-30 (used)",
     "collected by us (JSON address behind the DAAD finder; robots.txt of api.daad.de allows all, "
     "archived copy 2021)",
     "daad_programmes.py", "daad_competition.csv", "test", USED,
     "raw file not in the repo; checked against our hand count"),
    ("Competition", "DAAD programme finder, Wissenschaft weltoffen", "DAAD", "https://www.daad.de",
     "2026-12-18, 2026-12-25", "-", "-", "", "-", BLOCKED, "offline after a cyberattack on 17.12.2026"),
    ("Competition", "Hochschulkompass", "German Rectors' Conference", "https://www.hochschulkompass.de",
     "2026-12-18, 2026-12-25", "-", "-", "", "-", BLOCKED, "HTTP 503"),
    ("Competition", "Accreditation database", "Akkreditierungsrat", "https://antrag.akkreditierungsrat.de",
     "2026-12-18", "browser by hand only", "-", "", "-", LEFT,
     "robots.txt forbids /api/; list cannot be filtered by state"),
    ("Modules", "EMI timetables SS 2026, WS 2026/27", "OTH Amberg-Weiden (internal)", "", "2026-12-05",
     "PDFs, module lists only", "module_inventory.py", "modules.csv", "reuse check", USED,
     "internal; never in the repo; no lecturer names read"),
    ("Modules", "EMI module handbooks (May 2026)", "OTH Amberg-Weiden", "https://www.oth-aw.de", "2026-12-05",
     "download", "module_inventory.py", "modules.csv", "reuse check, semester plan", USED, ""),
    ("Modules", "One real curriculum per candidate (7 module handbooks)", "THI, HS Kempten, OTH Regensburg, HRW",
     "links in benchmark_download.py", "2026-12-05", "download", "benchmark_download.py, benchmark_modules.py",
     "benchmark_modules.csv", "reuse check", USED, ""),
    ("Modules", "One real Master curriculum per candidate (5 module handbooks)",
     "TH Deggendorf, HS Kempten, HS Coburg, HS Heilbronn / Univ. Heidelberg", "links in benchmark_download.py",
     "2026-12-31", "download (robots.txt checked, waits)", "data/manual/master_module_review.csv", "",
     "M.Sc. reuse check", USED, "FH Dortmund skipped: its robots.txt could not be read; no Energieinformatik Master exists"),
    ("Modules", "EMI staff page", "OTH Amberg-Weiden", "https://www.oth-aw.de", "2026-12-10", "by hand",
     "data/manual/professor_areas.csv", "", "feasibility", USED, "subject areas only, no names"),
    ("Jobs", "stellenmarkt.de job ads, one word per field", "stellenmarkt.de", "https://www.stellenmarkt.de",
     "2026-12-10, 2026-12-30", "script (robots.txt checked, waits)", "job_market.py",
     "job_market_snapshots.csv", "score (jobs, 10.12.); test (30.12.)", USED, ""),
    ("Jobs", "stellenmarkt.de, 9 other search words", "stellenmarkt.de", "https://www.stellenmarkt.de",
     "2026-12-10", "by hand", "data/manual/job_search_terms.csv", "", "test", USED, ""),
    ("Jobs", "StepStone job ads, one word per field", "StepStone", "https://www.stepstone.de/jobs/<word>",
     "2026-12-31", "by hand in the browser (robots.txt allows /jobs/<word>, but scripts get a bot check)",
     "data/manual/job_ads_other_portals.csv", "", "test", PART,
     "Energieinformatik not used: broad word matching; no scraping service used to get past the bot check"),
    ("Jobs", "Indeed", "Indeed", "https://de.indeed.com", "2026-12-31", "-", "-", "", "-", LEFT,
     "robots.txt restricts many job paths; StepStone used as the second portal instead"),
    ("Jobs", "BA job board API (jobboerse)", "Federal Employment Agency", "", "2026-12", "-", "-", "", "-", LEFT,
     "would need the app's key and identity (impersonation)"),
    ("Jobs", "Engpassanalyse 2019-2025 (table download)", "Federal Employment Agency (BA Statistik)",
     "https://statistik.arbeitsagentur.de/DE/Navigation/Statistiken/Interaktive-Statistiken/Fachkraeftebedarf/"
     "Engpassanalyse-Nav.html", "2026-12-30", "download by hand", "ba_labour_market.py",
     "ba_shortage_detail.csv", "test", USED, "Bavaria only 2024-2025; no code for IT security or games"),
    ("Jobs", "Reports 'Gemeldete Arbeitsstellen nach Berufen' 07/2019, 12/2019", "Federal Employment Agency",
     "https://statistik.arbeitsagentur.de", "2026-12-30", "download, typed in by hand",
     "data/manual/ba_engpass_report_2019.csv", "", "context", USED, "last PDF editions; later months 404"),
    ("Jobs", "Arbeitsmarkt kompakt IKT (06/2026), Blickpunkt Informatik (08/2026)", "Federal Employment Agency",
     "https://statistik.arbeitsagentur.de", "2026-12-30", "download, read by hand", "-", "", "context", USED,
     "IT job market cooling"),
    ("Jobs", "KldB 2010, revision 2020 (list of changes)", "BIBB / Federal Employment Agency",
     "https://metadaten.bibb.de", "2026-12-30", "read by hand", "-", "", "check of occupation codes", USED,
     "no own code for IT security"),
    ("Context", "OTH annual report 2024/25, 'Daten und Fakten', press release 01.10.2026", "OTH Amberg-Weiden",
     "https://www.oth-aw.de", "2026-12-06", "by hand", "-", "oth_aw_intake.csv", "check of AI claims", USED, ""),
]

COLUMNS = ["topic", "source", "publisher", "url", "accessed", "how", "script_or_file", "output", "use",
           "status", "note"]


def rows_in(output, script_or_file):
    """Rows of the processed file; for tables typed in by hand, rows of that table."""
    if output:
        path = DATA / output
    elif script_or_file.startswith("data/manual/") and script_or_file.endswith(".csv"):
        path = PROJECT_DIR / script_or_file
    else:
        return pd.NA
    return len(pd.read_csv(path, sep=None, engine="python")) if path.exists() else pd.NA


def build():
    df = pd.DataFrame(SOURCES, columns=COLUMNS)
    df["rows_in_output"] = [rows_in(o, f) for o, f in zip(df["output"], df["script_or_file"])]
    df["rows_in_output"] = df["rows_in_output"].astype("Int64")
    return df


def to_markdown(df):
    show = df[["topic", "source", "publisher", "accessed", "how", "use", "status", "rows_in_output", "note"]]
    lines = ["# Data sources (source log)", "",
             "Made by `src/data_inventory.py`. Links and scripts: `data/processed/data_inventory.csv`.", "",
             "| " + " | ".join(show.columns) + " |", "|" + "---|" * len(show.columns)]
    for _, r in show.iterrows():
        lines.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in r) + " |")
    counts = df["status"].value_counts()
    lines += ["", f"{len(df)} sources: " + ", ".join(f"{n} {s}" for s, n in counts.items()) + "."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    table = build()
    table.to_csv(DATA / "data_inventory.csv", index=False, encoding="utf-8")
    (PROJECT_DIR / "docs" / "data_inventory.md").write_text(to_markdown(table), encoding="utf-8")
    print(table[["topic", "source", "status", "rows_in_output"]].to_string(index=False))
    print("\n", table["status"].value_counts().to_string())
