Civitas independent experiment — subtree frontier stage 1/2
Baseline: civitas_distance_policy_300y.zip (original model SHA256 1ca00fde90d1f4452c615d6acbdcd2ca9bf795e0f4cd4b8c754334be062acd1c).
Change: reachable borders of direct territories plus all descendants are eligible for diplomacy and attack; no ancestor/sibling-only frontier. Removed obsolete direct-border early exit. Applied same frontier principle to virtual faction submission. Transit within ultimate sphere is unchanged; actual attacker mobilization stays in attacking subtree, defender mobilization in entire defending sphere. Territorial acquisition, distances, 1.30 submission threshold, nearest war selection and other rules unchanged. No formal repository changes.
Reproduce from extracted archive root:
  python subtree_policy/build_subtree.py
  OPENBLAS_NUM_THREADS=1 python subtree_policy/test_subtree.py
Tests: archived year-300 static snapshot, synthetic nested hierarchy, and 5-year trial from original initialization at independence threshold 0.50. Resource allocation checked by existing capture assertions; residuals in test.log and local_annual.csv. The static candidate count is not a forecast. Full 300-year experiment reserved for stage 2.
