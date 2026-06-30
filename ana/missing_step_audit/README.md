# Missing-Step Audit

This audit covers the 14 missing DOWNLOAD/OUTBOUND_CONN/EXFIL anchors reported for the multi-source setting.
Only defender-visible victim-side telemetry is scanned; attacker-side logs and ATT&CK navigator JSON files are excluded.

The `prelim_*` columns are a triage aid. Use `manual_cause` and `manual_notes` after human verification as the paper/rebuttal source of truth.

## Cause Summary

| Cause | Count |
|---|---:|
| A. Evidence absent | 2 |
| C. Conservative-rule miss | 9 |
| D. Semantic ambiguity | 3 |

## Audit Table

| Scenario | Missing anchor | Raw-log evidence | Joinable | Preliminary cause | Evidence pointers |
|---|---|---|---|---|---|
| SC1 | DOWNLOAD | yes | yes | C. Conservative-rule miss | sanidata/sc1/windows/azure_conn.csv:597; sanidata/sc1/windows/azure_conn.csv:629; sanidata/sc1/windows/azure_conn.csv:696; sanidata/sc1/windows/azure_conn.csv:769; sanidata/sc1/windows/azure_conn.csv:863; sanidata/sc1/windows/azure_conn.csv:884; sanidata/sc1/windows/azure_conn.csv:953; sanidata/sc1/windows/azure_conn.csv:1047 |
| SC1 | OUTBOUND_CONN | yes | yes | C. Conservative-rule miss | sanidata/sc1/windows/azure_conn.csv:597; sanidata/sc1/windows/azure_conn.csv:629; sanidata/sc1/windows/azure_conn.csv:696; sanidata/sc1/windows/azure_conn.csv:769; sanidata/sc1/windows/azure_conn.csv:863; sanidata/sc1/windows/azure_conn.csv:884; sanidata/sc1/windows/azure_conn.csv:953; sanidata/sc1/windows/azure_conn.csv:1047 |
| SC1 | EXFIL | yes | yes | D. Semantic ambiguity | sanidata/sc1/windows/azure_conn.csv:597; sanidata/sc1/windows/azure_conn.csv:629; sanidata/sc1/windows/azure_conn.csv:696; sanidata/sc1/windows/azure_conn.csv:769; sanidata/sc1/windows/azure_conn.csv:863; sanidata/sc1/windows/azure_conn.csv:884; sanidata/sc1/windows/azure_conn.csv:953; sanidata/sc1/windows/azure_conn.csv:1047 |
| SC2 | OUTBOUND_CONN | yes | yes | C. Conservative-rule miss | sanidata/sc2/azure_events.csv:558; sanidata/sc2/azure_events.csv:25408 |
| SC3 | DOWNLOAD | yes | yes | C. Conservative-rule miss | sanidata/sc3/eve.json:37392; sanidata/sc3/eve.json:37393; sanidata/sc3/eve.json:45276; sanidata/sc3/eve.json:45277; sanidata/sc3/eve.json:47588; sanidata/sc3/eve.json:47589; sanidata/sc3/eve.json:51338; sanidata/sc3/eve.json:51339 |
| SC3 | EXFIL | yes | yes | C. Conservative-rule miss | sanidata/sc3/eve.json:60524; sanidata/sc3/eve.json:60608; sanidata/sc3/eve.json:60630; sanidata/sc3/eve.json:60657; sanidata/sc3/eve.json:60736; sanidata/sc3/eve.json:60826; sanidata/sc3/eve.json:60517; sanidata/sc3/eve.json:60518 |
| SC4 | EXFIL | yes | yes | D. Semantic ambiguity | sanidata/sc4/eve.json:31396; sanidata/sc4/eve.json:31487; sanidata/sc4/eve.json:31489; sanidata/sc4/eve.json:31605; sanidata/sc4/eve.json:31700; sanidata/sc4/eve.json:31705; sanidata/sc4/eve.json:37355; sanidata/sc4/eve.json:37531 |
| SC5 | DOWNLOAD | yes | yes | C. Conservative-rule miss | sanidata/sc5/azure_events.csv:585; sanidata/sc5/azure_events.csv:604; sanidata/sc5/azure_events.csv:583; sanidata/sc5/azure_events.csv:579; sanidata/sc5/azure_events.csv:580; sanidata/sc5/azure_events.csv:581; sanidata/sc5/azure_events.csv:582; sanidata/sc5/azure_events.csv:584 |
| SC5 | OUTBOUND_CONN | no | no | A. Evidence absent |  |
| SC5 | EXFIL | no | no | A. Evidence absent |  |
| SC6 | DOWNLOAD | yes | yes | C. Conservative-rule miss | sanidata/sc6/victim/azure_events.csv:3285; sanidata/sc6/victim/azure_events.csv:3286; sanidata/sc6/victim/azure_events.csv:3287; sanidata/sc6/victim/azure_events.csv:3288; sanidata/sc6/victim/azure_events.csv:3289; sanidata/sc6/victim/azure_events.csv:3290; sanidata/sc6/victim/azure_events.csv:3291; sanidata/sc6/victim/azure_events.csv:3294 |
| SC6 | OUTBOUND_CONN | yes | yes | C. Conservative-rule miss | sanidata/sc6/victim/azure_events.csv:4; sanidata/sc6/victim/azure_events.csv:31; sanidata/sc6/victim/azure_events.csv:49; sanidata/sc6/victim/azure_events.csv:50; sanidata/sc6/victim/azure_events.csv:53; sanidata/sc6/victim/azure_events.csv:54; sanidata/sc6/victim/azure_events.csv:55; sanidata/sc6/victim/azure_events.csv:56 |
| SC6 | EXFIL | yes | yes | D. Semantic ambiguity | sanidata/sc6/victim/azure_events.csv:4415; sanidata/sc6/victim/azure_events.csv:6515 |
| SC7 | DOWNLOAD | yes | yes | C. Conservative-rule miss | sanidata/sc7/zeek_files.csv:568; sanidata/sc7/zeek_files.csv:306; sanidata/sc7/zeek_files.csv:310; sanidata/sc7/zeek_files.csv:314; sanidata/sc7/zeek_files.csv:318; sanidata/sc7/zeek_files.csv:320; sanidata/sc7/zeek_files.csv:327; sanidata/sc7/zeek_files.csv:331 |
