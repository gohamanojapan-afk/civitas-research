Civitas independent simulation: 300 years, independence thresholds 0.40, 0.45, 0.50.
No changes to model source (extracted from civitas_repeat_submission_100y.zip). No changes to official Civitas.
Initial P and K from the original outward-only experiment at time 1000. All other parameters unchanged, including 1.69 submission ratio and repeated submission.
Reproduce from archive root with Python, numpy, pandas, scipy, matplotlib:
  for s in 40 45 50; do python experiment/compare_repeat300.py "$s"; done
  python experiment/plot_repeat300.py
The comparison script validates all four frames against the previous 100-year CSVs with rtol=1e-9, atol=1e-8, and tests mass balance and unique declarations.
repeat300_*: 300-year CSVs (annual, tile, battle, diplomacy) and summary. repeat_40/45/50_*: original 100-year reference CSVs.
Maps: direct state (owner), sphere (root). IDs and colors remain consistent with previous maps. All annual tile states are included, not only map snapshots.
Logs contain residuals and events. Annual deaths are continuous simulation values, not integer people. Resource allocation and K balance assertions are part of unchanged model.
The input is a single deterministic scenario; results do not establish universal convergence.
