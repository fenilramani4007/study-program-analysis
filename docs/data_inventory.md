# Data sources (source log)

Made by `src/data_inventory.py`. Links and scripts: `data/processed/data_inventory.csv`.

| topic | source | publisher | accessed | how | use | status | rows_in_output | note |
|---|---|---|---|---|---|---|---|---|
| AI baseline | Answers of GPT-6, Claude Opus 5.5, Gemini (9 runs) | OpenAI, Anthropic, Google | 2026-12-02, 2026-12-05 | by hand (chat, web search on) | question to check | used |  | all 9 runs chose Cybersecurity |
| Demand | GENESIS tables 21311-0012, 21311-0015 | Destatis | 2026-12-02 | API with free personal token | score (demand) | used | 49896 | first-years per subject 1998-2025 |
| Demand | Report table 21311-13 | Destatis | 2026-12-02 | download | score (demand) | used | 3680 |  |
| Demand | Report tables 21311-17, WS 2022/23-2025/26 (Master students per subject) | Destatis | 2026-12-31 | report files already downloaded, read by script | M.Sc. score (demand) | used | 7 | all students in the Master, German and international together |
| Demand | Admission statutes (Zulassungszahlsatzungen) | TH Ingolstadt, OTH Regensburg, TH Nuernberg, OTH Amberg-Weiden | 2026-12-05 | download, read by hand | score (NC share) | used | 19 |  |
| Demand | Statistical report B III 1 (WS 2019/20-2024/25) | Bavarian statistics office | 2026-12-18 | download of public Excel files | test | used | 12 |  |
| Demand | Statistics database statistikdaten.bayern.de | Bavarian statistics office | 2026-12-05 | - | - | blocked |  | robots.txt forbids /genesis/online/; not used |
| Demand | Pageviews API, German and English Wikipedia | Wikimedia Foundation | 2026-12-29 | official API, 1 request per article | test | used | 3145 | interest signal not borrowed from Informatik |
| Demand | Student numbers per programme | 15 universities (statistics, annual and accreditation reports) | 2026-12-06 | by hand | test | used | 23 | few universities publish them |
| Demand | Trends per programme | Univ. des Saarlandes, Ruhr-Univ. Bochum, TU Dortmund | 2026-12-10 | by hand | evidence | used | 16 |  |
| Demand | Forecast of first-years 2024-2035 (table annex 17.09.2025) | KMK | 2026-12-30 | download by hand | context | used | 24 |  |
| Demand | Dokumentation 251, school leavers 2025-2040 | KMK | 2026-12-30 | download by hand | context | used | 24 | confirms the G9 dip in Bavaria 2025 |
| Demand | Klemm (2026): Demografie und Schuelerzahlenentwicklung | pedocs (DIPF) | 2026-12-30 | download by hand | context | used |  | critical view: KMK forecasts too high |
| Demand | Press release PD26_413_21 | Destatis | 2026-12 | read by hand | context | used |  | Informatik first-years 2026: -4 % |
| Risk | DZHW Brief 03/2020 and 05/2022 (dropout rates) | DZHW | 2026-12-30 | download, typed in by hand | context | used | 17 | subject groups only |
| Competition | Study directory studieren-studium.com | studieren-studium.com | 2026-12-05 | script (robots.txt checked, waits) | score (competition) | used | 130 |  |
| Competition | Study directory studis-online.de, today and on archive.org | studis-online.de, Internet Archive | 2026-12-10 | by hand | test | used | 12 | programmes in Germany then and now |
| Competition | 13 programme pages of Bavarian universities | universities | 2026-12-05 | by hand | score (check) | used | 75 |  |
| Competition | DAAD list of all degree programmes (22,565) | DAAD (based on Hochschulkompass) | 2026-12-07 (collected), 2026-12-30 (used) | collected by us (JSON address behind the DAAD finder; robots.txt of api.daad.de allows all, archived copy 2021) | test | used | 173 | raw file not in the repo; checked against our hand count |
| Competition | DAAD programme finder, Wissenschaft weltoffen | DAAD | 2026-12-18, 2026-12-25 | - | - | blocked |  | offline after a cyberattack on 17.12.2026 |
| Competition | Hochschulkompass | German Rectors' Conference | 2026-12-18, 2026-12-25 | - | - | blocked |  | HTTP 503 |
| Competition | Accreditation database | Akkreditierungsrat | 2026-12-18 | browser by hand only | - | left out |  | robots.txt forbids /api/; list cannot be filtered by state |
| Modules | EMI timetables SS 2026, WS 2026/27 | OTH Amberg-Weiden (internal) | 2026-12-05 | PDFs, module lists only | reuse check | used | 254 | internal; never in the repo; no lecturer names read |
| Modules | EMI module handbooks (May 2026) | OTH Amberg-Weiden | 2026-12-05 | download | reuse check, semester plan | used | 254 |  |
| Modules | One real curriculum per candidate (7 module handbooks) | THI, HS Kempten, OTH Regensburg, HRW | 2026-12-05 | download | reuse check | used | 283 |  |
| Modules | One real Master curriculum per candidate (5 module handbooks) | TH Deggendorf, HS Kempten, HS Coburg, HS Heilbronn / Univ. Heidelberg | 2026-12-31 | download (robots.txt checked, waits) | M.Sc. reuse check | used | 36 | FH Dortmund skipped: its robots.txt could not be read; no Energieinformatik Master exists |
| Modules | EMI staff page | OTH Amberg-Weiden | 2026-12-10 | by hand | feasibility | used | 37 | subject areas only, no names |
| Jobs | stellenmarkt.de job ads, one word per field | stellenmarkt.de | 2026-12-10, 2026-12-30 | script (robots.txt checked, waits) | score (jobs, 10.12.); test (30.12.) | used | 14 |  |
| Jobs | stellenmarkt.de, 9 other search words | stellenmarkt.de | 2026-12-10 | by hand | test | used | 16 |  |
| Jobs | StepStone job ads, one word per field | StepStone | 2026-12-31 | by hand in the browser (robots.txt allows /jobs/<word>, but scripts get a bot check) | test | partly used | 7 | Energieinformatik not used: broad word matching; no scraping service used to get past the bot check |
| Jobs | Indeed | Indeed | 2026-12-31 | - | - | left out |  | robots.txt restricts many job paths; StepStone used as the second portal instead |
| Jobs | BA job board API (jobboerse) | Federal Employment Agency | 2026-12 | - | - | left out |  | would need the app's key and identity (impersonation) |
| Jobs | Engpassanalyse 2019-2025 (table download) | Federal Employment Agency (BA Statistik) | 2026-12-30 | download by hand | test | used | 142 | Bavaria only 2024-2025; no code for IT security or games |
| Jobs | Reports 'Gemeldete Arbeitsstellen nach Berufen' 07/2019, 12/2019 | Federal Employment Agency | 2026-12-30 | download, typed in by hand | context | used | 17 | last PDF editions; later months 404 |
| Jobs | Arbeitsmarkt kompakt IKT (06/2026), Blickpunkt Informatik (08/2026) | Federal Employment Agency | 2026-12-30 | download, read by hand | context | used |  | IT job market cooling |
| Jobs | KldB 2010, revision 2020 (list of changes) | BIBB / Federal Employment Agency | 2026-12-30 | read by hand | check of occupation codes | used |  | no own code for IT security |
| Context | OTH annual report 2024/25, 'Daten und Fakten', press release 01.10.2026 | OTH Amberg-Weiden | 2026-12-06 | by hand | check of AI claims | used | 6 |  |

37 sources: 30 used, 3 blocked, 3 left out, 1 partly used.
