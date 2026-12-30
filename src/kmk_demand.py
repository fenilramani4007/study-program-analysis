"""New data (30.12.2026): will there be enough students when a new programme starts? KMK forecasts for Bavaria.

Run from the project folder:  python src/kmk_demand.py

Our demand criterion looks BACK (first-years 2019 -> 2024). A new programme would start in 2027 at the
earliest, so we also look FORWARD with the official forecasts of the Conference of Education Ministers (KMK).
This is context, NOT a score: the forecast is the same for every candidate, so it says whether students will
exist, not which programme they choose.

Sources (downloaded by hand on 30.12.2026, in data/raw/kmk/, not in the repository):
  1. KMK, "Vorausberechnung der Studienanfaenger und Studierendenzahlen 2024 bis 2035", table annex of
     17.09.2025 (2025-09-17_Tabellenanhang_neueHP.xlsx)
     https://www.kmk.org/downloads-dokumente/statistik/hochschulstatistik/vorausberechnung-der-studienanfaenger-und-studierendenzahlen-2024-bis-2035.html
     table 1.1  school leavers with a university entrance qualification (Hochschul- + Fachhochschulreife)
     table 5.1  first-years WITH A GERMAN SCHOOL CERTIFICATE (no international students) by federal state
                of the university, all universities
     table 5.3  the same, universities of applied sciences (Fachhochschulen / HAW, like OTH)
     Actual values until 2023, forecast from 2024.
  2. KMK, Dokumentation 251, "Vorausberechnung der Schueler- und Absolventenzahlen 2025 bis 2040"
     (SP2025_Tabellenwerk.xlsx, sheet A_HR = table 2.3.1 a). Newer (2025 = actual for Bavaria) and longer.
     https://www.kmk.org/downloads-dokumente/statistik/schulstatistik/vorausberechnung-der-schueler-und-absolventenzahlen.html
Known effect: Bavaria went back from 8 to 9 years of Gymnasium. The last G8 class left in 2024, the first G9
  class leaves in 2026, so 2025 has almost no Gymnasium leavers (Dok 251, notes to table 2.3: "BY (2025):
  Geringe Anzahl an Absolvierende mit Hochschulreife durch Umstellung von G8 auf G9"). 2025 is a one-off dip.
Doubt: Klemm (2026, pedocs) argues the KMK school forecasts are probably too high. We name this in the docs.

Output: data/processed/kmk_bavaria.csv   one row per year 2017-2040, Bavaria and Germany
"""

import openpyxl
import pandas as pd

from scoring import DATA, PROJECT_DIR

RAW = PROJECT_DIR / "data" / "raw" / "kmk"
FIRST_YEARS = RAW / "2025-09-17_Tabellenanhang_neueHP.xlsx"
SCHOOLS = RAW / "SP2025_Tabellenwerk.xlsx"
LAST_ACTUAL_FIRST_YEARS = 2023            # table annex: "Bis 2023 Ist, ab 2024 vorausberechnete Werte"
LAST_ACTUAL_SCHOOL_LEAVERS_BY = 2025      # Dok 251: "BY ... 2025 = Ist-Werte"


def read_table(path, sheet):
    """KMK sheets: a header row that starts with 'Jahr', then one row per year. Returns year x state."""
    rows = list(openpyxl.load_workbook(path, read_only=True, data_only=True)[sheet].iter_rows(values_only=True))
    head_at = next(i for i, r in enumerate(rows) if r and str(r[0]).strip().startswith("Jahr"))
    head = [str(h).strip() if h is not None else "" for h in rows[head_at]]
    data = {}
    for r in rows[head_at + 1:]:
        year = str(r[0]).strip()[:4] if r and r[0] is not None else ""
        if not year.isdigit():
            if data:
                break             # the next block of the sheet starts (e.g. the shares in %)
            continue
        if r[head.index("BY")] is not None:
            data[int(year)] = {"BY": r[head.index("BY")], "D": r[head.index("D")]}
    return pd.DataFrame(data).T.astype(float)


def build():
    leavers_annex = read_table(FIRST_YEARS, "1.1")
    leavers_dok251 = read_table(SCHOOLS, "A_HR")
    all_first = read_table(FIRST_YEARS, "5.1")
    fh_first = read_table(FIRST_YEARS, "5.3")
    out = pd.DataFrame({
        "school_leavers_hzb_bavaria": leavers_dok251["BY"].combine_first(leavers_annex["BY"]),
        "school_leavers_hzb_germany": leavers_dok251["D"].combine_first(leavers_annex["D"]),
        "school_leavers_source": pd.Series("Dok 251", index=leavers_dok251.index).combine_first(
            pd.Series("table annex 1.1", index=leavers_annex.index)),
        "first_years_german_hzb_bavaria": all_first["BY"],
        "first_years_german_hzb_fh_bavaria": fh_first["BY"],
        "first_years_german_hzb_fh_germany": fh_first["D"],
    }).rename_axis("year").sort_index()
    out["first_years_kind"] = ["actual" if y <= LAST_ACTUAL_FIRST_YEARS else "forecast" if y <= 2035 else ""
                               for y in out.index]
    out["school_leavers_bavaria_kind"] = ["actual" if y <= LAST_ACTUAL_SCHOOL_LEAVERS_BY else "forecast"
                                          for y in out.index]
    num = out.select_dtypes("number").columns
    out[num] = out[num].round(0).astype("Int64")
    return out


if __name__ == "__main__":
    table = build()
    table.to_csv(DATA / "kmk_bavaria.csv", encoding="utf-8")
    print(table.to_string())
    fh = table["first_years_german_hzb_fh_bavaria"]
    print(f"\n  first-years at Bavarian universities of applied sciences: 2019 {fh[2019]:,}, 2023 {fh[2023]:,}, "
          f"2025 {fh[2025]:,} (G9 dip), 2027 {fh[2027]:,}, 2035 {fh[2035]:,} "
          f"({100 * (fh[2035] / fh[2023] - 1):+.1f} % vs. 2023)")
