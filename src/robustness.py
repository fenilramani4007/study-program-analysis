"""Step 6b: does the ranking survive other reasonable choices?

Run from the project folder (after scoring.py):  python src/robustness.py

Every test changes ONE thing in the data and computes the total again (equal weights, rank scores).
Weight tests are in scores_sensitivity.csv.

Output: data/processed/robustness.csv   rank of every candidate per test
"""

import pandas as pd

from scoring import DATA, NOT_NEW, PROJECT_DIR, criterion_scores, rank_score, raw_values, total

TREND, NC, COMP, JOBS = "german_change_5y_pct", "nc_share_pct", "bavaria_public_programmes", "jobs_value"


def real_programme_size(like_for_like=False):
    """Size of a programme compared with Informatik at the SAME university (median per candidate).
    Same location and reputation, so the difference comes from the field. Only 1-4 universities per candidate!
    like_for_like: use only first-years and places; 'all students' counts every semester of a programme and
    (at large universities) makes a young programme look small next to an old Informatik programme."""
    df = pd.read_csv(PROJECT_DIR / "data" / "manual" / "programme_intake.csv", sep=";")
    if like_for_like:
        df = df[df["measure"] != "all students"]
    return (df["value"] / df["informatik_same_university"]).groupby(df["candidate"]).median()


def variants(raw):
    yield "base", raw
    demand = pd.read_csv(DATA / "demand_by_candidate.csv")
    demand = demand[demand["region"] == "Deutschland"].set_index("candidate")
    yield "all first-years, not only German", raw.assign(**{TREND: demand["change_5y_pct"].where(raw[TREND].notna())})
    yield "without NC data", raw.assign(**{NC: float("nan")})
    yield "demand = real programme size", raw.assign(**{TREND: real_programme_size(), NC: float("nan")})
    loose = pd.read_csv(DATA / "competition_public.csv").query("status == 'public'").groupby("directory_field").size()
    yield "competition = all public directory entries", raw.assign(**{COMP: loose.reindex(raw.index).fillna(0)})
    no_energy = raw.copy()
    no_energy.loc["Energieinformatik", COMP] = float("nan")
    yield "no competition value for Energieinformatik", no_energy
    no_games = raw.copy()
    no_games.loc["Games", TREND] = float("nan")
    yield "no borrowed trend for Games", no_games
    yield "no borrowed trend for Cybersecurity, Games", raw.assign(
        **{TREND: raw[TREND].drop(["Cybersecurity", "Games"])})
    # Job ads depend on the search word: use the word with the most ads per field (data/manual/job_search_terms.csv)
    terms = pd.read_csv(PROJECT_DIR / "data" / "manual" / "job_search_terms.csv", sep=";")
    yield "jobs: best of several search words", raw.assign(**{JOBS: terms.groupby("candidate")["ads"].max()})
    no_games_jobs = raw.copy()
    no_games_jobs.loc["Games", JOBS] = 0
    yield "jobs: Games only developer ads (0)", no_games_jobs
    # Added 18.12.2026: new data from the second search for sources
    yield "demand: Bavarian trend where known", raw.assign(**{TREND: bavarian_trend(raw[TREND])})
    yield "demand: international first-years", raw.assign(**{TREND: international_trend().reindex(raw.index)})
    supply = pd.read_csv(PROJECT_DIR / "data" / "manual" / "programme_supply_germany.csv", sep=";")
    germany = supply.sort_values("date").groupby("candidate")["bachelor_offers"].last()
    yield "competition: programmes in all of Germany", raw.assign(**{COMP: germany.reindex(raw.index)})
    levels = pd.read_csv(DATA / "competition_levels.csv", index_col=0)        # competition_levels.py
    yield "competition: within 100 km of Amberg", raw.assign(**{COMP: levels["near_100km"].reindex(raw.index)})
    three = levels[["near_100km", "bavaria", "germany_all_providers"]].rank().mean(axis=1)
    yield "competition: near, Bavaria and Germany together", raw.assign(**{COMP: three.reindex(raw.index)})
    # Added 29.12.2026: Wikipedia page views (wikipedia_interest.py), a demand signal that is NOT borrowed
    wiki = pd.read_csv(DATA / "wikipedia_interest.csv").query("lang == 'de'").set_index("candidate")
    yield "demand: Wikipedia interest trend (German)", raw.assign(
        **{TREND: wiki["share_change_pct"].reindex(raw.index)})
    yield "demand: Wikipedia interest level 2024 (German)", raw.assign(
        **{TREND: wiki["per_million_2024"].reindex(raw.index)})
    # Added 30.12.2026: the DAAD programme database (daad_programmes.py), same name rule, public, on campus
    daad = pd.read_csv(DATA / "daad_competition_counts.csv", index_col=0).reindex(raw.index)
    yield "competition: DAAD, Bavaria", raw.assign(**{COMP: daad["bavaria"]})
    yield "competition: DAAD, universities in Bavaria", raw.assign(**{COMP: daad["universities_bavaria"]})
    yield "competition: DAAD, within 100 km of Amberg", raw.assign(**{COMP: daad["near_100km"]})
    yield "competition: DAAD, all of Germany (public)", raw.assign(**{COMP: daad["germany"]})
    yield "demand: NC share of all DAAD programmes in Germany", raw.assign(**{NC: daad["nc_share_germany_pct"]})
    # Added 30.12.2026: official shortage scores of the Federal Employment Agency (ba_labour_market.py)
    # and a second count of job ads on another day (job_market.py --snapshot)
    ba = pd.read_csv(DATA / "ba_shortage.csv", index_col=0).reindex(raw.index)
    yield "jobs: BA shortage score 2025, Bavaria", raw.assign(**{JOBS: ba["bavaria_group_2025"]})
    yield "jobs: BA shortage score 2025, Germany (detailed)", raw.assign(**{JOBS: ba["germany_2025"]})
    yield "jobs: BA shortage trend 2019 -> 2025, Germany", raw.assign(**{JOBS: ba["germany_change_2019_2025"]})
    snap = pd.read_csv(DATA / "job_market_snapshots.csv").query("date == '2026-12-30'").set_index("candidate")
    yield "jobs: second job-ad count (30.12.2026)", raw.assign(**{JOBS: snap["jobs_value"].reindex(raw.index)})
    # Added 31.12.2026: StepStone, counted by hand (scripts get a bot check). Energieinformatik is left out:
    # StepStone splits the word, and none of the first 7 ads was about energy informatics (see the note column)
    other = pd.read_csv(PROJECT_DIR / "data" / "manual" / "job_ads_other_portals.csv", sep=";")
    stepstone = other[(other["portal"] == "StepStone") & (other["candidate"] != "Energieinformatik")]
    yield "jobs: StepStone, by hand (31.12.2026)", raw.assign(
        **{JOBS: stepstone.set_index("candidate")["ads"].reindex(raw.index)})


def bavarian_trend(national):
    """German first-years in Bavaria, WS 2019/20 -> 2024/25 (bavaria_reports.py). The report has only
    Informatik (stands for Cybersecurity and Games) and Medizinische Informatik; the others keep the national trend."""
    b = pd.read_csv(DATA / "bavaria_first_years.csv").pivot(index="ws_year", columns="subject",
                                                            values="first_years_german")
    change = 100 * (b.loc[2024] / b.loc[2019] - 1)
    trend = national.copy()
    for cand in ["Cybersecurity", "Games"]:
        trend[cand] = change["Informatik"]
    trend["Medizininformatik"] = change["Medizinische Informatik"]
    return trend


def international_trend():
    """International first-years in Germany 2019 -> 2024, with the same proxy subjects as the demand step.
    Data Science gets none: the table has no numbers for its proxy subject (Statistik) from 2016 to 2019."""
    from demand_analysis import PROXIES
    d = pd.read_csv(DATA / "first_year_by_subject.csv")
    d = d[(d["region"] == "Deutschland") & (d["nationality"] == "foreign")]
    out = {}
    for cand, (codes, _, _) in PROXIES.items():
        s = d[d["subject_code"].isin(codes)].groupby("ws_year")["first_year_students"].sum()
        out[cand] = 100 * (s[2024] / s[2019] - 1) if s.get(2019) else float("nan")
    return pd.Series(out)


def ranking(data, module_points=False):
    scores = criterion_scores(data).dropna(axis=1, how="all")
    if module_points:                     # old method (until 07.12.2026): more reusable modules = more points
        scores["fit"] = rank_score(data["module_fit_pct"])
    return total(scores, {c: 1 for c in scores}).rank(ascending=False, method="min").astype("Int64")


if __name__ == "__main__":
    everything = raw_values()
    new = everything.drop(index=NOT_NEW)
    ranks = {name: ranking(data) for name, data in variants(new)}
    ranks["with Informatik in the ranking"] = ranking(everything)
    ranks["old method: points for module reuse"] = ranking(new, module_points=True)
    ranks["old method, with Informatik"] = ranking(everything, module_points=True)
    out = pd.DataFrame(ranks).T[list(everything.index)].rename_axis("test")
    out.to_csv(DATA / "robustness.csv", encoding="utf-8")
    print(out.to_string())
    print("\n  programme size compared with Informatik at the same university:")
    print(real_programme_size().round(2).to_string())
    print("\n  the same, first-years and places only:")
    print(real_programme_size(like_for_like=True).round(2).to_string())
