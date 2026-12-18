"""Step 4c: competition on three levels - near Amberg, in Bavaria, in Germany.

Run from the project folder (after competition_public.py):  python src/competition_levels.py

Why: the score counts programmes in Bavaria. Students also compare with universities close to home, and some
move across Germany. This shows whether the answer depends on the area we look at.

  near      public programmes within 100 km of Amberg (straight line, city centre to city centre)
  Bavaria   the same public programmes, all of Bavaria (used in the score)
  Germany   Bachelor offers on studis-online.de, public AND private, so only comparable between fields,
            not with the two other columns

Output: data/processed/competition_levels.csv
"""
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
OUT = DATA / "competition_levels.csv"
CANDIDATES = ["Cybersecurity", "Games", "Robotics", "Data Science", "Medizininformatik", "Energieinformatik"]
RADIUS_KM = 100
OTHER_RADIUSES = [60, 80, 120, 150]
AMBERG = (49.44, 11.86)

# city centres (latitude, longitude); the city is the last part of the directory address
CITIES = {
    "ansbach": (49.30, 10.57), "aschaffenburg": (49.97, 9.15), "augsburg": (48.37, 10.90),
    "bayreuth": (49.95, 11.58), "deggendorf": (48.84, 12.96), "erlangen": (49.60, 11.00),
    "ingolstadt": (48.77, 11.42), "kempten": (47.73, 10.32), "kempten-allgaeu": (47.73, 10.32),
    "muenchen": (48.14, 11.58), "neu-ulm": (48.39, 10.00), "nuernberg": (49.45, 11.08),
    "pfarrkirchen": (48.43, 12.94), "regensburg": (49.02, 12.10), "schweinfurt": (50.05, 10.23),
    "wuerzburg": (49.79, 9.95),
}
# rows whose source is not a city page of a directory
CITY_BY_UNIVERSITY = {"Universität Würzburg": "wuerzburg", "Technische Hochschule Augsburg": "augsburg"}


def km(a, b):
    (la1, lo1), (la2, lo2) = [(radians(x), radians(y)) for x, y in (a, b)]
    h = sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def city(row):
    part = row["source_url"].rstrip("/").split("/")[-1]
    found = part if part in CITIES else CITY_BY_UNIVERSITY.get(row["university"])
    if not found:
        raise SystemExit(f"no city for: {row['university']} ({row['source_url']})")
    return found


def programmes():
    p = pd.read_csv(DATA / "competition_public.csv")
    p = p[p["counted_as"].isin(CANDIDATES)].copy()
    p["city"] = p.apply(city, axis=1)
    p["km"] = p["city"].map(lambda c: round(km(AMBERG, CITIES[c])))
    return p


def near(p, radius):
    return p[p["km"] <= radius].groupby("counted_as").size().reindex(CANDIDATES).fillna(0).astype(int)


def main():
    p = programmes()
    bavaria = pd.read_csv(DATA / "competition_public_counts.csv").set_index("candidate")["public_programmes"]
    counted = p.groupby("counted_as").size().reindex(CANDIDATES).fillna(0).astype(int)
    if not counted.equals(bavaria.reindex(CANDIDATES).astype(int).rename(None)):
        raise SystemExit("programmes per field do not match competition_public_counts.csv")
    supply = pd.read_csv(ROOT / "data" / "manual" / "programme_supply_germany.csv", sep=";")
    germany = supply.sort_values("date").groupby("candidate")["bachelor_offers"].last()
    out = pd.DataFrame({
        "near_100km": near(p, RADIUS_KM), "bavaria": counted, "germany_all_providers": germany.reindex(CANDIDATES),
        "nearest_km": p.groupby("counted_as")["km"].min().reindex(CANDIDATES).astype("Int64"),
    }).rename_axis("candidate")
    out.to_csv(OUT, encoding="utf-8")
    print(out.to_string())
    print("\nOther radiuses around Amberg:")
    print(pd.DataFrame({f"{r} km": near(p, r) for r in sorted(OTHER_RADIUSES + [RADIUS_KM])}).to_string())
    print("\nProgrammes within 120 km:")
    print(p[p["km"] <= 120].sort_values(["counted_as", "km"])[["counted_as", "university", "programme", "km"]]
          .to_string(index=False))


if __name__ == "__main__":
    main()
