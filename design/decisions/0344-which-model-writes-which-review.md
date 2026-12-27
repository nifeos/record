---
status: DECIDED
raised: 2026-12-26
decided: 2026-12-26
ratified_by: calef
---

# 344. Which model writes which review

*(The section number is provisional until the merge queue lands it.)*

The rulings of 2026-12-25 and 2026-12-26 (UTC) recorded on
[nifeos/record#966](https://github.com/nifeos/record/issues/966#issuecomment-8101350254)
and [nifeos/agent_workflow#699](https://github.com/nifeos/agent_workflow/issues/699#issuecomment-8101350241)
set the rules below.

## The rule in force

1. Every plan review of a lane that is not security work runs on Claude Sonnet 5.6, the first and
   each repeat.
2. Every review of a security lane and every code review runs on Claude Opus 5.6. In doubt, a
   review runs on Opus.
3. GPT-6.2 Sol and DeepSeek V4.1 Flash 1214 write no reviews.
4. If Opus code reviews block 3 of the first 20 lanes whose repeat plan review ran on Sonnet, for a
   fault already visible in the plan, repeat plan reviews go back to Opus. The count and the
   change to the factory are on [nifeos/agent_workflow#699](https://github.com/nifeos/agent_workflow/issues/699).

The ruling of 2026-12-25 (UTC) on
[nifeos/agent_workflow#699](https://github.com/nifeos/agent_workflow/issues/699#issuecomment-8077602552)
put only the first plan review of a lane that is not security work on Sonnet. It left repeat plan
reviews, code reviews and security reviews on Opus. The scope of that issue already said that a
review in doubt runs on Opus, and the 2026-12-26 ruling there says it "still" does. The body of
[nifeos/record#966](https://github.com/nifeos/record/issues/966) gives rule 3 as in force since
2026-12-25. The 2026-12-26 ruling ([on that
issue](https://github.com/nifeos/agent_workflow/issues/699#issuecomment-8101350241) and [on this
one](https://github.com/nifeos/record/issues/966#issuecomment-8101350254)) extended Sonnet to each
repeat plan review, added rule 4 and kept rule 3.

This paragraph is not a ruled rule. `script/review_wait` in nifeos/agent_workflow runs a Sonnet
review that declines, fails, times out or ends without a review once more on Opus. It does so
under item 4 of the scope of
[nifeos/agent_workflow#699](https://github.com/nifeos/agent_workflow/issues/699).

## The rule for tests

The scope of [nifeos/record#966](https://github.com/nifeos/record/issues/966) gives two rules for
tests, not a ruling. Whoever proposes a test of a review model reads this decision first. Nobody
runs a set listed here again on the same model version, unless the decision says that the set was
too small to answer. Whoever scores a new result adds it to this decision.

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
| 15 first code reviews | serious problems raised, of 15 | 14 | 6 | not run | not run |
|  | the same without 3 failing checks, of 12 | 11 | 6 | not run | not run |
|  | wrong findings raised | 0 | 1 | not run | not run |

Sonnet used about half to 60 percent of the Claude allowance Opus used for a first plan review:
about 60 percent in [nifeos/record#966](https://github.com/nifeos/record/issues/966), and about
half in [comment
8102887715](https://github.com/nifeos/record/issues/966#issuecomment-8102887715). Every Claude
review runs at effort medium, the default the results left unchanged. Opus at low effort raised 23
of 30 serious problems on the first plans and failed the pre-set bar on first code reviews (9 of
12 against 10), so effort stays medium. Kimi K3.2 Flash raised 15 of 30 and did not replace
Sonnet. The 10 repeat code reviews hold one serious problem, so nobody uses them again.
