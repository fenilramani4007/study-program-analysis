"""New (31.12.2026): the same method for a Master programme (M.Sc.) instead of a Bachelor.

Run from the project folder (after scoring.py and benchmark_download.py):  python src/master_analysis.py

The official task allows a B.Sc. or an M.Sc. Our main result (B.Sc., fixed on 10.12.2026) stays unchanged;
this script asks: with the same three criteria and the same rules, which Master would be best for EMI?
The rules below were written BEFORE the Master results were computed.

Candidates: the same 6 (Informatik only as a comparison).

Demand (Destatis, statistical reports "Statistik der Studierenden" WS 2022/23 - WS 2025/26, table 21311-17):
  a) change of Master students at universities of applied sciences (FH/HAW) per proxy subject,
     WS 2022/23 -> WS 2025/26 (the reports have no older years; no G9 effect, because Master students
     already have a Bachelor). Same proxies as demand_analysis.py; "Elektronische Energietechnik" is not in
     table 21311-17, so Energieinformatik uses "Regenerative Energien" only.
     Limits: ALL students in the Master (not first-years) and German + international together (the table
     has no nationality). So it measures the size trend of the Master market, much of it international.
  b) share of public, on-campus Master programmes in Germany with an admission limit (NC), DAAD list.
  demand = mean of the rank scores of a) and b), as in scoring.py.
Jobs: the same job ads as the B.Sc. score (job_market.csv, stellenmarkt.de, 10.12.2026): a job ad rarely
  says Bachelor or Master. Test: BA shortage score at the Master level ("Experte", level 4).
Competition: public, on-campus Master programmes in Bavaria with the field in the name (DAAD list,
  07.12.2026), same name rule and private list as daad_programmes.py, plus:
  - "Cyber-Physical" is not Cybersecurity (found in the Master list: "Mechatronic and Cyber-Physical Systems")
  - private providers that only appear among Masters (checked by hand 31.12.2026): HDBW, Frankfurt School,
    Hertie School, Kühne Logistics University, NBS
  - Bundeswehr University Munich is left out: only for officers, not open to other students
  - Masters only for working people (part time, no full-time option) are left out, like distance studies
Reuse check: one real Master curriculum per candidate (benchmark_download.py, MASTER_BENCHMARKS), reviewed
  module by module against EMI's MASTER modules (data/manual/master_module_review.csv). Same rule as the
  B.Sc.: only core modules (compulsory, or the specialisation closest to EMI), no thesis, seminar or project.
  Only EMI Master modules count: a Bachelor module is a prerequisite of a Master, not part of it.
Extra column (not scored): share of Master programmes taught in English (OTH: half of its students are
  international).

Output (data/processed/):
  master_raw.csv          one row per candidate: all raw values and their sources
  master_scores.csv       criterion scores, total, rank, reuse check
  master_tests.csv        rank of every candidate in every test (weights and data variants)
  master_competition.csv  every Master programme matched by the name rule
"""

import re

import pandas as pd

import daad_programmes as dp
from ba_labour_market import load as load_ba
from ba_labour_market import value as ba_value, MAPPING as BA_MAPPING
from scoring import (DATA, PROJECT_DIR, REUSE_MAX, REUSE_MIN, distance_score, rank_score, reuse_check, total,
                     weight_versions, WEIGHTS)

REPORTS = PROJECT_DIR / "data" / "raw" / "destatis_reports"
REVIEW = PROJECT_DIR / "data" / "manual" / "master_module_review.csv"
CANDIDATES = ["Cybersecurity", "Robotics", "Games", "Data Science", "Medizininformatik", "Energieinformatik"]
FIRST, LAST = 2022, 2025                      # WS 2022/23 and WS 2025/26
PROXIES = {                                   # Destatis subject names (table 21311-17)
    "Informatik": ["Informatik"],
    "Cybersecurity": ["Informatik"],
    "Games": ["Informatik", "Medieninformatik"],
    "Data Science": ["Statistik"],
    "Robotics": ["Mechatronik"],
    "Medizininformatik": ["Medizinische Informatik"],
    "Energieinformatik": ["Regenerative Energien"],
}
NOT_CYBER = r"Cyber-?[Pp]hysical"
MORE_PRIVATE = r"Bayerischen Wirtschaft|Frankfurt School|Hertie School|Kühne Logistics|NBS Northern"
OFFICERS_ONLY = r"Bundeswehr"
POINTS = {"yes": 1, "partly": 0.5, "no": 0}


# ------------------------------------------------------------------ demand

def master_students():
    """Master students at FH/HAW and at universities per Destatis subject and winter semester."""
    rows = []
    for year in range(FIRST, LAST + 1):
        d = pd.read_excel(REPORTS / f"statistischer_bericht_studierende_WS{year}.xlsx", sheet_name="csv-21311-17")
        for col, kind in [("Studierende_Studierende_FH_Master_insgesamt", "haw"),
                          ("Studierende_Studierende_Uni_Master_insgesamt", "uni")]:
            s = pd.to_numeric(d.set_index("Studienfach_1")[col], errors="coerce")
            rows += [{"year": year, "kind": kind, "subject": k, "students": v} for k, v in s.items()]
    return pd.DataFrame(rows)


def demand(students):
    out = {}
    for cand, subjects in PROXIES.items():
        s = students[students["subject"].isin(subjects)].groupby(["kind", "year"])["students"].sum()
        missing = set(subjects) - set(students["subject"])
        if missing:
            raise SystemExit(f"subject not in table 21311-17: {missing}")
        out[cand] = {
            "haw_master_students_2022": s[("haw", FIRST)], "haw_master_students_2025": s[("haw", LAST)],
            "haw_master_change_pct": round(100 * (s[("haw", LAST)] / s[("haw", FIRST)] - 1), 1),
            "uni_master_change_pct": round(100 * (s[("uni", LAST)] / s[("uni", FIRST)] - 1), 1),
            "demand_proxy": " + ".join(subjects),
        }
    return pd.DataFrame(out).T


# ------------------------------------------------------------------ competition (DAAD)

def field_of(name):
    field = dp.counted_as(name)
    return "" if field == "Cybersecurity" and re.search(NOT_CYBER, name) else field


def master_programmes():
    d = pd.read_csv(dp.SOURCE, encoding="utf-8-sig")
    d = d[d["degree"] == "Master"].copy()
    d["field"] = d["programme"].map(field_of)
    d = d[d["field"] != ""].copy()
    mode = d["study_mode"].fillna("")
    d["status"] = "public"
    d.loc[d["university"].str.contains(dp.PRIVATE + "|" + MORE_PRIVATE), "status"] = "private"
    d.loc[d["university"].str.contains(OFFICERS_ONLY), "status"] = "officers only"
    d["distance"] = mode.str.contains("distance studies")
    d["working_people_only"] = mode.str.contains("part time") & ~mode.str.contains("full time")
    d["duplicate"] = d.duplicated(["university", "programme", "city"])
    d["km"] = [dp.closest_km(c, s) for c, s in zip(d["city"], d["state"])]
    d["nc"] = d["admission_mode"].isin(dp.LIMITED)
    d["counted"] = (d["status"] == "public") & ~d["distance"] & ~d["working_people_only"] & ~d["duplicate"]
    return d


def competition(d):
    c = d[d["counted"]]
    bav = c[c["state"] == "Bavaria"]
    return pd.DataFrame({
        "bavaria_public_masters": bav.groupby("field").size(),
        "near_100km_masters": bav[bav["km"] <= dp.RADIUS_KM].groupby("field").size(),
        "germany_public_masters": c.groupby("field").size(),
        "nc_share_germany_pct": (100 * c.groupby("field")["nc"].mean()).round(1),
        "english_share_germany_pct": (100 * c.groupby("field")["english_taught"].mean()).round(1),
    }).reindex(CANDIDATES)


# ------------------------------------------------------------------ reuse check

def reuse():
    review = pd.read_csv(REVIEW, sep=";")
    modules = pd.read_csv(DATA / "modules.csv")
    master = set(modules.loc[modules["levels"].str.contains("Master"), "module_name"])
    unknown = set(review["emi_module"].dropna()) - master
    twice = review[review["emi_module"].notna() & review.duplicated(["candidate", "emi_module"])]
    empty = review[(review["covered"] == "no") != review["emi_module"].isna()]
    if unknown or len(twice) or len(empty) or review.duplicated(["candidate", "module_name"]).any():
        raise SystemExit(f"review problem: unknown EMI Master modules {unknown}, used twice "
                         f"{twice[['candidate', 'emi_module']].values.tolist()}, wrong empty "
                         f"{empty[['candidate', 'module_name']].values.tolist()}")
    review["points"] = review["covered"].map(POINTS)
    g = review.groupby("candidate")
    return pd.DataFrame({"master_core_modules": g.size(),
                         "master_reuse_pct": (100 * g["points"].mean()).round().astype(int),
                         "master_new_modules": g["covered"].apply(lambda s: (s == "no").sum())})


# ------------------------------------------------------------------ jobs

def jobs():
    ads = pd.read_csv(DATA / "job_market.csv").set_index("candidate")["jobs_value"]
    ba = load_ba()
    experte = {c: pd.Series([ba_value(ba, code, "Germany", 2025, ["4"])[0] for code in BA_MAPPING[c][0]]).mean()
               for c in CANDIDATES}
    stepstone = pd.read_csv(PROJECT_DIR / "data" / "manual" / "job_ads_other_portals.csv", sep=";")
    stepstone = stepstone[(stepstone["portal"] == "StepStone") & (stepstone["candidate"] != "Energieinformatik")]
    return pd.DataFrame({"jobs_value": ads, "ba_experte_germany_2025": pd.Series(experte),
                         "stepstone_ads": stepstone.set_index("candidate")["ads"]}).reindex(CANDIDATES)


# ------------------------------------------------------------------ scoring

def scores(raw, score=rank_score, trend="haw_master_change_pct", jobs_col="jobs_value",
           comp="bavaria_public_masters", nc=True):
    s = pd.DataFrame(index=raw.index)
    parts = [score(raw[trend])] + ([score(raw["nc_share_germany_pct"])] if nc else [])
    s["demand"] = pd.concat(parts, axis=1).mean(axis=1).round(1)
    s["jobs"] = score(raw[jobs_col])
    s["competition"] = score(raw[comp], higher_is_better=False)
    return s


def ranks(s, weights=WEIGHTS):
    return total(s, weights).rank(ascending=False, method="min").astype(int)


def tests(raw):
    base = scores(raw)
    t = {f"weights: {name}": ranks(base, w) for name, w in weight_versions().items()}
    t["real distances instead of ranks"] = ranks(scores(raw, distance_score))
    t["demand: university Masters instead of HAW"] = ranks(scores(raw, trend="uni_master_change_pct"))
    t["demand: without NC share"] = ranks(scores(raw, nc=False))
    t["jobs: BA shortage, Master level (Experte)"] = ranks(scores(raw, jobs_col="ba_experte_germany_2025"))
    t["jobs: StepStone, by hand (31.12.)"] = ranks(scores(raw, jobs_col="stepstone_ads"))
    t["competition: within 100 km of Amberg"] = ranks(scores(raw, comp="near_100km_masters"))
    t["competition: all of Germany, public"] = ranks(scores(raw, comp="germany_public_masters"))
    only_ok = raw[raw["reuse_check"] != "outside"]
    t["only candidates that pass the reuse check"] = ranks(scores(only_ok)).reindex(raw.index)
    out = pd.DataFrame(t)
    out["times_rank_1"] = (out == 1).sum(axis=1)
    return out


def main():
    progs = master_programmes()
    progs[["field", "university", "programme", "city", "state", "km", "status", "distance", "working_people_only",
           "duplicate", "counted", "admission_mode", "nc", "english_taught", "id"]].sort_values(
        ["field", "state", "university"]).to_csv(DATA / "master_competition.csv", index=False, encoding="utf-8")

    dem = demand(master_students())
    raw = dem.join(competition(progs), how="left").join(jobs(), how="left").join(reuse(), how="left")
    raw.index.name = "candidate"
    for col in ["bavaria_public_masters", "near_100km_masters", "germany_public_masters"]:
        raw[col] = raw[col].fillna(0).astype(int)
    raw["reuse_check"] = raw["master_reuse_pct"].map(lambda p: reuse_check(p) if pd.notna(p) else "no benchmark")
    raw.to_csv(DATA / "master_raw.csv", encoding="utf-8")

    ranked = raw.drop(index="Informatik")
    s = scores(ranked)
    out = ranked[["reuse_check", "master_reuse_pct"]].join(s.add_prefix("score_"))
    out["total"] = total(s, WEIGHTS)
    out["rank"] = out["total"].rank(ascending=False, method="min").astype(int)
    out = out.sort_values("rank")
    out.to_csv(DATA / "master_scores.csv", encoding="utf-8")
    t = tests(ranked).loc[out.index]
    t.to_csv(DATA / "master_tests.csv", encoding="utf-8")

    pd.set_option("display.width", 220)
    print(raw.to_string(), "\n")
    print(out.to_string(), "\n")
    print(t.T.to_string())
    print(f"\n  tests: {t.shape[1] - 1}; rank 1 per candidate:", t["times_rank_1"].to_dict())
    print(f"  reuse rule {REUSE_MIN}-{REUSE_MAX} %; Bavarian Masters counted:")
    c = progs[progs["counted"] & (progs["state"] == "Bavaria")]
    print(c[["field", "university", "programme", "city"]].sort_values("field").to_string(index=False))


if __name__ == "__main__":
    main()
