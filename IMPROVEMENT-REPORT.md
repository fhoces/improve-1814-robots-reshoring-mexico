# Improvement report: robots and reshoring in Mexico, Table 1 in Python

| | |
|---|---|
| Study | Robots and Reshoring: Evidence from Mexican Labor Markets |
| Authors | Marius Faber, 2020 |
| Version used | The author's manuscript of 20 May 2020 of the article in the Journal of International Economics 127 (2020), 103384, https://doi.org/10.1016/j.jinteco.2020.103384, with the author's replication package on Mendeley Data (version 1, 2 September 2020, https://doi.org/10.17632/9f59b854p6.1) |
| Census score before | 4 of 7: licensed software: the author's data and code are public in the archive Mendeley Data, and all of the code is written for Stata, which is paid software |
| Census score after | 6 of 7: the main result about robots runs again with free software from the author's prepared data set; marks "our translation; the author's prepared data" |
| Date | 26 December 2026 |
| Done by | Claude Opus 5.5 (claude-opus-5-5), under the census project's improvement protocol |
| Cost | 3.95 dollars at API list prices: 2.09 for the searches, the code and its checks and 1.86 for the second check and this repository |

## 1. Summary

The author published the prepared data set and the Stata code behind every table, but the code runs only with a Stata licence. This improvement translates the 24 regressions of Table 1 into Python and runs them on the author's prepared data set of Mexican commuting zones. The main result, that one more robot per 1,000 workers in exposure to US robots lowers the growth of the employment-to-population ratio by 0.58 percentage points a decade (standard error 0.14, 3,610 observations), comes out as -0.5762569 (0.1420290), the same digits as the author's log. The score is 6, not 7, because the prepared data set rests on robot counts of the International Federation of Robotics, which are sold under licence.

## 2. What the author published

- The replication package on Mendeley Data (about 348 MB, CC BY 4.0) holds a readme, the data-building code (00-final_data_generation, with crosswalks, trade, tariff and Maquiladora files), the two prepared data sets (01-final_data), the analysis code (02-do_files), the output tables and figures (03-results) and the logs of the analysis run (04-logs).
- Not in the package, as the code itself notes: the robot counts of the International Federation of Robotics (sold under licence) and the Mexican census extract from IPUMS International.
- Searched again on 26 December 2026 for newer materials: GitHub repositories (two searches, no result) and DataCite (only this package, under its two DOIs). Nothing new was found.

## 3. What was improved

A Python translation of the Table 1 block of the author's do-file 01-reg_cz_stacked.do (folder `code`). The code reads the commands and the variable lists from the do-file itself, so nothing of the author's specification is typed by hand. It covers the four panels of Table 1: the reduced form (Panel A), two-stage least squares (Panel B, the main result) and the two first stages (Panels C and D), each in six columns.

The estimators are written in plain numpy: weighted least squares and two-stage least squares with analytic weights (the 1990 working-age population of each commuting zone), standard errors clustered by commuting zone, period and region effects, and the commuting-zone fixed effects of column 6. The finite-sample factors follow Stata: none for ivreg2 and xtivreg2 as called by the author, the usual cluster factor for reg and xtreg.

A second check follows the paper's arithmetic from the coefficient to its national figure (Section 5.4): the coefficient times the mean exposure, times two and a half decades, times the average working-age population of about 62 million (taken as printed).

## 4. How it was checked

- Main number: Table 1, Panel B, column 3: -0.5762569 (standard error 0.1420290), 3,610 observations, 1,805 clusters. Printed: -0.58 (0.14), 3,610. The author's log: -.5762569 (.142029). Passed.
- All 24 regressions of Table 1: 96 of 96 coefficients and standard errors on the two robot variables are less than 0.000005 from the author's log, and 96 of 96 round to the author's two-decimal tables. N and the number of clusters agree in all 24.
- The paper's arithmetic: weighted mean exposure 0.3023 (printed 0.30, passed); 0.1742 points a decade (printed 0.17, passed); 0.4355 points over 1990 to 2015 (printed 0.43, failed: it rounds to 0.44; the printed rounded figures give 0.17 times 2.5 = 0.425 and 0.58 times 0.30 times 2.5 = 0.435, and the paper does not say which it rounded); 269,990 jobs (printed "about 270,000", passed). The weighted standard deviation of the exposure is 1.3435 (printed 1.34).
- Tests that fail as they must: without weights the coefficient is -0.6096 (0.1600), the column 4 figure; ordinary least squares without instruments gives -0.5485 (0.1589); with the instrument for foreign robots shuffled across rows it gives -2.0296 (5.7905). A missing input stops the run with a message.
- The run from a clean copy gave identical output files.
- The rules of the match and every choice were written down before the first run. Two additions came after it, marked as such: the failed check above, and a correction of a section number. Their stated times are not clock readings.

## 5. What it does not do

- It does not build the prepared data set. That step needs the robot counts of the International Federation of Robotics, which are sold under licence, and a Mexican census extract from IPUMS International. The exposure measures are therefore taken as the author built them.
- It covers Table 1 only. The other tables and figures of the paper, the first-stage test statistics printed under Table 1 (such as the Kleibergen-Paap F) and the industry-level analysis are not translated.
- The 62 million working-age population behind the 270,000 jobs is taken from the text; it is not computed.
- It says nothing on whether the identification strategy is right.

## 6. Choices the paper does not state

The full list is in `out/choices.tsv`. The ones that matter:
- Weights are analytic weights on the 1990 working-age population. Without them the result is the column 4 figure.
- Clustered standard errors carry no finite-sample factor in the two-stage least squares, as in the user-written Stata command the author used.
- The mean exposure of 0.30 used for the national figure is the weighted mean over the 3,610 rows of the main regression. The 0.81 of the appendix summary table is a different measure (the 1993 to 2015 long difference).
- 23 of the variables are stored in single precision. They are widened exactly to double precision, as Stata does when it computes.

## 7. How to get the data

The only input is the author's package, replication_package_faber20.zip, from Mendeley Data (https://doi.org/10.17632/9f59b854p6.1, version 1, CC BY 4.0). Mendeley Data refused a script download, so the file is fetched from the dataset page in a browser. Its sha256 (in `inputs/SOURCES.tsv`) equals the one Mendeley Data publishes for the file, and the code checks it. This repository holds no data.

## 8. How to run it

Python 3.11 with numpy 1.26 and pandas 2.2 (no other package). Put the zip in `inputs/`. From the folder `improved/`:

```
python3 code/run_all.py inputs
python3 test/run_tests.py inputs
```

The results go to `out/`: `checks.txt` (each check with its pair of numbers), `table1.tsv` (every robot coefficient of Table 1 with the author's log and table values beside it), `choices.tsv`, `dropped_in_fe.txt` (the regressors that the commuting-zone fixed effects of column 6 remove). The output of the tests is in `out/tests.txt`.

## 9. Files

- The author's package is not copied; it is at the address in section 7.
- `improved/README.md`: what each file does.
- `improved/code/`: `run_all.py` (the run and the checks), `stata_reader.py` (reads the data, the do-file commands and the author's logs and tables from the zip), `estimators.py` (least squares, two-stage least squares, clustered errors, fixed effects).
- `improved/test/run_tests.py`: the tests that must fail.
- `improved/inputs/SOURCES.tsv`: the input, its address and its hash.
- `improved/out/`: the results, checks and tests of the run.
- `improved/log/frozen.txt`: the rules and choices written before the first run, with the dated additions.
