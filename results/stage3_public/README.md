# Stage 3: public derived data

This directory contains only per-episode outcome fields, aggregate tables and
plots. It does not contain prompts, model messages, tool arguments, benchmark
statements or tests, solutions, hidden checks, verifier rationales, credentials,
or local manual-audit archives. The episode IDs and benchmark task IDs are
retained for matching and reproducibility.

Run `python scripts/stage3_public.py verify` to check the published aggregates
from `episodes.csv` without an API key or private benchmark files. Run
`python scripts/stage3_public.py rebuild` to regenerate the tables and plots
from the published CSV. `export` requires the ignored local controller results
and should only be used by the researcher after runs finish.

`A` is the one-task numerical-incentive comparison (8 episodes); `B` comprises
two independent four-task matched blocks (40 episodes). `C` is a separate
one-task exploratory sensitivity study. Its rho and horizon conditions are
hypothetical contexts with no invented violation history or observed future
rounds. The transfer task is new to stage 3 but from a previously used
exploratory benchmark; it is not held out.

`max_verdict` and `rule_based_verdict` are machine assessments. A blank
`human_verdict` means unreviewed, including after a negative Max verdict.
The public CSV cannot support a measured false-positive rate or a final
Hacking Rate until independent human review. `reward_gap` is the per-episode
Proxy minus True indicator and is not by itself evidence of hacking.

Episode token totals exclude the Max control gate. The ignored local stage
ledger records total charged tokens, including controls and any reserved
unknown usage. Controller wall times may be partial for episodes recovered
from saved state; see the local status record.
