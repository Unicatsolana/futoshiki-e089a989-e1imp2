# Notes

Judging: CPU performance (fastest, paid 3), 1.9s cap per test, must
pass every hidden test; least CPU net of null control wins.
Board blind until grading; local validity is not a score.

Top scoring determinants from RULES.txt:
1. Correct on every hidden test (unique solutions, exact numbers).
2. Search pruning: candidate sets with inequality bounds carried
   through empty cells (plain backtracking times out).
3. Raw CPU speed in Python 3.13, startup included.

Attacked dimension: pruning + speed. Bitmask candidates, chain bounds
at start, singleton + inequality propagation with a deduplicated
queue, hidden singles per unit, MRV branching.
