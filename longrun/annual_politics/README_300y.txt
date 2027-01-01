Stage 2/2. Annual prewar politics + 50-year stability early stop. 40%,45%,50% all reached the 300-year cap; each had a sphere-change event every year (maximum stable streak 0), no unity at year-end. Source unchanged from stage1. Same initial P,K and previous politics policy as baseline comparison.
Run from extracted archive root:
  OPENBLAS_NUM_THREADS=1 python annual_politics/run300.py 50
  OPENBLAS_NUM_THREADS=1 python annual_politics/run300.py 40 --fast
  OPENBLAS_NUM_THREADS=1 python annual_politics/run300.py 45 --fast
  python annual_politics/summary300.py
  python annual_politics/plot300.py
Original 40 and 45 runs hit 120s budget; progress logs timeout40/45.log. Reruns used separate exact structural acceleration fast_annual.py (cached descendant membership, reject nonadjacent/overlapping pairs, same BFS and force equations, same sorting). 15-year exact equivalence on all 3 thresholds (check_fast2.log); exact event and parent comparisons at archived years 10,100,299 (check_late.log). No core source changed or parameters modified. 50 result used original implementation. First 5-year 50% regression passed against stage1. All annual right, population, capacity, resource capture, soldier balances and hierarchy assertions passed.
50% observed two-year repeating year-end sphere map from year 75; dominant 65-tile sphere alternates between roots 37 and 38. This is not equivalent to stability under agreed sovereign-ID criterion. All three keep changing even after early expansion; 40%,45% have wars in late years. No official repository changes, no commit or CI.
