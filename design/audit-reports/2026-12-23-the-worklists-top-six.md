# Documentation audit, 2026-12-23: the worklist's top six

**Kind:** documentation. **Lens:** the staleness worklist's top six, read for what a reader
would act on. They are the dated inventories of nife's tooling, the plan that moved the design
record, the consumer map of the central program table, and the architecture-gap table. Each was
checked against nife at basalt's pin `b16b0573126c`, the record, and the blocks they hang from.
**Findings:** fixed 6, minted 1, accepted 0.

The finding to carry off is a plan that outlived the ruling under it. Milestone 1027 (leaving the
central program table) still gives the owner's `grant` lines the authority installed bytes earn,
and it ends by deleting `Program`. §339 (a vouched manifest is granted within the spawner's holdings) gives a vouched
manifest the whole grant within the spawner's holdings, writes no grant lines, and keeps
`program_table`'s declaration as the built-ins' source. This report mints [the program-table plan
follows decision 339](../roadmap/proposals/the-program-table-plan-follows-decision-339.md) for the
rework. Around it, three dated inventories, a landed plan and an architecture-sweep appendix still
read as the present tense because nife moved under them. Each is corrected where a path or a status
is one a reader would act on.

## Why this lens

`script/audits` on `main` at `9fc53f24c` reports documentation due and only documentation. Since
the 2026-11-24 documentation audit the counts read milestones built 542 to 589 (+47, fires at 10)
and ABI constants 99 to 208 (+109, any change fires). Components fell 240 to 228 and external
packages rose 208 to 218 (+10, fires at 30). The security audit run on 2026-12-23 read radon's PCI
Express root port and closed the security kind. This sweep reads the documents, as the two audits
of 2026-11-24 were two lanes.

`script/audits --worklist` ranks the documents whose cited code moved under them. Its top six at
`9fc53f24c`, with nife at basalt's pin `b16b0573126c`, are:

- `design/roadmap/0902-tooling-sorted-by-who-needs-it/scripts.md`, 46 of 71 cited files moved.
- `design/roadmap/0902-tooling-sorted-by-who-needs-it/helpers-classes-1-and-2.md`, 37 of 52.
- `design/roadmap/1018-the-design-record-moves-and-is-published/step-6-plan.md`, 23 of 35.
- `design/roadmap/1027-leaving-the-central-program-table/consumers.md`, 22 of 22.
- `design/roadmap/0902-tooling-sorted-by-who-needs-it/helpers-class-3.md`, 21 of 52.
- `notes/architecture-list-sweep/silent-gaps.md`, 18 of 19.

1,838 documents cite code that has moved under them. This sweep reads those six, as the procedure
asks for a scope smaller than the list, and reads each parent block or note for the status the
table or plan rests on.

### The two uncountable triggers, answered

Has a subsystem been rewritten inside its existing crate? **Yes, and it is the rewrite the worklist
caught.** §339 (a vouched manifest is granted within the spawner's holdings) rewrote the spawn
service's grant path in place across `crates/system_initializer`, `crates/program_table`,
`crates/installed_programs`, `crates/program_asks` and `jig` (nifeos/nife#5043). Milestone 1094
(`grant_plan`: what an outside maintainer would fix before it leaves) split `grant_plan` into the
planner, `grant_contract` (since folded into `moho_abi::grant`) and `program_table`. The split moved
`Program`, `PROGRAM_COUNT`, `IMAGE_ROW` and `plan_stage` there and made `Endowment` hold its
manifest. The rest of the window's churn is crates leaving nife for their own repositories.
`capability_manifest_note` and `domain_name_resolution_contract` folded into `moho_abi`, and
`user_mode_runtime`, `page_tables`, `inter_process_communication`, `nifefs`, `ext4`,
`jh7110_watchdog` and others left.

Has a decision superseded a plan that a note still prescribes? **Yes.** §339 (a vouched manifest is granted within the spawner's holdings)
replaced the grant-line model that milestone 1027 (leaving the central program table)'s plan and
`consumers.md` still prescribe. Finding 5 fixes what the consumer appendix says, and finding 6
mints the rework of the plan.

## What was read

- The six documents above, each claim checked against nife at `b16b0573126c` and the record at
  `9fc53f24c`: paths run through `ls` and `git grep`, numbers re-derived, and tense and plan
  statements read against the blocks.
- The parent blocks for status and disposition. These are milestone 902 (nife's tooling, sorted
  by who needs it, before any of it moves), milestone 1018 (the design record moves to
  `nifeos/record` and is published as a website), and milestone 1027 (leaving the central
  program table).
- The architecture blocks and notes. These are milestone 186 (derive the architecture list, and
  close what it does not reach), milestone 187 (read the x86_64 arch tree through the lens the
  first arch audit used), and `notes/architecture-list-sweep.md`. The rule in force is §339 (a
  vouched manifest is granted within the spawner's holdings).
- In nife: its `script/` and `helpers/` listings, `script/bench`, `script/fastpath-footprint`,
  `script/stack-frame-check`, `script/stack-depth-check`, `script/bootstrap`, `script/drift`,
  `script/toolchain-bump`, `deny.toml`, `.github/workflows/ci.yml`,
  `helpers/qemu-runner-x86_64.sh`, `components/src/pgrep.rs`, `crates/program_table`,
  `crates/grant_plan`, `crates/system_initializer`, `crates/swish`, `components/src/swish`,
  `crates/installed_programs`, `crates/timetable`, `xtask/src/archive.rs`, and the crates' window in
  the git history from 2026-11-24 to `b16b0573126c`.
- `moho_abi` at the revision nife's `Cargo.lock` pins, `9151e33b5d5a`, for
  `capability_manifest_note` and `grant`.
- The record's `design/decisions/0339-a-vouched-manifest-is-granted-within-the-spawners-holdings.md`.
- In nife: `helpers/record_root.py`, `packages/moved.toml` and `packages/homes.toml`, and
  basalt's `pins.toml` and `record-pin-bump.yml`.

## What came back clean

`step-6-plan.md`'s first checks held. `notes/skills/` and `briefs/` stayed in nife,
`helpers/record_root.py`, `packages/moved.toml`, basalt's `[record]` table and
`record-pin-bump.yml` exist, and basalt's `AGENTS.md` and `README.md` no longer point into nife's
`design/`. The consumer map's five-needs grouping still describes what each consumer reads after
milestone 1094. `xtask/src/archive.rs` carries the three checks row E names, and
`crates/program_table/src/program/tests.rs` holds `every_compiled_in_manifest_round_trips`.
`silent-gaps.md`'s quotation of `script/lint`'s x86_64 pass is still in that script, and the
sweep's findings 3, 6 and 11 were closed before milestone 186. `notes/arch-audit.md` carries the
`BUGS` entry the sweep added.

## Findings

### 1. FIXED: the three tooling inventories state the present for a ten-week-old measurement

`scripts.md` says "Every file in `script/`", yet five of its 69 rows name scripts that moved to
this record with the design record: `audits`, `decisions`, `fatal-risks`, `journeys` and `roadmap`.
Seventeen scripts nife added since 2026-10-12 are absent, and 56 of the 69 line counts have changed.
`helpers-classes-1-and-2.md` says "Every file in `helpers/` that is not class 3", yet 20 of its 68
rows name helpers nife no longer holds. Four were deleted on 2026-10-13 and 2026-10-14, five moved
to this record, and eleven nife now takes from crate-workflows' vendored copies or has dropped.
Its 2026-10-15 note still says four are gone, and 36 of its 48 remaining rows have a new line count.
`helpers-class-3.md` keeps all 54 rows, but 32 line counts changed and the two helper appendices
together leave 150 of the 252 entries in nife's `helpers/` unlisted. Each appendix now carries a
dated note, on the pattern the 2026-10-15 sweep set. Severity medium.

### 2. FIXED: the tooling inventory still sends the record's tooling to nife and its cut edges to a future lane

The parent block's Recommended destinations says `2, nife records | Stays in nife.`, and its
paragraph says the record tools read records "that exist only here". The record left nife on
2026-11-24 under milestone 1018 (the design record moves to `nifeos/record` and is published as a website), and five of
those scripts left with it. The edges section still says `script/lint` runs the 22 class-3 checks,
which milestone 889 (the tree's gates stop depending on the fleet tooling) cut on 2026-10-21. Both
now state what happened. Severity low.

### 3. FIXED: the step-6 plan reads as unrun and names tools nife no longer holds

Its sections 1 to 5 read as a plan to carry out, but the pull requests it orders landed. The
one-time scripts it tells a reader to run, `helpers/record_paths.py` and `helpers/record_links.py`,
were retired in nife's commit `835b54c413` on 2026-11-24. Section 4 also places 14 links in
`system-tests/`; nife's directory is `system_tests/`. `packages/moved.toml` records the landed
extraction's `record_commit` `109298893d` at anchor `00f4046eb`, not the dry run's `56cd76e76`. A
dated note at the top says so, and says that step 8's deploy landed on 2026-11-28. Milestone 1018's
Follow-on, which still called that deploy outstanding, now lists only what is open. Of the parent
block's two citations of `helpers/record_links.py`, one now says it was retired and the other is
gone. Severity low.

### 4. FIXED: the program-table consumer map names code the window moved or deleted

`consumers.md` was a grep on 2026-11-03. Milestone 1094 (`grant_plan`: what an outside
maintainer would fix before it leaves) split the crate, so
`grant_plan::plan_stage`, `grant_plan::IMAGE_ROW` and `grant_plan::PROGRAM_COUNT` are now
`program_table::*`, and the current `Program` table lives in `crates/program_table`. `Endowment`
now carries `manifest: Manifest`, not `program: Program`, and `plan_against` takes a manifest, so
the section predicting that fix is rewritten to the current shape of `IMAGE_ROW`'s foot gun.
`Program::verbs` returns `Some(JIG_VERBS)` or `None`, not `&[]`, and `Program::narrowed_by_verb`
wraps `narrow_by_verb`. `crates/capability_manifest_note` is gone and its note contract and
`encode_verbs` live in `moho_abi::capability_manifest_note`. The test
`every_compiled_in_manifest_round_trips` is in `crates/program_table/src/program/tests.rs`.
`spawnproto::held_shares` went when `SHARE_SLOT` retired (nife commit `c7d1fd29fe`), and the test
in `xtask/src/base_image.rs` that copies a program row is now in `xtask/src/base_image/tests.rs`.
The dated note on the page says the search itself was not re-run; finding 6 mints that
re-derivation. Severity medium.

### 5. FIXED: the consumer map's grant model is the one §339 replaced

Need D's replacement cell says a program's own note is "earned by a `grant` line the owner or the
base approval file wrote". §339 (a vouched manifest is granted within the spawner's holdings) ended
the table's grant lines: installing or vouching grants the manifest within the spawner's holdings.
The row now says so. The zone sentence under `The verb table and the resolver zone` sent an
installed program's zone to the owner's `grant` lines through `granted_zones`, which no longer
exists; it now names `moho_abi::capability_manifest_note::zones`. The row had also lost its column
separator before this sweep, which the correction restores. Severity medium.

### 6. MINTED: milestone 1027's plan is overtaken by §339 and milestone 1094

The parent's end state still says the owner's `grant` lines decide what installed bytes earn
beyond the vouch, and its migration step 5 adds a grant line for every owner-granted field.
§339 (a vouched manifest is granted within the spawner's holdings) gives a vouched manifest the
whole grant within the spawner's holdings, writes no grant lines, and keeps `program_table`'s
declaration as the built-ins' source. Milestone 1094 also moved `grant_plan`'s table and planner
apart, and `capability_manifest_note` left for `moho_abi` on 2026-12-19 (nifeos/nife#5076). The
appendices still name the old crate and symbols, and some of its twelve migration steps have
landed while others have not. Severity medium: a lane that takes the milestone today would build
the wrong grant model. Proposed as [the program-table plan
follows decision 339](../roadmap/proposals/the-program-table-plan-follows-decision-339.md). A
dated pointer on the block now sends a lane to this proposal.

### 7. FIXED: the architecture-list sweep's closing pages still call closed findings open

`silent-gaps.md` says the x86_64 QEMU runner attaches no virtio disk, NIC, GPU or RNG. It says
`script/fastpath-footprint` has no x86 mention and `bench/fastpath-x86_64.txt` does not exist.
It says `script/stack-frame-check` holds x86_64 out of its default set, and that finding 10 hangs
`pgrep` now. It calls the sweep eleven silent gaps. Milestone 186 (derive the architecture list,
and close what it does not reach) closed findings 1, 2, 4, 5, 7 and 9. The sweep itself had fixed
10. Milestone 420 (x86_64 has one fixture of five and no NIC, GPU, keyboard or RNG, so its skip count
is a device list) built the x86_64 fixture set. That build landed on 2026-10-19, and the frame
gate took x86_64 into its default set on 2026-11-05. The appendix now records those as the
sweep's day and carries the dispositions. `notes/architecture-list-sweep.md` records that finding 1 closed on 2026-10-03 and
that the frame gate's recorded gap closed on 2026-11-05. Milestone 186's block drops both from
what remains recorded. Severity low.

## What was deliberately not examined

- The worklist below its top six. The other 1,832 documents cite moved code and are the next
  sweep's scope.
- The fourth tooling appendix, `ci-hooks-and-instructions.md`, and the other appendices of
  milestone 1027 beyond what finding 6 names. `consumers.md`'s search was not re-run.
- Re-measuring the tooling inventories or the step-6 plan's numbers. Their dated notes say which
  base they describe.
- `design/decisions/`, out of a lane's edits and out of the worklist. §339 (a vouched manifest is granted within the spawner's holdings) was read as the rule in force.
- The 2026-08-17 ABI lens and the doc comments of `moho_abi`, which the worklist cannot see. The
  109 constants added since 2026-11-24 fired the trigger, and this baseline row resets it.
- The moved-document pointers the worklist cannot see, and the notes about crates that left in
  the window.
- Fuzz findings and advisories, and the website.

## What became a gate

Nothing in this scope was converted. The findings are prose corrections and one plan rework, none
of which a script can check without reading the sentence. The staleness worklist itself is the
gate this mechanism already has.

## What wants a lane of its own

- [The program-table plan follows decision 339](../roadmap/proposals/the-program-table-plan-follows-decision-339.md),
  finding 6.
