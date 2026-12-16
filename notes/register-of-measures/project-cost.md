# What this project costs

*Name: ratified 2026-10-18 (calef, convention-rulings Rule 3).*

*An appendix to [the register of measures](../register-of-measures.md).*

## Three units, and no fourth that adds them up

Milestone 519 (what this project costs, tracked where it cannot rot) refuses a single headline
number. Three audiences want three different ones. The comparison against the verification
literature wants person-weeks. The argument that the method is getting cheaper wants tokens with a
dated price. calef's own budgeting wants cash. The columns are `human_person_weeks`, `lane_tokens`
with `lane_wall_clock_hours` and `price_per_mtok_at_date`, and `cash_spend`.

### The shape of the numbers

Cash to date is under a thousand dollars all in. Against it stand eleven person-weeks of one
experienced engineer's full attention. Milestone 519's block says "about ten", written two days
before this column existed. The column counts eleven calendar weeks, 2026W29 through the current
partial 2026W39, so the difference is arithmetic rather than a correction. At any plausible rate for
that person's time, **the human cost is on the order of 99% of the economic cost and the machines are
a rounding error.** The honest claim is not that software became cheap. The scarce input is still a
person; what changed is how much one person's attention can be made to carry.

### The chart is a ratio: tokens per milestone

A total would say the project was busy. Millions of tokens per milestone built says whether the
method got cheaper, which is the claim principle 2 of `AGENTS.md` makes. It fell from 307 in 2026W34
to 73 and 68 in 2026W36 and 2026W38. Four caveats come with it:

- A milestone is not a fixed unit, as [landed each week](landed-each-week.md) argues at length. Here
  it is the denominator, so the problem is worse. A week that built one build-flag fix and a week
  that built a three-architecture bring-up divide by the same 1.
- 2026W35's 1,021 is the highest, and that week built 8 milestones against 2026W36's 49. Both numbers
  are real. Whether the week was expensive or merely undeclared cannot be answered from here. The
  pull-request series in [landed each week](landed-each-week.md) is the first place to look.
- The current week is always understated. Its tokens accumulate all week and its milestones land in a
  burst near the end.
- Four weeks are marked as not captured rather than drawn as zero. See the next section.

### The deadline, and what was already gone when the capture started

Every other column in `notes/project-metrics.md` is computed from a git revision. History backfills
by reading the tree at a past commit, which is how the mutation census, the velocity column and the
coverage cells were filled in retroactively. Token and wall-clock records are not in git. They
live in the agent harness's session records under `~/.claude/projects/`, on one laptop, outside this
repository, and nothing promises to keep them.

The first capture ran on 2026-09-21 and read 477 record streams. It found 2026W34 through 2026W39.
It found nothing at all for 2026W29 through 2026W33, the first five weeks of the project, against a
first commit on 2026-07-12. Those weeks are recorded as absent, not zero, in the CSV and on the
chart. An absent week averaged in as a zero would be a false figure that ends up published.

2026W37 is captured but should be treated as suspect. It reads 12.2 machine-hours against 110 to 133
on either side, in a week whose roadmap says 13 milestones were built. Either that week really was
quiet, or its records were rotated away before anyone looked. Nothing can tell those apart after the
fact. That is the argument for the snapshot described in
[reading the weekly series](reading-the-weekly-series.md), under *How the series stays current*.

### What `lane_wall_clock_hours` is, and what it conflates

It is the sum, over every record stream, of the gap between consecutive responses. `script/effort`
drops any gap longer than thirty minutes. A stream is one session or one subagent lane, so parallel
lanes add. Four lanes working for an hour is four hours here, and a week can exceed 168. It is an
effort figure, not an elapsed one.

It conflates queueing with work. A lane waiting on the merge queue, a gate or a rate limit looks the
same here as one thinking. The thirty-minute cut is a judgment, not a measurement. A longer gap is a
session left open overnight, and counting it would put a sleeping laptop in the total.
`IDLE_GAP_S=600 script/effort` shows how much the choice moves.

### Two dollars, and which one is which

Milestone 519 is sharpest about this refusal. This project pays a fixed monthly subscription, so the
marginal cost of one more lane is zero dollars. `cash_spend` is what was actually paid: $200 a month
since 2026-07-12, plus $271.81 of hardware on 2026-08-15.

`price_per_mtok_at_date` is a shadow price, and it is a rate rather than a total on purpose. It is
that week's own token mix priced at vendor list rates. A reader who wants the shadow figure multiplies
it by `lane_tokens` and knows exactly what they have multiplied. **Quoting one of these two numbers
while implying the other is dishonest, so neither appears without its label.** Both rates and
purchases live in [notes/project-metrics/ledger.md](../project-metrics/ledger.md), which is appended
to by hand and never regenerated.

The blended rate moves with the mix, not only with prices. It runs from $0.30 to $0.78 per million
tokens across the captured weeks, while no published price changed. This tree's work divides roughly
half and half between `claude-opus-5` and `claude-sonnet-5` by token. A cache read also lists at a
tenth of an input token, so a week that cached well reads cheap.

$200 of real spend is outside this series, and that is not rounding. calef dates the subscription
2026-07-12, a Sunday, which is 2026W28. The first commit is 2026-07-13 UTC and the series starts at
2026W29. A week gets a row only when a commit fell in it, so `cash_spend` sums to $671.81 against
$871.81 actually paid. `script/metrics` prints the discrepancy on every run rather than folding it
into a neighboring week.

### `human_person_weeks` is a statement, and will stay one

It is 1.0 per calendar week, because calef works on nife full time. It is not a measurement. Nothing
will make it one without time tracking, and milestone 519 refuses that: a person required to log
hours stops volunteering the honest ones, and the metric is then worth less than what it displaced.
The only thing ever asked of him is a correction when the datum stops being true. The column is
carried through every rewrite, so a hand-edited week survives the next backfill. It is accurate to
the bucket the comparisons need and no better: seL4 at about eleven person-years plus nine more for
the proof, and Atmosphere at 1.5 person-years on verification.

## Known limitations

These moved here from `notes/project-metrics.md`'s `BUGS` on 2026-09-24, when that page passed its
3,000-word budget; they describe the columns this appendix argues, so this is where a reader of them
arrives.

- The cost columns can stop updating and the charts will not say so. They will simply stop
  gaining weeks, and an absent week is drawn as absent, which is correct and is also exactly what a
  dead capture looks like. `script/cadence-check` is the thing that speaks, and it speaks on
  patagonia through `helpers/trunk-health.sh`, which inherits that watcher's own recorded gap: a
  machine asleep is a watcher not watching.
- **`lane_tokens` counts this project's whole session, not its lanes.** Every response in a record
  stream filed under the nife project directory counts, including a maintainer answering a question,
  a review, and this page being written. It is the cost of the project, not the cost of the code,
  and the name is narrower than the thing.
- Machine effort cannot be attributed to a milestone, so the chart's ratio is a weekly average
  over everything that happened rather than a per-milestone cost. The raw material for the join is on
  disk (every record carries a `gitBranch`, and a lane's branch is named for its milestone).
  The join is deliberately not built: a branch is not a milestone, and a wrong attribution is worse than
  none.
- **`price_per_mtok_at_date` restates old weeks at the newest rate in the ledger.** The ledger is
  appended to, and nothing reads a rate as of a week; the last row for a model wins. A rate change
  would therefore re-price history, which is the same restatement hazard this page opens with and is
  worse here because a dollar figure reads as a measurement.
- **$200 of the subscription is outside `cash_spend` and stays outside it.** It was paid in 2026W28
  and the series has no row for that week, because no commit fell in it. `script/metrics` prints the
  amount on every run; nothing folds it into a neighbor, because that would put money in a week it
  was not spent in to make a column sum tidily.
