# Improvement of "Jobs Lost, Jobs Gained: Workforce Transitions in a Time of Automation" (McKinsey Global Institute, 2017)

Report by James Manyika, Susan Lund, Michael Chui, Jacques Bughin, Jonathan Woetzel, Parul Batra, Ryan Ko and Saurabh Sanghvi, December 2017.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written by the census
project from the technical appendices of this report and of "A future that works" (January 2017), from the activities of each occupation to the
share of US work hours automated by 2030 in the earliest, latest and midpoint adoption scenarios (23 percent at the midpoint in the report). The
code is tested on made-up files only: it was never run on the authors' data. It reuses unchanged, with credit, the code of the improvement of
"A future that works" (https://github.com/fhoces/improve-438-future-that-works-automation-code). Everything is in `improved/`. It holds none of
the authors' materials and no input data.

## Where to get the original materials

- **The report and its technical appendix**: https://www.mckinsey.com/~/media/mckinsey/featured%20insights/future%20of%20organizations/what%20the%20future%20of%20work%20will%20mean%20for%20jobs%20skills%20and%20wages/mgi%20jobs%20lost-jobs%20gained_report_december%202017.pdf.
  The authors published no code and no data file. Section 2 of the report lists the places searched.
- **"A future that works" and its technical appendix** (the method of the adoption model): https://www.mckinsey.com/featured-insights/mckinsey-global-institute/harnessing-automation-for-a-future-that-works.
- **O*NET 18.1** (March 2014), public, from the archive of past releases at https://www.onetcenter.org/db_releases.html. The reports do not say
  how task frequencies become one score per activity; this code takes the score per occupation and activity as input.
- **Employment and mean hourly wage by occupation**: US Bureau of Labor Statistics, Occupational Employment Statistics, national, May 2014,
  https://www.bls.gov/oes/tables.htm (the site refuses scripts; download in a browser).
- **Ratings of activities on 18 capabilities, today's technology levels, the years each capability reaches each level, the development times of
  past automation solutions, and wages of 46 countries to 2030**: held by the authors, not published.

## Running

Python 3 with pandas, numpy and scipy. From `improved/`:

    python3 test/make_fake.py inputs/made-up        # the seven made-up input files (seed 1860)
    python3 code/run_all.py inputs/made-up          # the chain; writes out/
    python3 test/test_build.py inputs/made-up       # toy cases worked by hand, planted errors, full-size run; writes out/checks.txt
