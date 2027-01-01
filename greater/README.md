# Cagework 2.0 · Greater Than

50,000 original Greater Than puzzles join the existing 50,000 Classic puzzles. Choose Greater Than on the home screen. Both modes remember their own progress, records and preferences. The daily game remains in Classic. The puzzle number on the pause and completion screens is stable within a level for this bank.

## How to play

Every row, column and 3×3 box contains 1 through 9 once. No digit repeats within a dashed cage. Each sign compares the **totals of the two cages**. The narrow end points to the smaller total, a bar allows a tie, and an equals sign requires a tie. A blank corner means the sum is unknown. For example, a two-cell cage greater than 16 must contain 8 and 9. A second two-cell cage equal to it must also total 17, so those cages cannot both sit entirely in the same row.

Auto Notes uses placements and propagates bounds through signs. It intentionally leaves candidates that require more advanced deductions to eliminate. Sum counts printed clues for whole cages and entered values elsewhere. Hidden solutions are used for Check and completion, never to generate candidate notes.

## Evidence and limitations

The [rules](https://www.dailykillersudoku.com/rules) and [public archive](https://www.dailykillersudoku.com/search?d=5&so=0&t=4&tmin=0&p=1) informed the design. The benchmark covers 763 distinct Greater Than puzzles with IDs from 1730 to 32612. The archive reports 972,739 attempts, 371,200 solves and 330,396 hint-free solves across this sample. These are events, not distinct players. The sample combines spaced archive pages and level-filtered pages. It overweights higher levels. No reference grids or solutions are included.

| Level | Reference puzzles | Median of published mean times | Cagework puzzles | Median rounds | Needed more than basic rules | Needed extended subset rules |
|---|---:|---:|---:|---:|---:|---:|
| 5 | 50 | 33 min | 8,334 | 19 | 2,753 | 0 |
| 6 | 75 | 30 min | 8,334 | 22 | 6,800 | 0 |
| 7 | 99 | 36 min | 8,333 | 24 | 8,027 | 0 |
| 8 | 169 | 35 min | 8,333 | 27 | 8,292 | 216 |
| 9 | 161 | 33 min | 8,333 | 29 | 8,330 | 3,241 |
| 10 | 209 | 43 min | 8,333 | 34 | 8,333 | 6,780 |

A round updates many cells at once. Counts measure work under a particular solver. Basic rules include feasible digit assignments to cages, comparison bounds, singles, pairs, locked digits and box-line interactions. The next pass cancels known cages in regions totaling 45, 90 or 135 and derives possible assignments for up to four residual cells. The extended pass uses larger subsets and constraints on digits that a Sudoku house forces into a cage. “Needed” means the weaker solver stalled. People may discover shorter paths.

## How ratings work

The model uses 28 features describing cage sizes, visible combinations, hidden sums, comparison topology and deduction progress. It never sees the site's level as an input. A 180-tree Extra Trees regression estimates log mean time, log smoothed attempts per solve and log smoothed solves per hint-free solve. Six held-out folds keep blocks of 250 neighboring puzzle IDs together. Out-of-fold Spearman correlations were **0.530**, **0.502** and **0.513** respectively. The site's level alone correlated 0.302 with reported time on this sample. These results describe the reference sample only.

The three predicted ranks carry 60%, 25% and 15% of the human-data component. Its weight is 48% of the overall score. The remaining 52% measures cumulative candidate load, rounds, slow steps and stalls under weaker rule sets. The selection favors agreement between both measures, preserves difficult puzzles requiring the extended rules, and divides the sorted selection into six equal-sized groups. These weights are engineering choices. The ranking is provisional.

Median time proxies by level are 26.5, 27.8, 28.6, 29.3, 30.6 and 34.2 minutes. **Do not use these as player time estimates.** Only 86 of 763 reference boards finished under the intermediate solver, whereas 39,763 new boards do. The original boards may need additional techniques, particularly at the top end. Older puzzle pages, selection by stronger players, retries and hints can all affect time. Starts and abandonments do not identify the reason a player stopped.

## Quality checks and next calibration

All 50,000 boards have distinct answer grids and clue encodings. Each passed row, column, box, cage connectivity, distinctness, printed totals and comparison checks. The validator starts from clues alone, reduces each cell to one candidate using sound deductions, and compares the result with the stored solution. This establishes uniqueness conditional on the solver implementation. Removing all signs stalls that solver on every selected board. This is a test of the signs collectively. The app decoder separately checked 640,724 borders, plus note and hint consistency on 516 partial boards. Mobile Chromium exercised mode selection, notes, coaching and restoration. Native iPhone testing is still outstanding.

For the next pass, give each tester matched adjacent levels in varying order. Record the puzzle number, active minutes, completion or abandonment, hints, and which puzzle felt harder. Include abandoned games. Compare within each tester, inspect reversed pairs, then retest revised thresholds on fresh boards with different testers. No telemetry was added.

## Reproduction

On the cagework-2-gt branch, Codemagic runs greater/install.py after the 1.0 installer. It checks the bank and bundle SHA-256 digests and sets the iOS version to 2.0. The files in this directory leave main unchanged. The separate research package includes observations.csv (ID, label, minutes, attempts, solves, hint-free solves, then features), ratings.csv, generation code, solver, verifier and browser tests. Run python rate.py for cross-validation. Run bash reproduce.sh on Linux with GCC, OpenMP, Python, NumPy, SciPy and scikit-learn to regenerate the selection. The included bank is authoritative across software versions.
