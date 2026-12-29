# Code of the improvement

What this code does, how it was checked and what it does not do: see [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py <inputs folder> [<out folder>] [<settings file>]` runs the chain; `code/settings.json` holds every switch, and `out/choices.tsv` lists every choice with its place in the reports.
- `code/potential_438.py` is the code of the improvement of "A future that works", unchanged.
- `test/make_fake.py <folder>` writes made-up inputs; `test/test_build.py <folder>` runs the tests.
