"""New data (30.12.2026): skilled-worker shortage per occupation from the Federal Employment Agency (BA).

Run from the project folder:  python src/ba_labour_market.py

Why: our job criterion counts job ads on one portal on one day (job_market.py). The BA shortage analysis
(Engpassanalyse) is official, covers all of Germany, has a time series since 2019, and since 2024 also has
values for Bavaria. It is a second, independent look at "do graduates find jobs?".

Source 1: BA Statistik, Engpassanalyse (interactive statistic, table download), file epa_2025.csv,
  downloaded by hand on 30.12.2026 from
  https://statistik.arbeitsagentur.de/DE/Navigation/Statistiken/Interaktive-Statistiken/Fachkraeftebedarf/Engpassanalyse-Nav.html
  Expected at data/raw/ba/epa_2025.csv (data/raw/ is not in the repository).
  The overall score (Gesamtbewertung) is the mean of six indicators, each rated 0-3: vacancy duration,
  job seekers per vacancy, occupation-specific unemployment rate, change in the share of foreign employees,
  outflow from unemployment, wage development. BA rule: >= 2.0 shortage, 1.5 - < 2.0 under observation.
  2019-2023: Germany only, detailed occupations (4 digits). 2024-2025: also Bavaria, but only groups (3 digits).
Source 2: BA reports "Gemeldete Arbeitsstellen nach Berufen (Engpassanalyse)", Germany, July and December
  2019 (the last two PDF editions; the BA replaced them with the interactive statistic). Figures typed in by
  hand with page numbers: data/manual/ba_engpass_report_2019.csv. Shown, not scored.

Occupations: the KldB 2010 has no code for every study field, so we use the closest code (MAPPING).
  Cybersecurity: 4338 / group 433 (IT networks, administration ... "other specific activity"). IT security has
    no code of its own: the 2020 revision of the KldB (BIBB list of changes) added none, and BIBB describes IT
    security as a task of the IT network occupations (group 433). So 4338 / 433 is our closest match, a proxy.
  Games: software development (4341 / 434), a proxy: there is no code for game development.
Level: a Bachelor leads to the BA level "Spezialist" (3), so we use it; if the BA shows no value for level 3
  (too few cases) we use "Experte" (4) and say so in the column level_used. Several codes: the mean.

Output (data/processed/):
  ba_shortage.csv         one row per candidate: level 2025 and trend 2019 -> 2025 (Germany), level 2024/2025
                          (Bavaria), and the 2019 report values
  ba_shortage_detail.csv  every value used, per code, level, region and year
"""

import pandas as pd

from scoring import CANDIDATES, DATA, PROJECT_DIR

SOURCE = PROJECT_DIR / "data" / "raw" / "ba" / "epa_2025.csv"
REPORT_2019 = PROJECT_DIR / "data" / "manual" / "ba_engpass_report_2019.csv"
BAVARIA = "09000000"
LEVELS = ["3", "4"]                     # Spezialist (Bachelor), else Experte

# candidate -> (detailed occupations, 4 digits, Germany 2019-2025 ; occupation group, 3 digits, Bavaria 2024-2025)
MAPPING = {
    "Cybersecurity": (["4338"], "433"),
    "Robotics": (["2611", "2612"], "261"),        # mechatronics, automation
    "Games": (["4341"], "434"),                   # software development
    "Data Science": (["4310", "4111"], "431"),    # informatics, statistics
    "Informatik": (["4310"], "431"),
    "Medizininformatik": (["4313"], "431"),       # bio- and medical informatics: Germany, Experte only
    "Energieinformatik": (["2623", "2624"], "262"),  # energy and power plant technology, renewable energy
}


def load():
    d = pd.read_csv(SOURCE, sep=";", dtype=str)
    d = d.rename(columns={"Jahr.DESC": "year", "Beruf.BA_SCHL": "code", "Beruf.DESC": "occupation",
                          "Anforderungsniveau.BA_SCHL": "level", "Bundesland RZ.BA_SCHL": "region",
                          "Gesamtbewertung": "score", "Einstufung": "rating"})
    d["year"] = d["year"].astype(int)
    d["score"] = pd.to_numeric(d["score"].str.strip().str.replace(",", "."), errors="coerce")   # "X" or " " = missing
    d["region"] = d["region"].replace({"d3": "d"})          # Germany, groups (3 digits) in 2024/25
    d["region"] = d["region"].map(lambda r: "Germany" if r == "d" else ("Bavaria" if r == BAVARIA else r))
    return d.dropna(subset=["score"])[["year", "code", "occupation", "level", "region", "score", "rating"]]


def value(d, code, region, year, levels=LEVELS):
    """Score of one occupation: first level in `levels` that has a value. Returns (score, level) or (nan, '')."""
    for lvl in levels:
        hit = d[(d["code"] == code) & (d["region"] == region) & (d["year"] == year) & (d["level"] == lvl)]
        if len(hit):
            return hit["score"].iloc[0], lvl
    return float("nan"), ""


def trend(d, code):
    """Germany 2019 -> 2025 at the first level that has BOTH years (same level, so the change is fair)."""
    for lvl in LEVELS:
        a, _ = value(d, code, "Germany", 2019, [lvl])
        b, _ = value(d, code, "Germany", 2025, [lvl])
        if pd.notna(a) and pd.notna(b):
            return b - a, lvl
    return float("nan"), ""


def per_candidate(d):
    rows = []
    for cand in CANDIDATES:
        codes, group = MAPPING[cand]
        level25 = [value(d, c, "Germany", 2025) for c in codes]
        change = [trend(d, c) for c in codes]
        by24, l24 = value(d, group, "Bavaria", 2024)
        by25, l25 = value(d, group, "Bavaria", 2025)
        de_group, _ = value(d, group, "Germany", 2025)
        rows.append({
            "candidate": cand, "codes": "+".join(codes), "group": group,
            "germany_2025": pd.Series([v for v, _ in level25]).mean(),
            "germany_level_used": "+".join(lvl or "-" for _, lvl in level25),
            "germany_change_2019_2025": pd.Series([v for v, _ in change]).mean(),
            "change_level_used": "+".join(lvl or "-" for _, lvl in change),
            "germany_group_2025": de_group,
            "bavaria_group_2024": by24, "bavaria_group_2025": by25, "bavaria_level_used": l25 or "-",
        })
    out = pd.DataFrame(rows).set_index("candidate").round(2)
    out["bavaria_rating_2025"] = out["bavaria_group_2025"].map(rating)
    return out


def rating(score):
    if pd.isna(score):
        return ""
    return "shortage" if score >= 2.0 else ("under observation" if score >= 1.5 else "no shortage")


def detail(d):
    codes = {c for cs, _ in MAPPING.values() for c in cs} | {g for _, g in MAPPING.values()}
    keep = d[d["code"].isin(codes) & d["region"].isin(["Germany", "Bavaria"]) & d["level"].isin(LEVELS)]
    return keep.sort_values(["code", "region", "level", "year"])


def add_report_2019(out):
    """Vacancy days and unemployed per 100 vacancies, December 2019 report (3-digit groups, Germany)."""
    r = pd.read_csv(REPORT_2019, sep=";", dtype={"kldb_group": str})
    dec = r[r["report"] == "2019-12"].set_index("kldb_group")
    out["vacancy_days_2019"] = out["group"].map(dec["vacancy_days"])
    out["unemployed_per_100_vacancies_2019"] = out["group"].map(dec["unemployed_per_100_vacancies"])
    return out


if __name__ == "__main__":
    data = load()
    result = add_report_2019(per_candidate(data))
    result.to_csv(DATA / "ba_shortage.csv", encoding="utf-8")
    detail(data).to_csv(DATA / "ba_shortage_detail.csv", index=False, encoding="utf-8")
    pd.set_option("display.width", 200)
    print(result.to_string())
    print("\n  all occupations, December 2019:",
          pd.read_csv(REPORT_2019, sep=";").query("report == '2019-12' and kldb_group in ['all', 'Bayern']")[
              ["group_name", "vacancy_days", "unemployed_per_100_vacancies"]].to_string(index=False))
