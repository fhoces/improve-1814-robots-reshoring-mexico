# Robots and Reshoring (Faber, 2020): Table 1 in Python

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## What each file does

- `code/run_all.py`: checks the hash of the author's zip, runs the 24 regressions of Table 1, compares each robot
  coefficient and standard error with the author's log and two-decimal tables, does the paper's arithmetic from the
  main coefficient to the national number of jobs, and writes `out/`.
- `code/stata_reader.py`: reads, from inside the zip, the prepared data set, the Table 1 commands and variable lists of
  the author's do-file, and the targets in the author's log and tables. No specification is typed by hand.
- `code/estimators.py`: weighted least squares and two-stage least squares with clustered standard errors, following
  the Stata commands that the author used (reg, xtreg fe, ivreg2, xtivreg2 fe).
- `test/run_tests.py`: three variants that must not give the main number (no weights, no instruments, a shuffled
  instrument) and a stop when the input is missing.
- `out/checks.txt`, `out/table1.tsv`, `out/choices.tsv`, `out/dropped_in_fe.txt`, `out/tests.txt`: the results.
- `inputs/SOURCES.tsv`: the address and hash of the input.
- `log/frozen.txt`: the match rules and choices written before the first run.

## How to run

    python3 code/run_all.py inputs
    python3 test/run_tests.py inputs
