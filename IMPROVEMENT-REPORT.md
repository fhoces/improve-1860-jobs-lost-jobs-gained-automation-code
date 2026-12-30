# Improvement report: Jobs lost, jobs gained, the adoption chain to 2030

| | |
|---|---|
| Study | Jobs Lost, Jobs Gained: Workforce Transitions in a Time of Automation |
| Authors | McKinsey Global Institute, 2017 |
| Version used | Full report, December 2017 (160-page PDF, from mckinsey.com; the publisher's page refused the census project's script, so the census copy was used) |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code written from the two reports, tested on made-up files; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 5.83 dollars at API list prices: 2.66 for the searches, the code and its checks and 3.17 for the second check and this repository |

## 1. Summary
The report states that 23 percent of US work hours would be automated by 2030 in its midpoint adoption scenario, but publishes no code and none of the inputs of its model. This repository adds Python code, written from the technical appendix of the January 2017 report the study builds on ("A future that works") and from this report, that goes from activity ratings to the share of hours automated by 2030 in the earliest, latest and midpoint scenarios, with every open choice named and tested on made-up files. The new score means that the method can now be run as code, but the code has never seen the authors' inputs, so the 23 percent is not computed.

## 2. What the authors published
The report (with a technical appendix, printed pages 131 to 141) and, for the automation model, the technical appendix of "A future that works" (January 2017, printed pages 119 to 132). No code, no data, no result file by occupation or activity.
Places searched: at intake (11 December 2026), the report's links, GitHub, Zenodo, Harvard Dataverse, OSF, Hugging Face and ICPSR (none; ICPSR refused); the publisher's page refused the script. On 28 December 2026: GitHub repositories by title and by method (none), DataCite by title (none). The improvement of "A future that works", made the same day, found that the three online Tableau workbooks of that report have downloads turned off.

## 3. What was improved
The chain from technical potential to hours automated by 2030, for the United States, as code (folder `code/`). It extends the improvement of "A future that works" (repository improve-438-future-that-works-automation-code), whose code for the hours spent on each activity and for the occupation crosswalk is reused unchanged, with credit (`code/potential_438.py`).

The added steps (`code/adoption.py`), each from a stated procedure:
- Technical feasibility: an activity becomes feasible in the year the last of its needed capabilities reaches the required level ("A future that works", printed page 124).
- Solution development: the 25th (earliest) or 75th (latest) percentile of development times of past solutions that used each needed capability, the longest one counting (pages 73 and 124).
- Economic feasibility: hardware or software solution by the capabilities it needs; initial cost a share of the highest hourly wage of the activity across countries; costs falling 16 percent (hardware) or 5.3 percent (software) a year; adoption begins when the cost reaches the wage of the occupation in the United States (pages 78 and 125).
- Adoption: a Bass diffusion curve from that year (page 127).
- The employee-weighted share of hours adopted by 2030, and the midpoint as the average of the earliest and latest shares ("Jobs lost, jobs gained", notes on printed pages 10 and 88).

The made-up input files and their generator are in `test/`.

## 4. How it was checked
The builder ran the checks below; a second agent then wrote its own version of the adoption step from the two reports, ran it on the same made-up files and got the same three shares to six decimals (with the Box 5 switch on as well). Results are in `out/checks.txt`.
- A toy case of two occupations and three activities, worked by hand in the test file: the code agrees to 1e-9 in both scenarios and the midpoint.
- Four planted errors (the earliest instead of the last capability, the adoption clock started at the solution year, a wrong hardware rule, a plain mean over occupations) each make the toy case fail.
- The toy case has no wage growth, so two errors in wage growth passed every check at first (the second check found this). A second toy case, with wage growth of 2 percent in the United States and 5 percent in the other country, is now worked by hand; an initial cost priced with 2016 wages, or a US wage held at its 2016 level, each make it fail.
- Two further errors planted at the second check (development times taken only from the first capability listed for each past solution; an employment-weighted mean wage of an activity instead of the highest) each make the first toy case fail.
- The Bass curves reach 50 and 90 percent at the printed times (5 and 8 years, 16 and 28 years) to 1e-9; swapping the two parameters fails.
- The midpoint rule against the six bars of Exhibit 3 (printed page 29), read off the chart: the average of earliest and latest is within rounding of every printed midpoint (largest gap 0.5); the reading "half the earliest" is ruled out by the US bar alone. The check cannot tell this average from a separate scenario with averaged timing, whose value cannot be computed from printed numbers.
- A limit case (nothing becomes feasible later, no development time, no cost, adoption at once) gives exactly the technical potential computed by the code of "A future that works" on the same files.
- The run stops with a message when a capability timeline, a solution record or an input file is missing. A full-size made-up set (820 occupations, 2,000 activities, 108 solutions, 46 countries) runs end to end, and a run from a clean copy gives identical outputs.
No check compares the code with the printed 23 percent: no real inputs exist.

## 5. What it does not do
It does not compute the 23 percent, or any number of the report: the capability ratings, the capability timelines, the development times of past solutions, the solution costs by activity, the wages of 46 countries and the fitted adoption parameters are not published. It does not model countries other than the United States, the 2030 labor force, or jobs displaced (the share of hours needs neither). It does not project 2014 occupation data to 2016, because the report does not say how. The labor-demand scenarios and the macroeconomic model of the report are not touched.

## 6. Choices the paper does not state
Each is a switch in `code/settings.json`, listed with its place in `out/choices.tsv`.
- Adoption parameters: the authors fitted them to 16 historical curves and do not print them. The code solves them from the printed times to 50 and 90 percent adoption; pairing the fast times together (5 and 8 years, 16 and 28 years) is a reading. Page 127 ties the 5 and 16 years to the earliest and latest scenarios; page 75 gives 8 to 28 years to 90 percent only as the range across past technologies, and Exhibit 18 (page 77) draws one fast and one slow curve with both levels marked.
- Which end of the printed cost ranges goes with which scenario: earliest at the low end, latest at the high end (alternative: the middle of each range in both).
- Costs fall from the year the solution exists (alternative: from 2016).
- In the earliest scenario, development time is taken from the appendix rule even for activities feasible today; Box 5 of "A future that works" (page 78) suggests none in that case (switch). Page 74 gives an average development time of one year in the earliest scenario and nine in the latest, which this choice may affect.
- The highest wage of an activity across countries is the highest US wage among occupations doing it times the highest country wage level at that year, as if every country had the US wage structure. The report does not define the wage of an activity within a country: an employment-weighted mean is the alternative (switch).
- Time runs in continuous years; the authors' time step is not stated.
- One national wage and employment per occupation; the authors model occupations within 19 sectors (page 124) and do not say whether wages differ by sector.
- Percentiles by linear interpolation; adoption ceiling of 100 percent of the activity's hours.
- The midpoint as the average of the two scenario shares. Reading it as a separate scenario with averaged timing is not built.
- The choices of the code of "A future that works" (time exponent, missing frequencies, crosswalk) are kept as in its report.

## 7. How to get the data
- Activities and their frequency by occupation: O*NET 2014 (onetcenter.org), public. O*NET rates the frequency of tasks, not of activities; how the authors turned one into the other is not stated.
- Employment and wages by occupation: BLS Occupational Employment Statistics, May 2014, public (the site refuses scripts; download it in a browser).
- Capability ratings, today's technology levels, capability timelines, solution records: the authors' own, not published.
- Wages of 46 countries to 2030: the authors' Global Growth Model and proxies, not published.
The repository holds no data, only made-up files.

## 8. How to run it
Python 3 with pandas, numpy and scipy (tested with Python 3 from Anaconda, pandas 2.2.3, numpy 1.26.4, scipy 1.13.1). From the folder `improved/`:
- `python3 test/make_fake.py <folder>` writes made-up files.
- `python3 code/run_all.py <folder>` runs the chain and writes `out/result.txt`, `out/by_occupation.csv`, `out/choices.tsv`.
- `python3 test/test_build.py <folder>` runs the checks and writes `out/checks.txt`.

## 9. Files
`improved/code/`: the chain (`adoption.py`, `run_all.py`), the reused code of "A future that works" (`potential_438.py`) and the switches (`settings.json`).
`improved/test/`: the generators of made-up files (`make_fake.py`, `make_fake_438.py`) and the tests (`test_build.py`).
`improved/out/`: results on made-up files (`result.txt`, `by_occupation.csv`), choices (`choices.tsv`) and checks (`checks.txt`).
`improved/inputs/SOURCES.tsv`: what each input is and where the real one would come from.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
