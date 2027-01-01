Stage 2/2. Run from archive root:
for s in 40 45 50; do OPENBLAS_NUM_THREADS=1 python subtree_policy/run300.py "$s"; done
python subtree_policy/summary300.py
python subtree_policy/plot300.py
python subtree_policy/final_map.py
Model source matches the stage1 validated source byte for byte. 300-year trials from the same 91-tile initial P,K, only independence thresholds varied. Immediate baseline is the previous distance-policy 300-year experiment (direct-frontier policy). All three thresholds yielded identical output, no independence. All politics occurred in year 1: 6 wars (2 attack wins), 86 submissions; 89 direct states and 3 spheres, root 29: 89 tiles, roots 69 and 78: one tile each. No full political unity; stable political state from year 1 through 300. Resource conservation assertions exercised on actual captures; annual and cumulative balance residuals in logs/CSV. No formal repository changes.
