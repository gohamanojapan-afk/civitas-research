Stage 3/3: integrated long-run test.
Exact stage2 source matched archive, no model changes. The previous local 10-year result reproduced. Both ON and OFF use original seed-spread P,K (44,257.013 population), 91 tiles, fragmentation and existing distance/diplomacy/war policies. OFF disables absorption only as an additional control. Planned cap 300 years and 50 years unchanged ultimate sphere; both stopped at year 60 after unifying under capital 69 at year 10. Internal absorption does not reset the stability clock; this is not a test of eventual direct annexation beyond year 60. Source, data and validation included. No official repository change, commit or CI.
Reproduce from archive root:
 OPENBLAS_NUM_THREADS=1 python absorption/run_long.py on
 OPENBLAS_NUM_THREADS=1 python absorption/run_long.py off
 mkdir -p /mnt/data
 OPENBLAS_NUM_THREADS=1 python absorption/report_long.py
