# Documentation: method, results, limitations

Status: 31.12.2026. All steps of the data analysis and the semester plan of the recommended programme are done; the method was repeated for a Master programme (section 5). Open: the report.

## 1. Approach

The task: find an entirely new study programme that is realistic for EMI and likely to attract students.
Reusing approx. 40–80 % of EMI's existing courses is fine.

We asked three AI models which new programme EMI should offer (3 separate runs each). Every field they
named in a top 3 became a candidate. We then scored the candidates with public data and compared the
result with the AI answers.

Six candidates are ranked: Cybersecurity, Robotics, Games, Data Science, Medizininformatik and
Energieinformatik. Informatik is only a comparison, because EMI already has several Informatik programmes
and a general one would not be really new.

## 2. Data sources

| Topic | Source | Used for |
|---|---|---|
| AI baseline | GPT-6, Claude Opus 5.5, Gemini (free plan), web search on, 02. and 05.12.2026 | candidates, claims to check |
| Student demand | Destatis GENESIS tables 21311-0012 and 21311-0015; Destatis report table 21311-13 | first-year students per subject, 1998–2025 |
| Places | admission statutes (Zulassungszahlsatzungen) of TH Ingolstadt, OTH Regensburg, TH Nürnberg, OTH Amberg-Weiden | caps on first-year places |
| Real intake | student statistics, annual reports, accreditation reports and press releases of 15 universities | size of similar programmes (not scored, one test) |
| Competition | studieren-studium.com, studis-online.de; 13 programme pages of Bavarian universities, checked by hand | number of programmes, NC (admission limit) |
| Module reuse | EMI timetables SS 2026 and WS 2026/27, EMI module handbooks (May 2026); official curriculum of one real programme per candidate | reuse check |
| OTH intake | annual report 2024/25, "Daten und Fakten" page, press release of 01.10.2026 | checking AI claims |
| Job market | stellenmarkt.de, one search word per field (10.12.2026, counted again on 30.12.2026); 9 other search words as a test | job ads per field (score: 10.12.; second count as a test) |
| Student numbers per programme | statistics of Universität des Saarlandes (2021–2025), Ruhr-Universität Bochum, TU Dortmund (2024–2025) | trend and size compared with Informatik (evidence, not scored) |
| Programmes in Germany | studis-online.de today and in older copies on archive.org | how many Bachelor programmes exist, then and now |
| Demand in Bavaria | Bavarian statistics office, report B III 1 "Studierende an den Hochschulen in Bayern", winter semesters 2019/20–2024/25 (public Excel files) | regional check of first-years per subject (not scored) |
| Public interest per field | Wikipedia page views (official Wikimedia Pageviews API), German and English articles, monthly 2016–2025 | demand signal that is not borrowed from Informatik (robustness test, not scored) |
| All programmes in Germany | DAAD list of all degree programmes (based on the Hochschulkompass), 22,565 programmes; **collected by us on 07.12.2026, before DAAD went offline** (see below); checked by us against our hand count | competition near Amberg, in Bavaria and in Germany, NC share, English programmes (robustness tests, not scored) |
| Skilled-worker shortage | Federal Employment Agency (BA Statistik), Engpassanalyse, table download for 2019–2025 (30.12.2026); BA reports "Gemeldete Arbeitsstellen nach Berufen (Engpassanalyse)", Germany, July and December 2019; BA reports on IT jobs ("Arbeitsmarkt kompakt: IKT", June 2026; "Blickpunkt Arbeitsmarkt: Akademikerinnen und Akademiker – Informatik", August 2026) | official shortage score per occupation, Germany 2019–2025, Bavaria 2024–2025 (robustness tests, not scored); IT job market as context |
| Future students | Conference of Education Ministers (KMK): forecast of first-years 2024–2035 (table annex, 17.09.2025); Dokumentation 251, forecast of school leavers 2025–2040; Klemm (2026) as a critical view | will there be students in Bavaria when a programme starts (context, not scored) |
| Dropout | DZHW Brief 03/2020 and 05/2022, dropout rates of German Bachelor students by subject and type of university | risk of a programme (context, not scored) |
| Master programmes (M.Sc.) | Destatis report table 21311-17 (Master students per subject, WS 2022/23–2025/26); DAAD list (Masters); one real Master curriculum per candidate (TH Deggendorf, HS Kempten, HS Coburg, HS Heilbronn / Univ. Heidelberg) | the same method for an M.Sc. (section 5) |
| All sources in one table | source log with date, access method, use and status of every source, including the ones left out | `docs/data_inventory.md` (made by `src/data_inventory.py`) |
| EMI staff | public staff page of EMI (subject area of each professor, December 2026) | can EMI teach it? (counts only, no names) |

**Rules for collecting data.** We checked each website's robots.txt, named our scripts honestly as a
student project and waited between downloads. Two sources were left out because their robots.txt forbids
automated access: the Bavarian statistics database (statistikdaten.bayern.de) and the accreditation
database. Hochschulkompass was also blocked. From the internal timetables we read only the module lists,
never the pages with lecturer names.

**Second try on 18.12.2026.** We checked all sources we could not use again:

| Source | Result on 18.12.2026 |
|---|---|
| DAAD programme finder, Wissenschaft weltoffen, Hochschulkompass | all three were down (HTTP 503). Checked again on 25.12.: DAAD and Wissenschaft weltoffen (also run by DAAD) are offline after a cyberattack on DAAD on 17.12.2026 and only show an information page; Hochschulkompass still answers 503 |
| Bavarian statistics database | robots.txt still forbids `/genesis/online/`, so not used |
| Accreditation database (antrag.akkreditierungsrat.de) | robots.txt forbids everything except some pages for visitors, among them the list of accredited programmes. That page only loads its data from `/api/`, which is not allowed for scripts, so we did not script it. A search by hand in the browser did not help either: the filter by state did not change the result, the list does not show the university, and old accreditations appear as extra rows. So the database cannot be used to count programmes per state |

Our competition score therefore stays based on the two study directories and the 13 university pages
checked by hand. We had collected the DAAD programme list ourselves on 07.12.2026, before DAAD went offline on 17.12.2026, and used it
from 30.12. on. It is not in this repository (only our counts are), and we checked it against our hand
count: see "Competition in the DAAD database".

*How we collected it:* the DAAD programme finder
("All degree programmes in Germany", data of the German Rectors' Conference) loads its data from a JSON address,
`api.daad.de/api/ajax/hsk/list/en`, found with the browser's developer tools. A Python script asked this
address for 100 programmes per page, with an honest User-Agent ("Student project OTH Amberg-Weiden"), 2 seconds
between requests, longer waits after an error, and a cache so that no page was loaded twice; no login and no
key. Lists over about 10,000 results were split by subject group, degree and state. Two extra runs added the
teaching language and the admission mode. Result: 22,565 of the 22,606 programmes DAAD listed (99.8 %).
*robots.txt:* DAAD was still offline on 31.12., so we checked archived copies (Internet Archive):
`api.daad.de/robots.txt` (28.03.2021) allows everything (`User-agent: *`, no Disallow);
`www.daad.de/robots.txt` (05.09.2026) only blocks other folders. The script itself did not check robots.txt.

## 3. Scoring

| Criterion (one third each) | Measured by | Better |
|---|---|---|
| Demand | average of (a) change in German first-years 2019–2024 and (b) share of the hand-checked Bavarian programmes with an NC | higher |
| Jobs | job ads for the field name on stellenmarkt.de | more |
| Competition | public, on-campus Bachelor programmes in Bavaria with the field in their name | fewer |

On each criterion the best candidate gets 100 points and the worst 0; the others are spaced by rank.
Missing values are left out, not guessed.

**Why equal weights?** None of our sources says how much more one criterion should count than another, and any
other split would be our own opinion. So we start with equal weights and then double each criterion or leave it
out to see what changes (section 4). Cybersecurity stays first when demand or jobs count double; it falls to 2nd
when competition counts double.

**Module reuse is a check, not a score.** We measure which share of a similar programme EMI already teaches
(partly covered modules count half). It should be about 40–80 %; up to 5 points outside counts as borderline.

## 4. Results

**Cybersecurity is the best candidate, but its lead depends on how jobs are measured.** It is first with equal
weights and in 22 of 35 tests. With the official shortage scores of the Federal Employment Agency instead of
job ads, it falls to 5th or 6th (see "Jobs seen by the Federal Employment Agency" below). All six candidates can reuse about 40–80 % of EMI's modules (Robotics is slightly above).

| Rank | Candidate | Demand | Jobs | Competition | Total | Module reuse |
|---|---|---|---|---|---|---|
| 1 | **Cybersecurity** | 88 | 80 | 30 | **65.8** | 64 % |
| 2 | Games | 50 | 40 | 80 | 56.7 | 79 % |
| 3 | Robotics | 38 | 100 | 30 | 55.8 | 83 % (borderline) |
| 4 | Data Science | 100 | 60 | 0 | 53.3 | 65 % |
| 5 | Energieinformatik | 25 | 0 | 100 | 41.7 | 74 % |
| 6 | Medizininformatik | 13 | 20 | 60 | 30.8 | 61 % |

![Final scores](../figures/fig7_final_scores.png)

**How the method changed.** The ranking changed twice, and we want this to be visible:

1. **06.12.: data errors corrected.** Cybersecurity fell from 1st to 5th. The competition numbers had mixed
   public and private providers and counted the fields differently; now the field must be in the programme's
   name. The automatic keyword matching of modules was too generous (it matched "Incident Response" with
   "Internet Technologies") and was replaced by a module-by-module review.
2. **07.12.: scoring adapted to the official task.** Until then, more reusable modules meant more points.
   The task allows about 40–80 %, so 79 % is not better than 64 %. Module reuse became a check, and
   Informatik left the ranking. Cybersecurity rose from 5th to 3rd.
3. **10.12.: job market added.** Cybersecurity has the second most job ads and rose to 1st.

- **Demand:** German first-years in Informatik are stable (−1 % in 5 years). Mechatronik (−26 %), the
  energy subjects (−28 %) and Medizinische Informatik (−34 %) are shrinking. The growth in Informatik
  comes from international students.

  ![German first-years per subject](../figures/fig1_demand_german_index.png)

  ![Informatik first-years by origin](../figures/fig2_informatik_origin.png)

- **Regional check: Bavaria** (`src/bavaria_reports.py`, `bavaria_first_years.csv`). The public reports of
  the Bavarian statistics office list first-year students (1st university semester) for the ~90 largest
  subjects. Informatik and Medizinische Informatik are among them; Mechatronik, the energy subjects and
  Statistik are not.

  | Subject (stands for) | Bavaria WS 2019/20 → 2024/25 | German first-years: Bavaria / Germany | International first-years: Bavaria / Germany |
  |---|---|---|---|
  | Informatik (Cybersecurity, Games) | 3,053 → 4,110 (+35 %) | **+12 %** / −1 % | +79 % / +68 % |
  | Medizinische Informatik | 211 → 238 (+13 %) | −46 % / −34 % | +75 % / +29 % |

  In Bavaria, German first-years in Informatik grew by 12 % while they stayed flat in Germany as a whole, so
  the regional demand for the Informatik family is stronger than our national numbers show. Medizinische
  Informatik loses German first-years in Bavaria even faster than in Germany. Not used in the score, because
  the report has no numbers for Robotics, Energieinformatik and Data Science.

- **Public interest: Wikipedia page views** (`src/wikipedia_interest.py`, `wikipedia_interest.csv`, new
  29.12.2026). Destatis has no subject for Cybersecurity or Games, so we looked for a signal that exists for
  every field on its own. We added the views of all common article names of a field (e.g.
  Informationssicherheit, IT-Sicherheit, Cybersicherheit), because a visit is counted under the name the
  reader opened. Wikipedia as a whole gets fewer views every year (German −15 % from 2019 to 2024), so we
  compare each field's **share** of all views.

  | Field (German Wikipedia) | Views per million, 2019 → 2024 | Change of share |
  |---|---|---|
  | Informatik (comparison) | 14.3 → 8.8 | −39 % |
  | Cybersecurity | 10.9 → 5.6 | −49 % |
  | Data Science | 6.1 → 3.0 | −52 % |
  | Robotics | 4.6 → 2.4 | −49 % |
  | Games | 2.7 → 1.9 | −31 % |
  | Medizininformatik | 1.3 → 0.6 | −55 % |
  | Energieinformatik | 0.1 → 0.1 | −46 % (very few views) |

  All fields lose share, also in English Wikipedia; Data Science drops most after 2022, probably because
  people ask AI chatbots instead. So the **trend** mostly shows how people look things up, not how
  interested they are, and it does **not** show a special rise for Cybersecurity (Games loses least). The
  **level** is clearer: among the six candidates Cybersecurity has by far the most readers, in German and in
  English. Both are robustness tests below, not part of the score, because page views measure the whole
  public, not only school leavers.

- **Places:** among the candidate programmes we checked, only Cybersecurity, Informatik and KI / Data Science
  have an NC anywhere; Robotics, Games and Medizininformatik have none. TH Ingolstadt limits
  Cybersicherheit to 40 first-years. OTH Regensburg limits Informatik (60) and KI und Data Science (52)
  in WS 2026/27; it did not in WS 2025/26.

  ![Admission caps](../figures/fig5_admission_caps.png)

- **Newest national figure:** first-years in all Informatik subjects fell by 4 % to 46,000 in the study year
  2026, while Elektrotechnik grew
  ([Destatis, 27.11.2026](https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/11/PD26_413_21.html)).

- **Real programmes compared with Informatik at the same university.** This is the fairest comparison we
  found, because location and reputation are the same. All numbers and sources:
  `data/manual/programme_intake.csv`.

  | Field | Programme | Field | Informatik | Measure |
  |---|---|---|---|---|
  | Cybersecurity | Ruhr-Universität Bochum | 183 | 154 | first-years 2025 |
  | Cybersecurity | TH Deggendorf | 50 | 46 | first-years (reports 2022 / 2026) |
  | Cybersecurity | TH Ingolstadt | 40 | 44 | places 2026 |
  | Cybersecurity | Universität Erlangen-Nürnberg | 114 | 768 | all students 2025 |
  | Games | HS Kempten | 309 | 237 | all students 2019 |
  | Games | HS Flensburg (new) | 20 | 70 | places 2025 |
  | Data Science | Universität Erlangen-Nürnberg | 145 | 768 | all students 2025 |
  | Data Science | OTH Regensburg | 52 | 60 | places 2026 |
  | Robotics (Mechatronik) | TH Deggendorf | 40–60 | 46 | first-years (reports 2025 / 2026) |
  | Medizininformatik | TH Deggendorf | 20–25 | 46 | first-years (reports 2021 / 2026) |
  | Medizininformatik | OTH Regensburg | 199 | 365 | all students 2016 |

  - **Cybersecurity attracts students.** At three of four universities it is about as big as Informatik, and
    HS Bonn-Rhein-Sieg reports a record 163 new Bachelor students in 2025. New programmes start smaller:
    31 students in Mainz, 30 places in Kiel. It is not growing everywhere: since 2021 the number of Bachelor
    students fell by 15 % in Bochum and 14 % in Erlangen.
  - **Games was strong but shows warning signs.** Kempten had more Games than Informatik students every year
    from 2016 to 2019. Since then TU München has closed its Bachelor, and Würzburg dropped its NC in
    WS 2025/26. We found no newer student numbers.
  - **Data Science is growing:** +59 % Bachelor students in Erlangen since 2021; in all of Bavaria from 11
    students (2016) to 750 (2025)
    ([Bavarian statistics office](https://www.statistik.bayern.de/presse/mitteilungen/2026/pm155/index.html)).
  - **How many students could EMI expect?** The task asks which programme attracts the *most* students, so
    we turn these numbers into a size. If we count only first-years and places, and leave out "all students"
    (it counts every semester, so a young programme looks small next to an old Informatik programme),
    the result is:

    | Candidate | Size vs. Informatik at the same university | Universities | First-years per year (median, range) |
    |---|---|---|---|
    | Cybersecurity | 1.09 × | 3 | 45 (30–183, 6 programmes) |
    | Robotics | 1.09 × | 1 | 44.5 (39–50, 2 programmes) |
    | Data Science | 0.87 × | 1 | 51 (50–52, 2 programmes) |
    | Medizininformatik | 0.49 × | 1 | 22.5 (1 programme) |
    | Games | 0.29 × | 1 | 30 (20–40, 2 programmes) |

    So a Cybersecurity Bachelor at EMI can expect about as many first-years as an Informatik programme,
    roughly **40–50 a year**, starting at the lower end (new programmes: 31 in Mainz, 30 places in Kiel).
    Robotics is the same size, but on one university only, and HS Hamm-Lippstadt filled 39 of its 64
    Mechatronik places. Used as the demand value in the ranking, this like-for-like size gives the same
    order as the test "Demand = size of real programmes" (Robotics 1st, Cybersecurity 2nd): the two tie on
    size and Robotics has more job ads. Numbers: `python src/robustness.py` (printed at the end).

- **Competition:** Bavaria has 5 public Cybersecurity Bachelors, 5 for Robotics, 3 for Games, 16 for Data
  Science and 25 for Informatik. We found none for Energieinformatik. A second directory confirms the
  Cybersecurity and Robotics lists (FAU's IT-Sicherheit programme is only in the first).

  ![Competition in Bavaria](../figures/fig4_competition_bavaria.png)

- **Competition on three levels** (`src/competition_levels.py`, `competition_levels.csv`). The score counts
  Bavaria. Here we also look close to home (straight line from Amberg) and at all of Germany:

  | Field | Within 100 km | Bavaria (score) | Germany (with private) | Nearest |
  |---|---|---|---|---|
  | Cybersecurity | 3 | 5 | 46 | 65 km (Erlangen) |
  | Games | 0 | 3 | 48 | 143 km |
  | Robotics | 1 | 5 | 21 | 81 km (Ingolstadt) |
  | Data Science | 7 | 16 | 85 | 50 km (Regensburg) |
  | Medizininformatik | 2 | 4 | 29 | 50 km (Regensburg) |
  | Energieinformatik | 0 | 0 | 4 | – |

  **This is the weakest point of our result.** If we count only programmes within 100 km, or combine all three
  levels, Robotics is first (65.8) and Cybersecurity second (62.5). The radius matters: within 60 km
  Cybersecurity is clearly first (79.2 against 69.2), within 80 km Robotics leads (72.5 against 65.8), within
  120 and 150 km both have 62.5. With 1 to 3 programmes per field, a single programme can change the order.

  We still recommend Cybersecurity. The goal is to attract students, and Robotics is weak there: German
  first-years in Mechatronik fell by 26 % in five years, against 1 % in Informatik. If demand counts double,
  Cybersecurity is first again even with the 100 km count (68.8 against 58.8). Robotics also reuses 83 % of
  EMI's modules, slightly above the allowed range. It is our second choice.

- **Competition in the DAAD database** (`src/daad_programmes.py`, `daad_competition_counts.csv`, new
  30.12.2026). The DAAD list covers all 22,565 programmes in Germany, so it can replace the directories,
  which are incomplete. We used the same rules as for the hand count: Bachelor, on campus, public, the field
  in the name (DAAD uses English names, so the rule has the English words too; "Social Security" is not
  Cybersecurity). We marked the private providers among the 97 universities by hand.

  **Our check of the data:** all 33 programmes of the candidates that we had counted by hand in Bavaria are in
  DAAD, apart from two: Data Science Management (Neu-Ulm) is missing, and Data Science in Deggendorf is only
  a focus of a Wirtschaftsinformatik programme. One of our own programmes turned out to be wrong: FAU's
  "Informatik / IT-Sicherheit" is a part-time distance programme for working people, so by our rule it
  should not have counted. DAAD instead has one Cybersecurity programme we had missed (Applied Cyber
  Security, Neu-Ulm), so Cybersecurity still has 5 in Bavaria.

  | Field | Within 100 km | Bavaria | Universities in Bavaria | Germany (public) | Hand count, Bavaria | NC share, Germany | Taught in English, Germany |
  |---|---|---|---|---|---|---|---|
  | Cybersecurity | 2 | 5 | 5 | 27 | 5 | 30 % | 7 % |
  | Robotics | 1 | **9** | 7 | 21 | 5 | 5 % | 24 % |
  | Games | 0 | 3 | 3 | 6 | 3 | 17 % | 0 % |
  | Data Science | 8 | 17 | 14 | 53 | 16 | 9 % | 9 % |
  | Medizininformatik | 2 | 4 | 4 | 21 | 4 | 14 % | 5 % |
  | Energieinformatik | 0 | 0 | 0 | 1 | 0 | 0 % | 0 % |

  The main change is **Robotics: 9 programmes in Bavaria, not 5**. The directories had missed Coburg (two
  programmes), Rosenheim and Augsburg, among others. Some universities offer a German and an English version
  (Coburg, Deggendorf), so we also count universities: Robotics then has 7. This weakens our main
  challenger: with the DAAD numbers, Cybersecurity and Robotics **share first place** within 100 km and in
  Germany, where Robotics was first alone before, and in Bavaria Robotics drops to 4th. The NC share now
  rests on 6 to 53 programmes per field instead of 1 to 4: Cybersecurity has an NC in 30 % of its programmes
  in Germany, more than any other field, which supports our demand signal. Robotics is the field most often
  taught in English (24 %).

- **Module reuse:** all six candidates are within or close to the allowed range. For Cybersecurity it is about
  64 %: the basics are there, but EMI's Bachelor programmes have one broad module on information security and
  two on cryptography, while Ingolstadt's programme has about seven separate security modules. These would be
  the new part of the programme. We compared the contents in EMI's module handbooks (May 2026). A second
  curriculum (TH Deggendorf) gives about the same result: 60 %.

  ![Module fit](../figures/fig3_module_reuse.png)

- **Jobs:** Robotics has the most ads for its field name (71), then Cybersecurity (47) and Data Science (45).
  The numbers depend on the search word. With the usual German word "IT-Sicherheit", Cybersecurity has 96 ads,
  more than any other field. Games has 22 ads for "games" but none for "Game Developer" or "Spieleentwicklung",
  so most of its ads are probably not developer jobs. All search words: `data/manual/job_search_terms.csv`.

  ![Job market](../figures/fig6_job_market.png)

- **Student numbers across Germany.** No official statistic counts Cybersecurity, Data Science or Games
  separately (checked in the Destatis subject list for WS 2025/26). So we read the student statistics of
  universities that publish numbers per programme (`data/manual/programme_trends.csv`):

  | University | Programme | Result |
  |---|---|---|
  | Universität des Saarlandes | Cybersicherheit (German + English) | 58 → 45 first-years (2021 → 2025), −22 % |
  | Universität des Saarlandes | Data Science and AI | 44 → 37 first-years (2021 → 2025), −16 % |
  | Ruhr-Universität Bochum | IT-Sicherheit vs Informatik | 128 vs 116 first-years (2025) |
  | TU Dortmund | Data Science vs Informatik | 291 vs 2,653 Bachelor students (2025); both −1 to −4 % in a year |

  Together with the table above: **where a university offers both, Cybersecurity attracts about as many students
  as Informatik** (Bochum, Deggendorf, Ingolstadt). But single programmes are shrinking slowly, like
  Informatik as a whole. So Cybersecurity attracts students, but its demand is not growing.

- **Programmes in Germany** (`data/manual/programme_supply_germany.csv`, all providers): Cybersecurity
  38 → 46 Bachelor programmes (Oct 2024 → Dec 2026, +21 %), Games 40 → 48 (Jun 2025 → Dec 2026, +20 %),
  Data Science 81 → 85 (+5 %), Medizininformatik 30 → 29 (2023 → 2026), Informatik 401 → 368 (−8 %).
  Universities keep opening Cybersecurity programmes, which means they expect students, but also more
  competition across Germany.

- **Can EMI teach it?** EMI's public staff page lists the subject area of each of its 37 professors. We
  matched each area with the candidate fields (`data/manual/professor_areas.csv`, no names):

  | Field | Professors whose area is the field | Professors with a related area |
  |---|---|---|
  | Data Science | 4 | 2 |
  | Cybersecurity | 2 | 0 |
  | Games | 1 | 6 |
  | Robotics | 1 | 4 |
  | Energieinformatik | 1 | 1 |
  | Medizininformatik | 0 | 1 |

  Two professors work directly in IT security, and OTH lists IT security as one of its research priorities
  (projects on post-quantum security and a Cybersecurity Learning Lab with the Fraunhofer Academy). For the
  7 new security modules this is a good start, but EMI would probably need at least one more professor.

### Jobs seen by the Federal Employment Agency (new 30.12.2026)

Our job score counts job ads on one portal. The Federal Employment Agency (BA) rates every occupation from 0 to 3
with six official indicators (how long vacancies stay open, job seekers per vacancy, unemployment rate, outflow
from unemployment, wages, foreign workers); 2.0 or more means shortage. We use the level a Bachelor leads to
("Spezialist"). The BA has no occupation code for IT security or game development, so Cybersecurity and Games
are measured through the closest codes (proxies). Script: `src/ba_labour_market.py`.

| Candidate | Occupation (KldB 2010) | Germany 2025 | Change 2019 → 2025 | Bavaria 2025 (group) | 2019: days a vacancy stays open | 2019: unemployed per 100 vacancies |
|---|---|---|---|---|---|---|
| Cybersecurity | 4338 IT networks, administration (other), proxy | 0.8 | 0.0 ¹ | 1.2, no shortage | 129 | 230 |
| Robotics | 2611 mechatronics, 2612 automation | **2.2** | −0.05 | **2.0, shortage** | 171 | **57** |
| Games | 4341 software development, proxy | 1.5 | −0.8 | **2.0, shortage** | 177 | 134 |
| Data Science | 4310 informatics, 4111 statistics | 1.8 | −0.1 | 1.8, under observation | 114 | 85 |
| Medizininformatik | 4313 bio- and medical informatics | 1.0 ¹ | −1.4 ¹ | 1.8 ² | 114 ² | 85 ² |
| Energieinformatik | 2623 energy technology, 2624 renewable energy | 1.45 | −0.1 | 1.5 ¹ | **191** | **54** |
| Informatik (comparison) | 4310 informatics | 2.0 | 0.0 | 1.8 | 114 | 85 |

¹ level "Experte" (Master), as the BA shows no value at Bachelor level. ² group 431 Informatik, no own value.
All occupations in 2019: 127 days and 235 unemployed per 100 vacancies in Germany; Bavaria 136 days and 156.

- **Engineering is short of workers, IT much less.** Mechatronics/automation (Robotics) was hard to fill in
  2019 and is still a shortage occupation in 2025, in Germany and in Bavaria. Our Cybersecurity proxy shows no
  shortage at any time.
- **The IT job market has cooled.** BA (June 2026): reported IT vacancies −22 %, unemployed IT workers +27 %
  within a year; shortages in software development have declined. The BA's Bavarian value for software
  development (2.0) is still at the shortage line.
- **This is counter-evidence for Cybersecurity's job score**, which rests on job ads. With the BA level as the job
  value, Cybersecurity is 6th (Bavaria) or 5th (Germany) and Games is first; with the BA trend Cybersecurity is
  first, because its (low) value did not fall. Caution: IT security has no occupation code of its own (none was added in the 2020 revision
  of the KldB); BIBB describes it as a task of the IT network occupations (433). 4338 is a mixed "other" code in
  that group, so IT security itself is not measured.
- **Job ads counted again on 30.12.2026:** 49 for Cybersecurity (10.12.: 47), 50 for Data Science (45), 67 for
  Robotics (71). The order of Cybersecurity and Data Science swaps, which is enough to make Data Science first in
  that test: small job counts make this criterion fragile.
- **A second portal, StepStone (31.12.2026).** StepStone's robots.txt allows the search pages (`/jobs/<word>`), but
  a script only gets a bot check ("Challenge Validation"), so we counted by hand in the browser, with the same
  words. We did not use a scraping service to get past the bot check. Results: Informatik 4,705 (comparison),
  Cybersecurity 2,758, Medizininformatik 2,613, Data Science 1,273, Robotik 424, Games 328, Energieinformatik 4,371.
  We did not trust the last number: stellenmarkt.de has 0, and none of the first 7 StepStone ads was about energy
  informatics (StepStone splits the word into "Energie" and "Informatik"), so it is left out. For
  Medizininformatik all 6 first ads were healthcare IT, so it stays. **StepStone confirms Cybersecurity as the
  field with the most ads, and puts Robotics last**: the job ads and the BA shortage data disagree on Robotics.
  File: `data/manual/job_ads_other_portals.csv`.

### Will there be students? (KMK forecast, new 30.12.2026)

| Year | School leavers with university entrance qualification, Bavaria | First-years at Bavarian universities of applied sciences (German school certificate) |
|---|---|---|
| 2019 | 60,133 | 20,440 |
| 2023 | 54,773 | 19,840 |
| 2025 | **27,575** (G9 switch) | 13,004 (forecast) |
| 2027 | 52,150 | 18,214 |
| 2030 | 52,580 | 18,793 |
| 2035 | 56,670 | 20,501 |
| 2040 | 58,780 | – |

Bavaria went back from 8 to 9 years of Gymnasium: the last G8 class left in 2024, the first G9 class leaves in
2026, so 2025 has almost no Gymnasium leavers (KMK Dokumentation 251). A programme starting in 2027 or later meets
a pool that is back at the level of 2023 and slowly grows (+3 % first-years by 2035). Klemm (2026) argues the KMK
school forecasts are probably too high, so we read this as "stable", not "growing". This is the same for every
candidate, so it is context, not a score. Script: `src/kmk_demand.py`.

### Dropout (DZHW, new 30.12.2026)

| Bachelor at universities of applied sciences | Graduates 2018 | Graduates 2020 (longer study counted) |
|---|---|---|
| Informatik | 37 % | 33 % (30 %) |
| Elektrotechnik | 37 % | 46 % (44 %) |
| Maschinenbau | 35 % | 37 % (32 %) |
| Engineering overall | 32 % | 34 % (30 %) |

Informatik-based programmes (Cybersecurity, Games, Data Science) start from a dropout rate that is falling.
Robotics mixes Informatik, electrical and mechanical engineering, and electrical engineering has the highest rate:
a risk for Robotics. DZHW reports subject groups only, for German students, and the newest rates refer to
students who started around 2016. Figures typed in from the briefs: `data/manual/dzhw_dropout.csv`.

### How stable is the ranking?

| Test | First place | Cybersecurity | Games | Robotics |
|---|---|---|---|---|
| Equal weights | Cybersecurity | 1 | 2 | 3 |
| Demand counts double | Cybersecurity | 1 | 3 | 4 |
| Jobs count double | Cybersecurity | 1 | 4 | 2 |
| Competition counts double | Games | 2 | 1 | 4 |
| Without demand | Robotics | 3 | 2 | 1 |
| Without jobs | Games | 3 | 1 | 6 |
| Without competition | Cybersecurity | 1 | 4 | 3 |
| Real distances instead of ranks | Cybersecurity | 1 | 4 | 2 |
| All first-years instead of German ones only | Cybersecurity | 1 | 2 | 5 |
| Without NC data | Cybersecurity | 1 | 2 | 3 |
| Demand = size of real programmes | Robotics | 2 | 3 | 1 |
| All public directory entries counted | Cybersecurity | 1 | 2 | 4 |
| No competition value for Energieinformatik | Cybersecurity | 1 | 2 | 3 |
| No borrowed trend for Games | Cybersecurity | 1 | 4 | 2 |
| No borrowed trend for Games and Cybersecurity | Robotics | 2 | 5 | 1 |
| Jobs: best of several search words | Cybersecurity | 1 | 2 | 4 |
| Jobs: Games only developer ads | Cybersecurity | 1 | 4 | 2 |
| Demand: Bavarian trend where known (new 18.12.) | Cybersecurity | 1 | 2 | 3 |
| Demand: international first-years (new 18.12.) | Cybersecurity | 1 | 2 | 4 |
| Competition: programmes in all of Germany (new 18.12.) | Robotics | 2 | 5 | 1 |
| Competition: within 100 km of Amberg (new 18.12.) | Robotics | 2 | 3 | 1 |
| Competition: near, Bavaria and Germany together (new 18.12.) | Robotics | 2 | 3 | 1 |
| Demand: Wikipedia interest trend, German (new 29.12.) | Games | 4 | 1 | 3 |
| Demand: Wikipedia interest level 2024, German (new 29.12.) | Cybersecurity | 1 | 3 | 2 |
| Competition: DAAD, Bavaria (new 30.12.) | Cybersecurity | 1 | 2 | 4 |
| Competition: DAAD, universities in Bavaria (new 30.12.) | Cybersecurity | 1 | 2 | 4 |
| Competition: DAAD, within 100 km of Amberg (new 30.12.) | Cybersecurity and Robotics (shared) | 1 | 3 | 1 |
| Competition: DAAD, all of Germany, public (new 30.12.) | Cybersecurity and Robotics (shared) | 1 | 3 | 1 |
| Demand: NC share of all DAAD programmes in Germany (new 30.12.) | Cybersecurity | 1 | 2 | 3 |
| Jobs: BA shortage score 2025, Bavaria (new 30.12.) | Games | 6 | 1 | 2 |
| Jobs: BA shortage score 2025, Germany, detailed occupations (new 30.12.) | Games | 5 | 1 | 3 |
| Jobs: BA shortage trend 2019 → 2025, Germany (new 30.12.) | Cybersecurity | 1 | 3 | 5 |
| Jobs: second job-ad count, 30.12. (new 30.12.) | Data Science | 2 | 3 | 4 |
| Jobs: StepStone, by hand, without Energieinformatik (new 31.12.) | Cybersecurity | 1 | 5 | 6 |
| With Informatik in the ranking | Informatik | 2 | 3 | 4 |

**Solid:** Cybersecurity is first in 22 of 35 tests (2 of them shared with Robotics). Medizininformatik and
Energieinformatik are never first. **Less solid:** Robotics wins when demand is left out or measured
differently, and when competition is counted close to Amberg or across Germany instead of in Bavaria;
Games wins when competition counts more. Of the five tests added on 18.12., the two on demand (Bavarian reports,
international first-years) keep Cybersecurity first; the three on competition put Robotics first. Of the two Wikipedia tests (29.12.), the interest level keeps
Cybersecurity first; the interest trend puts Games first and Cybersecurity 4th, its worst place in all tests. The five DAAD tests (30.12.) all have Cybersecurity first, two of them
shared with Robotics: with complete programme counts, the competition tests no longer favour Robotics alone.
**Weakest point (30.12.):** the jobs criterion. With the official BA shortage scores Cybersecurity drops to 6th
(Bavaria) and 5th (Germany), its worst places in all tests, and Games is first; a second count of job ads one week
later already makes Data Science first. The BA trend and a second portal, StepStone, keep Cybersecurity first. Robotics does well on stellenmarkt.de
and in the BA shortage data, but is last on StepStone, and loses on demand. Tests: `scores_sensitivity.csv`, `robustness.csv`.

### What the programme could look like

To show that Cybersecurity (B.Sc.) is realistic for EMI, we placed all modules in a 7-semester plan
(`data/manual/semester_plan_cybersecurity.csv`, checked by `src/semester_plan.py`). The frame comes from
the public EMI module handbooks: 210 ECTS, modules of 5 ECTS, practical semester in semester 5,
Bachelorseminar and Bachelorarbeit in semester 7, 15 ECTS of electives.

| Semester | Modules (new modules in **bold**) | ECTS |
|---|---|---|
| 1 (winter) | Programmierung 1, Mathematik 1, Informatik Grundlagen, Grundlagen digitaler Systeme, Informationssicherheit, Computernetzwerke, Internet Technologies (3) | 33 |
| 2 (summer) | Programmierung 2, Mathematik 2, Betriebssysteme, Datenbanksysteme, Web-Technologies, Informationsethik und Technikphilosophie (+ security part) | 30 |
| 3 (winter) | Algorithmen und Datenstrukturen, Software Engineering 1, Codierungstheorie und Kryptologie, Theoretische Informatik, **Sichere Systeme**, **Sichere Netzwerkarchitekturen** | 30 |
| 4 (summer) | Stochastik, Software Engineering 2, Kryptographie (+ network protocols), **Softwaresicherheit & Security Testing**, BigData Cloud & NoSQL, Embedded | 30 |
| 5 (winter) | Practical phase with seminar (22), business basics (5) | 27 |
| 6 (summer) | **Security Architektur & Engineering**, **KI in der IT-Sicherheit**, **Ethical-Hacking-Projekt**, Projektmanagement und agile Entwicklungsmethoden (+ security risk part), 2 electives | 30 |
| 7 (winter) | **Incident Response und Netzwerkmonitoring**, **Recht für IT-Sicherheit und Datenschutz**, 1 elective, Bachelorseminar (3), Bachelorarbeit (12) | 30 |

![Semester plan](../figures/fig8_semester_plan.png)

- **Reuse:** 120.5 of the 168 taught ECTS are modules EMI already teaches (72 %, "partly" modules count half),
  within the official 40–80 %. The share is higher than the 64 % of the module review because the plan also
  uses EMI's own basics (e.g. Betriebssysteme, Theoretische Informatik) and electives.
- **New:** 8 modules (40 ECTS): the 7 security modules from the review plus a hacking project taken from
  the THI benchmark (it can use the format of EMI's existing Software-Projekt). For project management we
  use EMI's existing module and only add a part on security risks. All come in semesters 3–7, so the first new modules
  are needed one year after the first intake, and the last ones three years after.
- **Checks in the script:** 210 ECTS in total; every module sits in a semester in which EMI teaches it
  (term of every reused module checked in the EMI timetables SS 2026 and WS 2026/27); every module of the
  review appears in the plan. Web-Technologies is taught only in summer, so it moved to semester 2 and
  Computernetzwerke (taught in both terms) to semester 1.
- **Staff:** EMI already teaches security in its Master programmes (Cybersicherheit, AI Security and Privacy,
  Grundlagen der Informationssicherheit & Funktionalen Sicherheit, Moderne Anwendungen der Kryptographie).
  These show that the know-how is at the faculty and can serve as electives or as a base for the new modules.
- **Open:** semester 1 has 33 ECTS and semester 5 has 27, as the 3-ECTS English module does not fit elsewhere.

## 5. A Master programme (M.Sc.) with the same method (new 31.12.2026)

The task allows a B.Sc. or an M.Sc. Our main result (B.Sc.) stays as it is. Here we repeat the method for a
Master, with rules written before the results were computed (`src/master_analysis.py`).

**Result: Cybersecurity again has the best market signals, but EMI could teach only 31 % of a real
Cybersecurity Master, below the allowed 40–80 %. So a Cybersecurity Master is not realistic now.** It fits as a
later step, once the B.Sc. has built the security modules and staff. Among the Masters that pass the reuse
check, Data Science and Medizininformatik come first, both with clear weak points.

**What changes for a Master.** A Master's students already have a Bachelor: EMI's own graduates and many
international students. School leavers (KMK) and the G9 gap do not matter. Each criterion therefore gets data
about Masters:

| Criterion | B.Sc. (main result) | M.Sc. (this section) |
|---|---|---|
| Demand | German first-years 2019–2024 (Destatis) + NC share of hand-checked Bavarian programmes | Master students at universities of applied sciences WS 2022/23 → 2025/26 (Destatis report table 21311-17) + NC share of all public Masters in Germany (DAAD) |
| Jobs | job ads, stellenmarkt.de, 10.12.2026 | the same job ads (an ad rarely asks for Bachelor or Master); test: BA shortage score at the Master level ("Experte") |
| Competition | public on-campus Bachelors in Bavaria | public on-campus Masters in Bavaria (DAAD); Masters only for working people (part time, no full-time option) and the Bundeswehr University (officers only) are left out |
| Reuse check | one real Bachelor curriculum vs EMI's Bachelor modules | one real Master curriculum vs EMI's 76 **Master** modules; a Bachelor module cannot count, it is a prerequisite |

| Rank | Candidate | Demand | Jobs | Competition | Total | Master reuse |
|---|---|---|---|---|---|---|
| 1 | Cybersecurity | 62.5 | 80 | 60 | **67.5** | **31 %, outside** (TH Deggendorf, 8 core modules) |
| 2 | Medizininformatik | 47.5 | 20 | 90 | 52.5 | 50 % (HS Heilbronn / Univ. Heidelberg, 4 core modules) |
| 3 | Robotics | 25 | 100 | 20 | 48.3 | 68 % (TH Deggendorf, 11 core modules) |
| 4 | Data Science | 80 | 60 | 0 | 46.7 | 69 % (HS Coburg, 8 core modules) |
| 5 | Energieinformatik | 40 | 0 | 90 | 43.3 | no Master exists in Germany, no benchmark |
| 6 | Games | 40 | 40 | 40 | 40.0 | 50 % (HS Kempten, 5 core modules) |

| Candidate | Master students at HAWs 2022 → 2025 (proxy) | NC share, Germany | Public Masters: Bavaria / within 100 km / Germany | Taught in English |
|---|---|---|---|---|
| Cybersecurity | 10,500 → 15,413, +47 % (Informatik) | 12 % | 1 / 1 / 17 | 35 % |
| Games | 12,171 → 17,119, +41 % (Informatik + Medieninformatik) | 0 % | 2 / 0 / 4 | 25 % |
| Data Science | 898 → 1,142, +27 % (Statistik) | 37 % | 10 / 4 / 68 | 74 % |
| Robotics | 2,325 → 2,454, +6 % (Mechatronik) | 18 % | 7 / 4 / 22 | 50 % |
| Medizininformatik | 485 → 550, +13 % | 20 % | 0 / 0 / 5 | 0 % |
| Energieinformatik | 1,256 → 1,447, +15 % (Regenerative Energien) | – | 0 / 0 / 0 | – |

- **Demand:** Informatik Masters at HAWs grew by 47 % in three years, much faster than Bachelors. The table
  does not split German and international students; OTH's own numbers (half of its students are international)
  suggest that much of this growth is international. Cybersecurity again borrows the Informatik trend (a proxy).
- **Competition:** Bavaria has only one public full-time Cybersecurity Master (THI, Sociotechnical Cybersecurity).
  The Masters in Deggendorf and THI "Cybersecurity Engineer" are part-time for working people, HDBW is private,
  the Bundeswehr University is for officers. Data Science has 10 public Masters in Bavaria.
- **Reuse:** EMI's Master modules cover the basics of a Cybersecurity Master (Cybersicherheit, cryptography,
  information and functional security, industrial communication), but not identity and access management,
  hardware and post-quantum security, incident management or penetration testing: 4 of 8 core modules would be
  completely new. Review: `data/manual/master_module_review.csv`.
- **Tests (15: 7 weight versions, real distances, 7 data variants, `master_tests.csv`):** Cybersecurity is first in
  13. It loses when jobs are left out (Medizininformatik first) and when only candidates that pass the reuse check
  are ranked (Data Science first). Unlike the B.Sc., the BA shortage score keeps Cybersecurity first: at the
  Master level its proxy (1.5) is close to the others (1.0–1.7).

**What this means.** The Master analysis supports the B.Sc. recommendation from a second side: the market for
Cybersecurity is also strong at Master level, and Bavaria has almost no full-time public Cybersecurity Master.
But EMI does not have the Master-level security modules yet. The 8 new modules of the B.Sc. plan (section 4) and
the staff they need would be the base for a later consecutive M.Sc. This order is our conclusion, not a
measured result.

**Limits of this section:** the demand table has only four years and counts all Master students, not first-years,
German and international together; the Medizininformatik review rests on 4 core modules (one of five profiles,
the one closest to EMI) and its first-choice handbook (FH Dortmund) was skipped because its robots.txt could not
be read; the review is again by Claude, by name and, for the security modules, by content.

## 6. Comparison with the AI answers

| AI answer | Our data |
|---|---|
| Cybersecurity first in 9 of 9 runs | Mostly confirmed: 1st of 6, and first in 22 of 35 tests; but 5th–6th when jobs are measured with the official BA shortage scores |
| High demand, argued mostly from the job market | Partly right: the job market is strong, and real programmes attract about as many students as Informatik. But demand is not growing: single programmes and the Informatik family are shrinking slowly |
| 30–80 first-years for Cybersecurity at OTH, without a source | Similar programmes have 30–50 (Kiel, Mainz, Ingolstadt, Deggendorf, Saarbrücken). 80 looks too high for a new programme; only big locations reach well over 100 |
| EMI can reuse its modules for Cybersecurity | Right: about 64 % can be reused, within the allowed 40–80 %. Most security modules would be new; 2 EMI professors work in the field |
| 2–4 Energieinformatik programmes in Bavaria (Gemini) | We found none |
| OTH first-years: 1,731 / 1,013 / 984 | 1,731 and 1,013 are correct but cover different periods. 984 could not be confirmed: the OTH page showed 974 on 06.12.2026 |

The verdict for each AI claim is in `baseline/summary.md`.

## 7. Limitations and how we addressed them

| Limitation | Effect | What we did |
|---|---|---|
| The national statistics have no subject for Cybersecurity, Games or Data Science | Their demand is measured through related subjects. Cybersecurity simply gets the trend of Informatik | Marked each proxy as direct, partial or weak; added NC data as a second signal; Wikipedia page views as a third, not borrowed signal (Cybersecurity: most readers, but falling share like all fields) |
| Destatis counts everyone in their first semester at a German university, including Master students from abroad | Part of the international growth in Informatik may be Master students, not Bachelor students | Used German students for the demand score |
| OTH has many international students (2,433 of 4,667, WS 2026/27) | A score based on German students may miss part of OTH's market | Tested with all students: Cybersecurity stays first |
| Only winter semesters | Absolute numbers are 15–20 % too low | Used trends, not totals |
| G9 school reform: hardly any Abitur class in Bavaria in 2025 | The numbers for 2025 are misleading | Trends end in WS 2024/25; the KMK forecast confirms a one-off dip and a recovery from 2026 |
| Few universities publish numbers per programme, and we could not ask universities ourselves; our numbers come from different years and mix first-years, places and all students | Real intake is unknown for most programmes; for Robotics, Games, Medizininformatik and Energieinformatik we found no recent numbers per programme | Compared each programme only with Informatik at the same university; not used in the score. A cap is a planned number, and an NC depends on the places offered as well as on demand |
| TH Ingolstadt changed its caps on 16.11.2026 (text not online) and lists Cybersicherheit without an NC for WS 2027/28 | Its NC may be temporary | Noted in `admission_caps.csv` |
| The NC share rests on 1–4 programmes per field | One programme can change the score | Tested without the NC data: Cybersecurity stays first. Data Science has no trend value, so its demand score rests on the NC share alone |
| Competition counts come mainly from one website; 6 of the 70 Informatik entries could not be read | Counts may be incomplete | One name rule for all fields; missing programmes added by hand; Cybersecurity and Robotics checked against a second directory; all counts repeated with the complete DAAD list (Robotics had been undercounted: 9, not 5) |
| Energieinformatik has 0 competitors in our data | This can be a gap in the market or a sign that nobody wants it; its first-years fall by 28 % | Checked a second directory and a web search. Without this value Cybersecurity stays first |
| Games demand is measured through Informatik and Medieninformatik | It may be too high | Tested without this trend: Games drops to 4th |
| The AI model Claude reviewed the module fit, with one curriculum per candidate. Only the security modules were also compared by content; the rest by name. Claude is also one of the models we compare | A similar name does not prove the same content or level, and the review is not independent | Every decision is listed in `data/manual/module_review.csv`; EMI has not confirmed it, but only the range of about 40–80 % matters, not the exact value |
| A new programme may take students from EMI's existing ones (e.g. Data Science from KI, Games from Medieninformatik) | Fewer additional students than expected | Not scored; to be discussed in the report |
| The reuse check looks at modules only | Staff and labs are not scored | Counted the subject areas of EMI's professors (public staff page). A subject area does not show who has time to teach |
| Job ads come from one portal on one day, with one search word per field; counted again on 30.12., Cybersecurity and Data Science swapped places; a second portal (StepStone) was counted by hand on 31.12. | The numbers depend on the word: Cybersecurity has 47 ads for "cybersecurity" but 96 for "IT-Sicherheit" | Tested 9 other search words: Cybersecurity stays first |
| The job counts are small (e.g. 8 for Medizininformatik) | Small differences change ranks | Ranks and real distances give the same winner |
| The BA has no occupation code for IT security or game development; Bavarian values exist only for occupation groups and only since 2024; the BA's PDF reports stopped after 2019 | The BA tests measure Cybersecurity and Games through proxies, and Medizininformatik and Data Science share one Bavarian group | Used the closest codes and named them; Bachelor level ("Spezialist") with "Experte" only where no value exists; shown as tests, not in the score |
| Forecasts (KMK) and dropout rates (DZHW) exist only for all subjects or for subject groups | They cannot rank the candidates | Used as context: students will be there from 2027; dropout is a risk for Robotics |
| Ranks hide distances | A small lead counts as much as a large one | Raw values are in `scores.csv` |
| Equal weights are our choice | Other weights change the order | Sensitivity test above |
| A private Cybersecurity programme exists in Amberg itself (FOM) | Competes for local students | Not counted (public only), named here |
| The semester plan is our own draft | EMI may order modules differently or need more lab time | Built only from the public module handbooks; every placement can be checked in the plan file |
| The Master analysis uses other data than the B.Sc. (all Master students 2022–2025, German and international together) | Master demand mostly shows the international market | Kept apart from the main result; same criteria and rules; the reuse check uses EMI's Master modules only |
| Candidates come from the AI answers | A field the AIs missed would not be scored | Searched all Destatis subjects with at least 500 first-years: no strong extra candidate for EMI |

## 8. Still open

1. Final report (at most 10 pages).
