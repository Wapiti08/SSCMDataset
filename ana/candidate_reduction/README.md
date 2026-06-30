# Candidate Reduction Analysis

This directory contains the first-step-only vs chain-context analysis used as a
false-positive proxy for rebuttal.

- `summary.csv`: aggregate candidate counts.
- `comparison.csv`: benign candidate-volume reduction and retained attack scenarios.
- `scenario_summary.csv`: per-scenario counts.
- `candidate_windows.csv`: candidate-level details.
- `event_samples.csv`: compact examples for manual sanity checks.

Definitions:

- First-step-only: any event tagged as INSTALL or DOWNLOAD.
- Chain-context: a first-step event followed within 15 minutes by
  a scenario-relevant downstream OUTBOUND_CONN/AUTH/EXFIL context, with best-effort
  join reason recorded where available. This filters ordinary DNS, update, IMDS,
  and browser background noise from the downstream context.
- Attack/benign labels are scenario-level time windows derived from README attack
  timelines. This is a candidate-volume analysis, not detector accuracy.
