Civitas distance calibration stage 1/3. Fictional 91-tile simulation.
Replayed all 300 years at independence thresholds 40%,45%,50%; original model unchanged.
build_dataset.py instruments only a temporary module with an observational callback, and verifies all original annual, tile, battle, diplomacy results against saved reference CSVs. Counterfactual battles call the original fight function on copies, before changing any troop or population quantities; diplomatic memberships are captured before submission. No counterfactual outcome changes real history.
Actual = fought battle, avoided = successful external submission (not internal faction realignment, failed demands, or candidates screened out under historical rules).
all_events.csv is event-level, all_units.csv includes all 91 tile states per event (parent 0 means no direct overlord, blank distance means unavailable; arrival times only for troops with positive strength). Distances are BFS tile steps, days = steps*4. Defense extra is a separate contingent at target, day 0. Event id links tables. All IDs 1-based.
unique_conditions.csv and unique_units.csv keep one event per exact physical condition (hash of per-tile mobilized A/B, distances of nonzero contingents, defense extra, target, capital, first-contact anchor, main selection mode). No rounding beyond native float64; distinct but similar events may still be correlated. Original event multiplicities retained. Identical 45/50 trajectories must not be treated as independent evidence. No independent test set yet.
Reproduce from extracted root with Python/numpy/pandas/scipy/matplotlib:
  for s in 40 45 50; do python calibration/build_dataset.py "$s"; done
  python calibration/combine_dataset.py
Stage 2 (not performed): fit distance curve with capture rate and count, using deduplicated conditions. Historical sample excludes candidates failing old selection; do not interpret as comprehensive prospective validation.
