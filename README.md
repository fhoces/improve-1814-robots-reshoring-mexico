# Improvement of "Robots and Reshoring: Evidence from Mexican Labor Markets" (Faber, 2020)

Journal of International Economics 127 (2020), 103384.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: a Python
translation of the 24 regressions of Table 1, run on the author's prepared data set, so that the main result runs
without a Stata licence. Everything is in `improved/`. It holds none of the author's materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1016/j.jinteco.2020.103384 (the report quotes the author's manuscript of 20 May 2020).
- **The author's replication package** (data, Stata code, logs and tables; CC BY 4.0): Mendeley Data, "Data and code for:
  Robots and Reshoring: Evidence from Mexican Labor Markets", version 1, https://doi.org/10.17632/9f59b854p6.1, file
  `replication_package_faber20.zip`. It is the only input. Its sha256 is in `improved/inputs/SOURCES.tsv`.
- **Not in the package, and not needed here**: the robot counts of the International Federation of Robotics (sold under
  licence) and the Mexican census extract from IPUMS International, which the author used to build the prepared data set.

## Running

Python 3 with numpy and pandas. Put `replication_package_faber20.zip` in `improved/inputs/`. From `improved/`:

    python3 code/run_all.py inputs      # Table 1 and the checks, about 30 seconds
    python3 test/run_tests.py inputs    # tests that must not give the main number

The first line printed is the main check: Table 1, Panel B, column 3, -0.5762569 (0.1420290), against the printed -0.58 (0.14).
