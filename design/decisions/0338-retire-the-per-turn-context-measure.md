---
status: DECIDED
raised: 2026-12-11
decided: 2026-12-11
ratified_by: calef
---

# 338. The per-turn context measure is retired

*The merge queue mints this section's number; 338 holds the place until then.*

The per-turn context series is retired. It answered what a turn carried, as a mean prompt per
request, a cache-read share and a peak prompt, computed from session records on one machine. It was
not collected reliably: a week nobody captured was gone for good, and the records are not in git.
The history it did collect was not valuable enough to keep.

`script/effort` no longer counts requests or a peak prompt, and `script/metrics` no longer writes
`context-per-turn.csv` or draws `context-per-turn.svg`. The columns are gone from
`notes/project-metrics/` in nifeos/nife. The token columns stay, because milestone 519 (what this
project costs) reads them.

Milestone 645 (a session length limit, and what it would be set from) is refused by this decision.
Its trigger was the per-turn distribution, and the instrument that would have produced it is gone.
The independent session-level measurement in
[what a session carries](../../notes/what-a-session-carries.md) stays; it sets no threshold, and
this decision does not answer the session-length question.
