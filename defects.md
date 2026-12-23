# Defects

| # | Found in | Expected vs observed | Cause | Fix | Retest |
|---|---|---|---|---|---|
| D1 | Local test | 12 case rows read; 14 found | The test's filter also matched other table rows | Match T0 and T1 rows only | Local suite passes |

Live defects are added after real calls. Failed runs stay in calls.csv.
