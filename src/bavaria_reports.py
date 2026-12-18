"""Regional check: first-year students in Bavaria per subject (winter semesters 2019/20-2024/25).

Source: Bayerisches Landesamt für Statistik, Statistischer Bericht B III 1 "Studierende an den Hochschulen
in Bayern" (one Excel file per semester, public, www.statistik.bayern.de; no robots.txt restrictions).
This is the public report, not the GENESIS database on statistikdaten.bayern.de, which forbids automated access.

Download (by hand or with curl, 4 s pause between files) into data/raw/bavaria_reports/:
    https://www.statistik.bayern.de/mam/produkte/veroffentlichungen/statistische_berichte/b3110c_<YYYY>22.xlsx
    for YYYY = 2019 ... 2024  ("22" = winter semester YYYY/YY+1)

Table 3.3 lists the ~90 largest subjects (Studienfächer). After the subject name come 18 numbers:
    all students / German students / international students, each as
    all semesters (all, women), 1st university semester (all, women), 1st subject semester (all, women).
We use the 1st university semester (Hochschulsemester): real newcomers, as in the Destatis data of step 3.

Writes data/processed/bavaria_first_years.csv and prints a comparison with Germany (Destatis).
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "bavaria_reports"
OUT = ROOT / "data" / "processed" / "bavaria_first_years.csv"
GERMANY = ROOT / "data" / "processed" / "first_year_by_subject.csv"

YEARS = range(2019, 2025)
# subject name in the Bavarian report -> (candidates it stands for, Destatis code for the Germany comparison)
SUBJECTS = {
    "Informatik": ("Informatik, Cybersecurity, Games", "SF079"),
    "Medizinische Informatik": ("Medizininformatik", "SF247"),
}
# position of the values we need among the 18 numbers after the subject name
COLS = {"all": 2, "german": 8, "international": 14}


def to_number(v):
    if isinstance(v, str) and v.strip() in {"-", "–", "."}:
        return 0
    return v


def read_year(year):
    path = RAW / f"b3110c_{year}22.xlsx"
    if not path.exists():
        raise SystemExit(f"missing {path.name}: download it first (see docstring)")
    xls = pd.ExcelFile(path)
    sheet = next(s for s in xls.sheet_names if s.replace(" ", "").replace("Tabelle", "Tab") == "Tab3.3")
    table = xls.parse(sheet, header=None)
    rows = []
    for _, row in table.iterrows():
        cells = row.tolist()
        names = [i for i, c in enumerate(cells) if isinstance(c, str) and c.strip() in SUBJECTS]
        if not names:
            continue
        name = cells[names[0]].strip()
        values = [to_number(c) for c in cells[names[0] + 1:] if not pd.isna(c)]
        if len(values) < 18:
            raise SystemExit(f"{path.name}: unexpected row for {name}: {values}")
        rows.append({"ws_year": year, "subject": name,
                     **{f"first_years_{k}": int(values[i]) for k, i in COLS.items()}})
        r = rows[-1]
        if r["first_years_german"] + r["first_years_international"] != r["first_years_all"]:
            raise SystemExit(f"{path.name}: German + international is not the total for {name}: {r}")
    found = {r["subject"] for r in rows}
    if found != set(SUBJECTS):
        raise SystemExit(f"{path.name}: subjects not found: {set(SUBJECTS) - found}")
    return rows


def pct(new, old):
    return round(100 * (new / old - 1), 1) if old else None


def main():
    bavaria = pd.DataFrame([r for y in YEARS for r in read_year(y)])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bavaria.to_csv(OUT, index=False)
    print(f"Saved: {OUT.relative_to(ROOT)}\n")
    print(bavaria.to_string(index=False), "\n")

    germany = pd.read_csv(GERMANY)
    germany = germany[germany["region"] == "Deutschland"]
    first, last = min(YEARS), max(YEARS)
    lines = []
    for subject, (stands_for, code) in SUBJECTS.items():
        b = bavaria[bavaria["subject"] == subject].set_index("ws_year")
        g = germany[germany["subject_code"] == code].pivot_table(
            index="ws_year", columns="nationality", values="first_year_students", aggfunc="sum")
        lines.append({
            "subject": subject, "stands for": stands_for,
            f"Bavaria {first}": b.loc[first, "first_years_all"], f"Bavaria {last}": b.loc[last, "first_years_all"],
            "Bavaria all %": pct(b.loc[last, "first_years_all"], b.loc[first, "first_years_all"]),
            "Bavaria German %": pct(b.loc[last, "first_years_german"], b.loc[first, "first_years_german"]),
            "Bavaria international %": pct(b.loc[last, "first_years_international"],
                                           b.loc[first, "first_years_international"]),
            "Germany German %": pct(g.loc[last, "german"], g.loc[first, "german"]),
            "Germany international %": pct(g.loc[last, "foreign"], g.loc[first, "foreign"]),
            f"international share Bavaria {last} %": round(
                100 * b.loc[last, "first_years_international"] / b.loc[last, "first_years_all"], 1),
        })
    print(f"Change of first-year students WS {first}/{first - 1999} -> WS {last}/{last - 1999}:")
    print(pd.DataFrame(lines).to_string(index=False))


if __name__ == "__main__":
    main()
