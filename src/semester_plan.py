"""Step 8: check the 7-semester plan for the winning candidate, Cybersecurity (B.Sc.).

Run from the project folder:  python src/semester_plan.py

Input:  data/manual/semester_plan_cybersecurity.csv   (one row per module, written by hand)
        data/manual/module_review.csv                 (which benchmark modules EMI can already teach)
Output: data/processed/semester_plan_summary.csv      (credit points per semester and status)

The plan uses the frame of the existing EMI Bachelor programmes (public module handbooks):
7 semesters, 210 ECTS, practical semester in semester 5 (22 + 5 ECTS),
Bachelorseminar (3) and Bachelorarbeit (12) in semester 7, 15 ECTS of electives.

Status of a module:
  reused   EMI teaches it already
  partly   EMI teaches most of it, one part must be added (counts half)
  new      EMI must create it
  elective chosen from EMI's existing elective list (counts as reused)
  frame    practical semester, seminar and thesis (not counted in the reuse share)

The script stops with an error if a rule is broken, so the plan cannot drift silently.
"""

from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent
PLAN = PROJECT_DIR / "data" / "manual" / "semester_plan_cybersecurity.csv"
REVIEW = PROJECT_DIR / "data" / "manual" / "module_review.csv"
OUT = PROJECT_DIR / "data" / "processed" / "semester_plan_summary.csv"

TOTAL_ECTS = 210
SEMESTERS = 7
STATUSES = ["reused", "partly", "elective", "new", "frame"]
REUSE_WEIGHT = {"reused": 1.0, "elective": 1.0, "partly": 0.5, "new": 0.0}


def check_plan(plan, review):
    """Stop with a clear message if the plan breaks a rule."""
    problems = []
    if plan["ects"].sum() != TOTAL_ECTS:
        problems.append(f"total is {plan['ects'].sum()} ECTS, must be {TOTAL_ECTS}")
    if sorted(plan["semester"].unique()) != list(range(1, SEMESTERS + 1)):
        problems.append("semesters must be 1 to 7")
    unknown = set(plan["status"]) - set(STATUSES)
    if unknown:
        problems.append(f"unknown status: {unknown}")

    # Studies start in winter: odd semesters are winter (WS), even ones summer (SS).
    known = plan.dropna(subset=["emi_term"])
    wrong = known[known["emi_term"] != known["semester"].map(lambda s: "WS" if s % 2 else "SS")]
    for _, r in wrong.iterrows():
        problems.append(f"{r['module']} is taught in {r['emi_term']} but placed in semester {r['semester']}")

    # Every module the review marked "no" must appear as new, every "partly" as partly.
    cyber = review[review["candidate"] == "Cybersecurity"]
    for covered, status in [("no", "new"), ("partly", "partly")]:
        need = set(cyber.loc[cyber["covered"] == covered, "module_name" if covered == "no" else "emi_module"])
        have = set(plan.loc[plan["status"] == status, "module"])
        if need - have:
            problems.append(f"missing {status} modules: {sorted(need - have)}")
    # Every EMI module the review marked "yes" must be used.
    need = set(cyber.loc[cyber["covered"] == "yes", "emi_module"])
    missing = need - set(plan.loc[plan["status"] == "reused", "module"])
    if missing:
        problems.append(f"missing reused modules: {sorted(missing)}")

    if problems:
        raise SystemExit("Plan check failed:\n  " + "\n  ".join(problems))


def main():
    plan = pd.read_csv(PLAN, sep=";")
    review = pd.read_csv(REVIEW, sep=";")
    check_plan(plan, review)

    per_sem = plan.pivot_table(index="semester", columns="status", values="ects", aggfunc="sum", fill_value=0)
    per_sem = per_sem.reindex(columns=STATUSES, fill_value=0)
    per_sem["total"] = per_sem.sum(axis=1)
    per_sem.to_csv(OUT)

    taught = plan[plan["status"] != "frame"]
    reused_ects = (taught["ects"] * taught["status"].map(REUSE_WEIGHT)).sum()
    share = reused_ects / taught["ects"].sum()

    print(per_sem.to_string())
    print(f"\nTotal: {plan['ects'].sum()} ECTS in {SEMESTERS} semesters - check passed")
    print(f"Taught modules: {taught['ects'].sum()} ECTS, of which EMI already teaches {reused_ects:g} ECTS "
          f"= {share:.0%} reuse (official range 40-80 %)")
    print(f"New modules: {(plan['status'] == 'new').sum()} ({plan.loc[plan['status'] == 'new', 'ects'].sum()} ECTS)")
    print(f"Saved: {OUT.relative_to(PROJECT_DIR)}")


if __name__ == "__main__":
    main()
