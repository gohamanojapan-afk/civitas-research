Stage 2/2: unified external action policy, three 300-year repetitions, independence threshold 0.40/0.45/0.50. All other parameters fixed. Model source byte-identical to validated stage1. Stage1 first 5 years reproduced. Combined annual initiations unique per actor-year; all population, capacity, migration, soldier and square-law checks passed; existing resource transfer assertions active. All thresholds identical. 91 tiles of sphere 69 by year 10, 79 states retained, 38 wars (13 attack wins), 80 external submissions, 2 independences, 11 realignments, cumulative deaths 3179.144937, population 46374.677586. No direct political unity. Year 10 to 300 political map unchanged. Weak-first scheduling and post-defeat bargaining unchanged.
Reproduce from extracted archive root:
for s in 40 45 50; do OPENBLAS_NUM_THREADS=1 python unified_policy/run300.py "$s"; done
python unified_policy/summary300.py
python unified_policy/plot300.py
Baseline comparisons: distance_policy (direct borders), subtree_policy (descendant borders, repeated diplomacy). No Civitas formal repository changes, commits, or CI.
