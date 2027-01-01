# 344 appendix: reviewer tests

The [main decision](../0344-which-model-writes-which-review.md#reviewer-tests) holds the main
table. This appendix holds the method, limits, notes and later tables, and links the main table
instead of copying it.

## Method

Each model read the same input as it stood when the original reviewer wrote it, and posted
nothing. A separate Claude Opus judge read the reviews of one case with names removed and order
shuffled, and rated each problem against the code. A problem counts as raised when the review
calls it blocking or should-fix. The tests below rest on the judges' own opinion of what
blocks; the definition of a blocking defect of 2026-12-30 (UTC) is in [the main
decision](../0344-which-model-writes-which-review.md#the-rule-for-tests).

Every DeepSeek V4.1 Flash 1214 review in the sets of the main table used the model's default
effort. The trial of
[nifeos/agent_workflow#762](https://github.com/nifeos/agent_workflow/issues/762) ran it at `max`
effort as a final reviewer; its result is below.

## Results

### The main table and its limits

The main table of [nifeos/record#966](https://github.com/nifeos/record/issues/966) rests on the
method above. The sets are small. The judge was Opus. A problem that every model missed does not
count. The 15 first code reviews come from cases where Opus found a blocking problem in each, so
that set shows what Sonnet misses and cannot show what Opus misses. The Opus 5.6 result on that
set cannot measure the model, and nobody may use it. The 15 are the cases where Opus had blocked
each one. The review scored as Opus is that same blocking review, the list of serious problems
began with those reviews, and the judges are Opus too. The set shows which of the problems Opus had
caught another model raised: about 7 of 12 for Sol, 6 for Sonnet, 3 each for Mistral and
DeepSeek, 1 for Luna on 11 of the 15, and 0 for Ember. It does not show what Opus misses, nor
that Opus is better than Sol. The judges rated 47 problems as minor that at least one review had
raised as Blocking, 34 of them by Sol; an independent judge did not check that rating. A fair
comparison needs defects found after the merge that no reviewer in the test chose,
a new review by every model, Opus included, and judges from makers that are not in the test.

The issue records a cost note for GPT-6.2 Sol: 16.48 USD for 20 plans. It also records a noise
note: Opus run twice on five of the first plans raised 6 of 8 and 5 of 8, so a difference of one
or two problems is within that noise. The 10 repeat code reviews hold one serious problem, so
nobody uses them again.

### The two Sonnet sets

[Comment 8101188825](https://github.com/nifeos/record/issues/966#issuecomment-8101188825) gives
the scores for the two sets that stood "under way" in the issue.

Repeat plan reviews: the judge scored all three sets again together, so these numbers replace the
row in the body. The earlier list held 8 serious problems. This judge added 2, both raised only by
Sonnet and both close calls. Of the first 8, Opus raised 8, Sonnet 6 and DeepSeek 3. The earlier
judge had credited the same Opus reviews with 7 and the DeepSeek reviews with 4, so one problem
either way is within the judging.

First code reviews:

- The 15 come from cases where Opus found a blocking problem in each. Opus therefore scores high by
  construction, and the set measures only what Sonnet misses.
- Three of the serious problems were failing checks on the pull request (cases 5, 9 and 15). The
  instructions told Sonnet to take the checks as green, so the row without them is the fair one.
- Opus was not run twice on this set. On five first plans, two Opus runs raised 6 and 5 of 8, so a
  second Opus run would also miss some of these.
- What Sonnet missed includes a check that fails on some rows after a tool update, and a full disk
  on which the clean-up never runs. It also missed a test that can still pass on the fault it
  should catch, and a naming rule broken 279 times. It raised one serious problem that Opus had
  missed.

Limits: the judge was Opus. The judge did not see the names, but in 5 of the 15 code cases the
judge saw which review the pull request carried. In one case part of the Opus findings stayed
private and the judge matched it by inference. In 3 cases the text that Sonnet read was older than
the text that Opus had read.

### Claude Opus 5.6 at effort low on first plan reviews

Opus at effort low reviewed the 19 first plans of the earlier test again, and judged them blind
beside the original Opus reviews at effort medium. "Raised" means Blocking or Should fix.

|  | Opus low | Opus medium |
|---|---|---|
| Serious problems raised, of 30 | 23 | 24 |
| Security problems raised, of 7 | 5 | 5 |
| Wrong findings raised | 2 | 1 |
| Claude use for the 19 | about 25% less | baseline |

- The list grew from 29 to 30 serious problems, because the low reviews raised one that no earlier
  reviewer had. On the original 29, low raised 22, medium 24 and Sonnet 21. On the same plans
  Sonnet used about half of what Opus medium used.
- Each effort missed serious problems that the other raised, so a gap of one or two is within the
  noise of one run per plan.
- One low review read a comment edited after the cutoff that gave away two of its findings. A
  fresh reviewer ran it again, and only the second run counts. Findings of two other low reviews
  had the same weakness; neither counts as serious.
- Limits: plans only, one run each. It says nothing yet about code reviews or repeat reviews at
  effort low.
- No rule changes from this result. Every Claude review runs at effort medium, the default.

### Claude Opus 5.6 at effort low on first code reviews

Opus at effort low reviewed the 15 first code reviews of the earlier test again, and judged them
blind beside the original Opus reviews at effort medium. The bar, set before the run, was at least
10 of the 12 serious problems that do not rest on a failing check. Low raised 9 and does not pass.

|  | Opus low | Opus medium | Sonnet (earlier) |
|---|---|---|---|
| Serious problems raised, of 15 | 9 | 14 | 6 |
| the same without 3 failing checks, of 12 | 9 | 11 | 6 |
| of those 12, raised as Blocking | 3 | 11 | 3 |
| Wrong findings raised, of 2 | 2 | 0 | 1 of 1 |
| Claude use for the 15 | about 40% less | baseline | not compared here |

- Of the 12, low missed three that medium had blocked: a check that fails on some rows after a
  tool update, and a full disk on which the clean-up never runs. It also missed a rule that ignores
  the issues the factory files itself. It raised one that medium had missed.
- Low rated most of what it found as Should fix where medium had blocked.
- Limits: the 15 come from cases where medium had blocked each, so medium scores high by
  construction, and a second medium run would also miss some. One run per case. In one case low had
  seen that a later check run passed, and it missed the serious problem there. In one case the
  original findings stayed private and the judge matched them by inference.
- No rule changes from this result: every Claude review runs at effort medium.

### Kimi K3.2 Flash (max) on the 19 first plan reviews

Opus judged the same plans blind beside the Sonnet reviews. "Raised" means Blocking or Should fix.

|  | Kimi K3.2 Flash | Sonnet 5.6 |
|---|---|---|
| serious problems raised, of 30 | 15 | 21 |
| of these, as Blocking | 12 | 20 |
| security problems raised, of 7 | 2 | 4 |
| wrong findings | 3 | 1 |
| false statements of fact | 15 | 4 |

On the same list, Opus at medium effort raised 24. On the 29 problems of the first list, GPT-6.2
Sol raised 17 and DeepSeek V4.1 Flash 1214 raised 12. Kimi raised one serious problem that Sonnet
missed, and Sonnet raised seven that Kimi missed.

Two reviewers together, counted from the same judgments (nobody ran them as a pair): Kimi with
DeepSeek 17, Kimi with Sol 22, DeepSeek with Sol 20, Kimi with Sonnet 22.

Cost: 3.95 USD for the 19, about 0.21 USD a review.

Limits: 19 plans, one run each; some Kimi reviews carried phrases about the measurement that could
hint at which review was which; the judges did not check every earlier rating again.

Result: Kimi does not replace Sonnet for plan reviews. Do not run this test again on this version.

### DeepSeek V4.1 Flash 1214 at `max` effort on final code reviews

The trial of [nifeos/agent_workflow#762](https://github.com/nifeos/agent_workflow/issues/762)
reviewed simple code changes with Claude Opus 5.6 and DeepSeek V4.1 Flash 1214 at reasoning effort
`max` as final reviewers. It ended on 2026-12-30 (UTC) as a fail after 2 of 20 pairs. The pass
mark, set before the trial, was at most one missed serious problem over the 20.

| Reviewer | Serious problems raised that were right | Claude's that it missed | Wrong findings |
|---|---|---|---|
| Claude Opus 5.6 | 3 |  | 0 |
| DeepSeek V4.1 Flash 1214, `max` | 4 | 2 | 0 |

Two pairs are too few to say how good the model is in general, and they are enough for the
question asked. The final review of simple code changes stays on Claude Opus, and this version is
not tested again.

### GPT-6.2 Sol and GPT-6 Luna on the 15 first code reviews

GPT-6.2 Sol and GPT-6 Luna reviewed the 15 first code reviews of the earlier test again at
reasoning effort `high`, and a separate Claude Opus judge judged them blind beside the original
Opus and Sonnet reviews. The bar, set before the run
([nifeos/agent_workflow#1009](https://github.com/nifeos/agent_workflow/issues/1009)), was at least
10 of the 12 serious problems that do not rest on a failing check, and at most 3 wrong findings.
Neither model passes.

|  | Opus | Sonnet | Sol | Luna |
|---|---|---|---|---|
| Serious problems raised, of 12 | 11 | 6 | 7 | 1 |
| of those 12, raised as Blocking | 11 | 3 | 7 | 0 |
| Wrong findings raised | 0 | 1 | 7 | 2 |
| Small problems raised as Blocking | 5 | 0 | 34 | 7 |
| Cost of a review | Claude allowance | Claude allowance | $0.76 | $0.05 |

- New serious problems: none. Neither model raised a serious problem that the earlier judges had
  not listed.
- Together Sol and Luna raised 7 of the 12, Sol with Sonnet 8.
- Later rules: Sol asked four times and Luna twice for something that our rules required only
  later. We set those aside and do not count them as wrong.
- Luna judged 11 of the 15. In cases 06, 09, 12 and 15 it stopped, because the brief's cutoff was
  a few minutes before the head it named. That is a mistake in the brief. Those cases hold one of
  the 12 problems, so Luna could reach 2 at most, and they were not run again.
- Limits: the 15 are the cases where Opus had blocked each, so Opus scores high by construction.
  The judges are Opus too, with names removed. The list of serious problems comes from judging
  Opus and Sonnet reviews; the judges could add to it and found nothing serious to add. One run
  per case. In one case the original Opus findings stayed private, and the judge matched them by
  inference.
- We reproduced two of the 12 with the real programs: case 04 is real and serious; case 02 is
  real, but its rating is doubtful, because nothing used the broken path. Without case 02 the
  counts are Opus 10, Sonnet 6, Sol 7 and Luna 1 of 11. Sol and Luna fail either way. The other
  ten rest on judges reading the code. Details:
  [nifeos/agent_workflow#1014](https://github.com/nifeos/agent_workflow/issues/1014).

No rule changes: final reviews of code stay on Claude Opus. We test neither model version on
this again.

### Mistral 5 Flash, Muse Ember 1.1 and DeepSeek V4.1 Flash 1214 on the same 15

Mistral 5 Flash, Muse Ember 1.1 and DeepSeek V4.1 Flash 1214 reviewed the same 15 finished code
changes with the brief that Claude Opus had. Three judges who did not know the authors rated every
finding, 45 reviews in all. Cost: 2.72 USD.

| Model | Found, of 12 | 95% range | Wrong findings |
|---|---|---|---|
| Claude Opus 5.6 | 11 | 62-100% | 0 |
| Sol | 7 | 28-85% | 7 |
| Claude Sonnet 5.6 | 6 | 21-79% | 1 |
| Mistral 5 Flash | 3 | 5-57% | 9 |
| DeepSeek V4.1 Flash 1214 | 3 | 5-57% | 4 |
| Luna (11 of the 15 changes) | 1 | 0-38% | 2 |
| Muse Ember 1.1 | 0 | 0-26% | 3 |

- The three cheap models together: 4 of 12, with 15 wrong findings.
- All six without Opus together: 8 of 12. Sonnet and Sol alone reach the same 8, so the others
  add nothing serious.
- No new model found a serious problem that was not on the list.

Limits: 12 problems are few, so the order among the lower ones is not certain. One of the 12
(case 02) is doubtful as serious. The list began with reviews by Opus and Sonnet, and the judges
run on Opus, which may favor Opus.

Result: no panel without Opus comes near the final review that we have. We plan no further
test.
