---
status: AMENDED
raised: 2026-12-26
decided: 2026-12-26
ratified_by: calef
---

# 344. Which model writes which review

*(The section number is provisional until the merge queue lands it.)*

The rulings of 2026-12-25 and 2026-12-26 (UTC) recorded on
[nifeos/record#966](https://github.com/nifeos/record/issues/966#issuecomment-8101350254)
and [nifeos/agent_workflow#699](https://github.com/nifeos/agent_workflow/issues/699#issuecomment-8101350241)
set the rules below. [nifeos/record#966](https://github.com/nifeos/record/issues/966#issuecomment-8206108719)
records the ruling of 2026-12-29 (UTC); its source is the body of
[nifeos/agent_workflow#982](https://github.com/nifeos/agent_workflow/issues/982).

## The rule in force

1. Every plan review of a lane that is not security work runs on Claude Sonnet 5.6, the first and
   each repeat.
2. A repeat plan review of a security lane runs on Claude Sonnet 5.6. The first plan review and the
   final review of a security lane run on Claude Opus 5.6, as does every code review. A plan review
   with no readable history, and in doubt, runs on Opus 5.6.
3. GPT-6.2 Sol and DeepSeek V4.1 Flash 1214 write no reviews.
4. If Opus code reviews block 3 of the first 20 lanes whose repeat plan review ran on Sonnet, for a
   fault already visible in the plan, repeat plan reviews go back to Opus. The count and the
   change to the factory are on [nifeos/agent_workflow#699](https://github.com/nifeos/agent_workflow/issues/699).

This paragraph is not a ruled rule. `script/review_wait` in nifeos/agent_workflow runs a Sonnet
review that declines, fails, times out or ends without a review once more on Opus. It does so
under item 4 of the scope of
[nifeos/agent_workflow#699](https://github.com/nifeos/agent_workflow/issues/699).

## The rule for tests

The scope of [nifeos/record#966](https://github.com/nifeos/record/issues/966) gives two rules for
tests, not a ruling. Whoever proposes a test of a review model reads this decision first. Nobody
runs a set listed here again on the same model version, unless the decision says that the set was
too small to answer. Whoever scores a new result adds it to this decision.

A decision of 2026-12-30 (UTC) recorded on [comment
8233190312](https://github.com/nifeos/record/issues/966#issuecomment-8233190312) gives what counts
as a blocking defect in tests of review models. A defect is blocking when its effect is a security
hole, lost data, a check that passes bad work, correct work blocked, or a wrong result. A text that
is only confusing does not block, and a text that leads its reader to do the wrong thing counts as
a wrong result. It replaces the reviewers' own opinion of what blocks. That opinion judged the
tests of 2026-12-25 and 2026-12-26; the next comparison uses defects found after the merge and
proved by a failing test, each classed by its effect.

## Reviewer tests

The main table from [nifeos/record#966](https://github.com/nifeos/record/issues/966), with the two
rows marked "under way" filled from [comment
8101188825](https://github.com/nifeos/record/issues/966#issuecomment-8101188825). The full
method, limits, notes and later results are in the
[appendix](0344-which-model-writes-which-review/reviewer-tests.md).

| Set |  | Opus 5.6 | Sonnet 5.6 | GPT-6.2 Sol | DeepSeek 1214 |
|---|---|---|---|---|---|
| 19 first plan reviews | serious problems raised, of 29 | 24 | 21 | 17 | 12 |
|  | of the 7 about security | 5 | 4 | 4 | 3 |
|  | wrong findings raised | 0 | 1 | 23 | 12 |
| 9 repeat plan reviews | serious problems raised, of 10 | 8 | 8 | not run | 3 |
|  | of the 5 about security | 4 | 5 | not run | 1 |
|  | wrong findings raised | 0 | 2 | not run | 6 |
| 10 repeat code reviews | serious problems raised, of 1 | 1 | not run | not run | 0 |
| 15 first code reviews | serious problems raised, of 15 | 14 | 6 | not scored | not scored |
|  | the same without 3 failing checks, of 12 | 11 | 6 | 7 | 3 |
|  | wrong findings raised | 0 | 1 | 7 | 4 |

The score of Opus 5.6 on the 15 first code reviews measures nothing, and nobody may use it. The
15 are the cases where Opus had blocked each one. The review scored as Opus is that same blocking
review, the list of serious problems began with those reviews, and the judges run on Opus. Of the
12 problems without the 3 failing checks, GPT-6.2 Sol raised 7, DeepSeek V4.1 Flash 1214 3,
Mistral 5 Flash 3, Muse Ember 1.1 0 and GPT-6 Luna 1 on 11 of the 15. The appendix has the tables
and their limits.

Sonnet used about half to 60 percent of the Claude allowance Opus used for a first plan review:
about 60 percent in [nifeos/record#966](https://github.com/nifeos/record/issues/966), and about
half in [comment
8102887715](https://github.com/nifeos/record/issues/966#issuecomment-8102887715). Every Claude
review runs at effort medium, the default the results left unchanged. Opus at low effort raised 23
of 30 serious problems on the first plans and failed the pre-set bar on first code reviews (9 of
12 against 10), so effort stays medium. Kimi K3.2 Flash raised 15 of 30 and did not replace
Sonnet. The 10 repeat code reviews hold one serious problem, so nobody uses them again.

DeepSeek V4.1 Flash 1214 ran at its default effort in every set. At `max` effort, as final reviewer
of simple code changes in the trial of
[nifeos/agent_workflow#762](https://github.com/nifeos/agent_workflow/issues/762), it failed the
pre-set bar after 2 of the 20 pairs. It had missed 2 serious problems that Claude Opus found, and
the bar allowed at most 1 missed over the 20. The final review of simple code changes stays on
Claude Opus, and the trial is not repeated on this version. GPT-6.2 Sol and GPT-6 Luna failed the
bar for the 15 first code reviews, and nobody tests either again on this version; the appendix has
the results.
