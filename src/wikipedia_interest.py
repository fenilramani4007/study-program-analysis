"""New data (29.12.2026): public interest in each field, measured by Wikipedia page views.

Run from the project folder:  python src/wikipedia_interest.py

Why: our demand data (Destatis) has no separate subject for Cybersecurity or Games, so they borrow the
Informatik trend. Page views are a second signal that exists for EVERY field on its own (not borrowed).
They show interest of the general public, not only of school leavers, so we use them as a robustness
test, not as a main criterion.

Source: Wikimedia Pageviews API (wikimedia.org/api/rest_v1/metrics/pageviews), the official public
interface for these numbers. wikimedia.org has no robots.txt rules against it. We do NOT use
de.wikipedia.org/w/ or /api/ (forbidden by its robots.txt). Honest User-Agent, 2 s pause between requests (longer if the server answers 429 "too many requests"),
raw answers are saved in data/raw/wikipedia/ so the script can be re-run without new downloads.

Method:
  - Only views by people (agent=user), all devices, per month, 2016-2025 (full years).
  - Each field has several common article names (redirects, old names). A visit is counted under the name
    the reader opened, so we ADD all names of a field. All names and their views are in wikipedia_views.csv.
  - Wikipedia gets fewer views every year (search engines, AI answers). So the trend is measured as the
    change of the field's SHARE of all views of that language version, 2019 -> 2024 (same years as Destatis).
  - German Wikipedia = German-speaking public (our main target group). English = international view.

Output (data/processed/):
  wikipedia_views.csv     one row per article name and month
  wikipedia_interest.csv  one row per candidate and language: views 2019, 2024, change, change of share
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request

import pandas as pd

from scoring import DATA, PROJECT_DIR

RAW = PROJECT_DIR / "data" / "raw" / "wikipedia"
API = "https://wikimedia.org/api/rest_v1/metrics/pageviews"
USER_AGENT = "study-program-analysis (student project, OTH Amberg-Weiden)"
START, END = "2016010100", "2025123100"
BEFORE, AFTER = 2019, 2024

# Article names per field. Only names that mean the study field itself (no broader topics like "Smart grid").
ARTICLES = {
    "Cybersecurity": {"de": ["Informationssicherheit", "IT-Sicherheit", "Cybersicherheit", "Computersicherheit"],
                      "en": ["Computer security", "Cybersecurity", "Information security"]},
    "Games": {"de": ["Computerspielentwicklung", "Spieleentwicklung", "Spieleentwickler", "Game Design"],
              "en": ["Video game development", "Video game design", "Game design"]},
    "Robotics": {"de": ["Robotik"], "en": ["Robotics"]},
    "Data Science": {"de": ["Data Science", "Datenwissenschaft"], "en": ["Data science"]},
    "Energieinformatik": {"de": ["Energieinformatik"], "en": ["Energy informatics"]},
    "Medizininformatik": {"de": ["Medizinische Informatik", "Medizininformatik"],
                          "en": ["Health informatics", "Medical informatics"]},
    "Informatik": {"de": ["Informatik"], "en": ["Computer science"]},
}


def fetch(url, cache_name):
    """Download once, then read from data/raw/wikipedia/. A missing article gives None."""
    cache = RAW / cache_name
    if cache.exists():
        return json.loads(cache.read_text(encoding="utf-8"))
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=30) as answer:
                data = json.load(answer)
            break
        except urllib.error.HTTPError as error:
            if error.code == 404:        # no article with this name (or no views)
                data = {"items": []}
                break
            if error.code != 429 or attempt == 4:
                raise
            # 429 = "too many requests": wait as long as the server asks (or 15, 30, 45 ... s), then try again
            time.sleep(int(error.headers.get("Retry-After") or 15 * (attempt + 1)))
    time.sleep(2)
    cache.write_text(json.dumps(data), encoding="utf-8")
    return data


def article_views(lang, title):
    name = urllib.parse.quote(title.replace(" ", "_"), safe="")
    url = f"{API}/per-article/{lang}.wikipedia/all-access/user/{name}/monthly/{START}/{END}"
    items = fetch(url, f"{lang}_{name}.json")["items"]
    return pd.DataFrame({"month": [i["timestamp"][:6] for i in items], "views": [i["views"] for i in items]})


def total_views(lang):
    url = f"{API}/aggregate/{lang}.wikipedia/all-access/user/monthly/{START}/{END}"
    items = fetch(url, f"{lang}_ALL.json")["items"]
    return pd.Series({i["timestamp"][:6]: i["views"] for i in items}, name="all_views")


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rows = []
    for cand, langs in ARTICLES.items():
        for lang, titles in langs.items():
            for title in titles:
                views = article_views(lang, title)
                rows += [{"candidate": cand, "lang": lang, "title": title, **r} for r in views.to_dict("records")]
    views = pd.DataFrame(rows)
    views["year"] = views["month"].str[:4].astype(int)
    views.to_csv(DATA / "wikipedia_views.csv", index=False, encoding="utf-8")

    out = []
    for lang in ["de", "en"]:
        totals = total_views(lang)
        yearly_total = totals.groupby(totals.index.str[:4].astype(int)).sum()
        v = views[views["lang"] == lang]
        per_title = v.groupby(["candidate", "title", "year"])["views"].sum().unstack(fill_value=0)
        yearly = v.groupby(["candidate", "year"])["views"].sum().unstack(fill_value=0)
        for cand in ARTICLES:
            if cand not in yearly.index or yearly.loc[cand, [BEFORE, AFTER]].min() == 0:
                out.append({"candidate": cand, "lang": lang, "titles_with_views": 0})
                continue
            y = yearly.loc[cand]
            share = y / yearly_total * 1e6                       # views per million of all views
            main_title = per_title.loc[cand][AFTER].idxmax()
            out.append({
                "candidate": cand, "lang": lang,
                "titles_with_views": int((per_title.loc[cand].sum(axis=1) > 0).sum()),
                "main_title_2024": main_title,
                f"views_{BEFORE}": int(y[BEFORE]), f"views_{AFTER}": int(y[AFTER]),
                "change_pct": round(100 * (y[AFTER] / y[BEFORE] - 1), 1),
                f"per_million_{BEFORE}": round(share[BEFORE], 1), f"per_million_{AFTER}": round(share[AFTER], 1),
                "share_change_pct": round(100 * (share[AFTER] / share[BEFORE] - 1), 1),
            })
        print(f"{lang}: all views {BEFORE} -> {AFTER}: "
              f"{100 * (yearly_total[AFTER] / yearly_total[BEFORE] - 1):+.1f} %")
    result = pd.DataFrame(out)
    result.to_csv(DATA / "wikipedia_interest.csv", index=False, encoding="utf-8")
    print(result.to_string(index=False))


if __name__ == "__main__":
    main()
