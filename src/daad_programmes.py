"""New data (30.12.2026): competition, admission limits and English programmes from the DAAD database.

Run from the project folder:  python src/daad_programmes.py

Source: the DAAD list of all degree programmes in Germany (based on the Hochschulkompass of the German
Rectors' Conference), 22,565 programmes. DAAD has been offline since a cyberattack on 17.12.2026, so we
could not collect it ourselves: it was collected and shared by a student working on the same project
(collected on 12.12.2026; see docs/documentation.md for credit and method). It is NOT in this repository (data/raw/ is ignored);
only our counts are. Expected file: data/raw/daad/DAAD_data/daad_programmes.csv

Our own check of the data (check_against_hand_counts): every programme that we counted by hand in Bavaria
(competition_public.csv) must be found in DAAD, apart from the ones listed in NOT_IN_DAAD.

Same rules as competition_public.py, so the counts can be compared:
  - Bachelor only, on campus (no "distance studies"), public universities only (PRIVATE, checked by hand)
  - one name rule for all fields (NAME_RULE): the field must be in the programme's name. DAAD uses English
    names, so the rule has the English words as well as the German ones
  - the same programme name at the same university and city counts once. A German and an English version
    (different DAAD id, length and language, e.g. Coburg, Deggendorf) are separate offers and count twice,
    so we also count UNIVERSITIES that offer the field: a student sees Coburg as one competitor
New compared with our hand count:
  - all of Germany with the same rule (before: studis-online, public and private mixed)
  - distance from Amberg for every programme (a programme in several cities: the closest city)
  - share with an admission limit (NC) over ALL matching programmes (before: 1-4 programmes per field)
  - share of programmes taught in English (OTH has many international students)

Output (data/processed/):
  daad_competition.csv         one row per counted programme
  daad_competition_counts.csv  one row per candidate
"""

import re
from math import asin, cos, radians, sin, sqrt

import pandas as pd

from scoring import DATA, PROJECT_DIR

SOURCE = PROJECT_DIR / "data" / "raw" / "daad" / "DAAD_data" / "daad_programmes.csv"
AMBERG = (49.44, 11.86)
RADIUS_KM = 100
CANDIDATES = ["Cybersecurity", "Robotics", "Games", "Data Science", "Medizininformatik", "Energieinformatik"]

# candidate -> (the name must contain this, the name must not contain this)
# "Security" alone is not enough: DAAD has "Social Security" and "Security Management" (company security).
NAME_RULE = {
    "Cybersecurity": (r"Cyber|IT[- ]Security|Information Security|Computer Security|Security Informatics"
                      r"|[Ss]icherheit", r"Social Security"),
    "Robotics": (r"[Rr]obot", None),
    "Games": (r"^(Computer Science.*|Informatics.*|Informatik.*)?Game", None),
    "Data Science": (r"Data,? Science", None),
    "Medizininformatik": (r"Medical Informatics|Health Informatics|Medizin(ische )?[Ii]nformatik", None),
    "Energieinformatik": (r"Energy Informatics|Energieinformatik", None),
}

# Private providers among the universities with a matching programme (all 97 checked by hand, 30.12.2026;
# MUDT checked by web search: private, state-recognised, charges tuition)
PRIVATE = (r"IU International|Wilhelm Büchner|University of Europe for Applied|AKAD|Constructor University"
           r"|European Distance Learning|Media Design University|Hamburg Correspondence|Gisma"
           r"|Prävention und Gesundheitsmanagement|Berlin International University|Fachhochschule of Wedel"
           r"|Digital Business University|Leibniz FH|Macromedia|International School of Management"
           r"|University of Applied Management|\(FOM\)|XU Exponential|Munich University of Digital Technologies"
           r"|HBK\) Essen|SRH|Fresenius|accadis|CODE University")

# Hand-counted programmes that DAAD does not list (found by check_against_hand_counts, then checked by hand)
NOT_IN_DAAD = {("Data Science", "Hochschule für angewandte Wissenschaften Neu-Ulm"),   # Data Science Management
               ("Data Science", "Technische Hochschule Deggendorf")}   # only a focus of "Business computing"

# City centres in Bavaria (latitude, longitude), for the distance from Amberg
CITIES = {
    "Amberg": (49.44, 11.86), "Ansbach": (49.30, 10.57), "Aschaffenburg": (49.97, 9.15),
    "Augsburg": (48.37, 10.90), "Bamberg": (49.89, 10.89), "Bayreuth": (49.95, 11.58),
    "Benediktbeuern": (47.71, 11.40), "Campus Neuburg": (48.73, 11.18), "Cham": (49.22, 12.66),
    "Coburg": (50.26, 10.96), "Deggendorf": (48.84, 12.96), "Eichstätt": (48.89, 11.18),
    "Erlangen": (49.60, 11.00), "Freising": (48.40, 11.75), "Garching": (48.25, 11.65), "Hof": (50.31, 11.92),
    "Ingolstadt": (48.77, 11.42), "Ismaning": (48.23, 11.68), "Kempten": (47.73, 10.32),
    "Landshut": (48.54, 12.15), "Münchberg": (50.19, 11.79), "München": (48.14, 11.58),
    "Neu-Ulm": (48.39, 10.00), "Neubiberg": (48.08, 11.66), "Nürnberg": (49.45, 11.08),
    "Passau": (48.57, 13.43), "Pfarrkirchen": (48.43, 12.94), "Regensburg": (49.02, 12.10),
    "Rosenheim": (47.86, 12.12), "Schweinfurt": (50.05, 10.23), "Straubing": (48.88, 12.57),
    "Treuchtlingen": (48.96, 10.91), "Triesdorf": (49.20, 10.65), "Weiden": (49.68, 12.16),
    "Weihenstephan": (48.40, 11.73), "Würzburg": (49.79, 9.95),
}
LIMITED = ["Local admission restriction", "Nationwide admission restriction"]     # = NC


def counted_as(name):
    name = name.replace("\xad", "")                      # soft hyphens in some names
    return next((c for c, (yes, no) in NAME_RULE.items()
                 if re.search(yes, name) and not (no and re.search(no, name))), "")


def km(a, b):
    (la1, lo1), (la2, lo2) = [(radians(x), radians(y)) for x, y in (a, b)]
    h = sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def closest_km(cities, state):
    """Distance from Amberg to the closest Bavarian city of the programme (None outside Bavaria)."""
    if state != "Bavaria":
        return None
    known = [CITIES[c] for c in cities.split(", ") if c in CITIES]
    if not known:
        raise SystemExit(f"no coordinates for: {cities}")
    return round(min(km(AMBERG, c) for c in known))


def programmes():
    d = pd.read_csv(SOURCE, encoding="utf-8-sig")
    if d["id"].duplicated().any():
        raise SystemExit("duplicate DAAD ids")
    d = d[d["degree"] == "Bachelor"].copy()
    d["field"] = d["programme"].map(counted_as)
    d = d[d["field"] != ""].copy()
    d["status"] = d["university"].str.contains(PRIVATE).map({True: "private", False: "public"})
    d["distance"] = d["study_mode"].str.contains("distance studies", na=False)
    d["duplicate"] = d.duplicated(["university", "programme", "city"])
    d["km"] = [closest_km(c, s) for c, s in zip(d["city"], d["state"])]
    d["nc"] = d["admission_mode"].isin(LIMITED)
    d["counted"] = (d["status"] == "public") & ~d["distance"] & ~d["duplicate"]
    return d


def check_against_hand_counts(d):
    """Every hand-counted Bavarian programme must be in DAAD: same field, in the same city.
    (University names cannot be compared: DAAD uses English names, our hand count German ones.)"""
    from competition_levels import city as hand_city      # city of a hand-counted row, e.g. "muenchen"
    plain = lambda s: s.lower().replace("ü", "ue").replace("ö", "oe").replace("ä", "ae").replace(" ", "-")
    hand = pd.read_csv(DATA / "competition_public.csv").dropna(subset=["counted_as"])
    hand = hand[hand["counted_as"].isin(CANDIDATES)]
    bavaria = d[d["state"] == "Bavaria"]
    missing, excluded = [], []
    for _, row in hand.iterrows():
        if (row["counted_as"], row["university"]) in NOT_IN_DAAD:
            continue
        place = hand_city(row).split("-")[0]               # "kempten-allgaeu" -> "kempten"
        same = bavaria[(bavaria["field"] == row["counted_as"])
                       & bavaria["city"].map(lambda c: any(plain(x).startswith(place) for x in c.split(", ")))]
        label = f"{row['counted_as']}: {row['university']}, {row['programme']}"
        if same.empty:
            missing.append(label)
        elif not same["counted"].any():                    # in DAAD, but our rules leave it out there
            why = "distance studies" if same["distance"].all() else "private or duplicate"
            excluded.append(f"{label} -> DAAD: {same['programme'].iloc[0]} ({why})")
    print(f"check: {len(hand)} hand-counted programmes, {len(NOT_IN_DAAD)} known to be missing in DAAD")
    for e in excluded:
        print("  counted by hand, but excluded in DAAD:", e)
    return hand, missing


def main():
    d = programmes()
    hand, missing = check_against_hand_counts(d)
    if missing:
        raise SystemExit(f"hand-counted programmes not found in DAAD: {missing}")
    c = d[d["counted"]]
    out = d[d["field"] != ""][["field", "university", "programme", "city", "state", "km", "status", "distance",
                               "duplicate", "counted", "admission_mode", "nc", "english_taught", "id"]]
    out.sort_values(["field", "state", "university"]).to_csv(DATA / "daad_competition.csv", index=False,
                                                             encoding="utf-8")
    bav = c[c["state"] == "Bavaria"]
    counts = pd.DataFrame({
        "near_100km": bav[bav["km"] <= RADIUS_KM].groupby("field").size(),
        "bavaria": bav.groupby("field").size(),
        "germany": c.groupby("field").size(),
        "germany_with_private": d[~d["distance"] & ~d["duplicate"]].groupby("field").size(),
        "universities_near_100km": bav[bav["km"] <= RADIUS_KM].groupby("field")["university"].nunique(),
        "universities_bavaria": bav.groupby("field")["university"].nunique(),
        "universities_germany": c.groupby("field")["university"].nunique(),
        "hand_count_bavaria": hand.groupby("counted_as").size(),
        "nc_share_germany_pct": (100 * c.groupby("field")["nc"].mean()).round(1),
        "nc_share_bavaria_pct": (100 * bav.groupby("field")["nc"].mean()).round(1),
        "english_share_germany_pct": (100 * c.groupby("field")["english_taught"].mean()).round(1),
    }).reindex(CANDIDATES).rename_axis("candidate")
    int_cols = [col for col in counts if not col.endswith("_pct")]
    counts[int_cols] = counts[int_cols].fillna(0).astype(int)
    counts.to_csv(DATA / "daad_competition_counts.csv", encoding="utf-8")
    print(counts.to_string())
    print("\nall counted programmes in Bavaria:")
    print(bav[["field", "university", "programme", "city"]].sort_values("field").to_string(index=False))


if __name__ == "__main__":
    main()
