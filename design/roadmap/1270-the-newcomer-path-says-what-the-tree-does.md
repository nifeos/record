---
status: PARTIAL
raised: 2026-11-17
promoted_from: the-newcomer-path-says-what-the-tree-does
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1270. The newcomer path says what the tree does

Raised by the documentation audit of 2026-11-17 (UTC),
[the newcomer path](../audit-reports/2026-11-17-the-newcomer-path.md), findings 2 to 9. Each item
below is a claim that a command on `main` at `9e8c189c0` showed false, and the report gives the
command. Severity is medium for items 1 to 3 and low for the rest.

Reuse: every item edits a file that exists, so there is nothing to search for. No new dependency.

One item touches `design/decisions/`, which a lane does not edit on its own. It removes a sentence
that stopped being true at merge; whether that counts as bookkeeping is the integrator's call.

## The work

1. `script/apropos` keeps the promise it opens with. Its header and `CONTRIBUTING.md` gave
   `script/apropos system call` as the way to find the system call numbers, and the header carried
   figures no test checked. `moho_abi` now has its own repository, so no search of nife's tree can
   find it. nifeos/nife#4071 gives both documents an example that works (`script/apropos socket`)
   and drops the figures; this item ends when that lands. A search that reaches the design
   record is its own proposal, [a search that reaches the design
   record](1276-a-search-that-reaches-the-design-record.md).
2. `notes/adding-a-program.md` points at the file a newcomer edits. Step 1 says the
   `programs!` row goes in `crates/program_table/src/program.rs`. The macro and its 28 rows are in
   `crates/program_table/src/program/catalog.rs`, and the `manifest()` arms are in
   `crates/program_table/src/program/manifests.rs`.
3. Done by nifeos/nife#5275: `AGENTS.md` has no Environment section and no longer calls the project
   an aarch64 microkernel.
4. `script/ci-build --list` prints only checks. Four comment lines inside the `checks()` table
   heredoc print as rows between `fmt` and `vt-replay`. Move the comment above the heredoc, or have
   the reader skip lines that open with `#`.
5. `cargo xtask`'s usage names every command it dispatches. `xtask/src/usage.rs` omits
   `disk-throughput`, `job-mix`, `network-bench`, `region-check` and `vt-replay`, which
   `xtask/src/command_line.rs` dispatches. A host test that compares the two lists keeps them
   together.
6. Done by nifeos/nife#5275: `CONTRIBUTING.md` no longer gives a size for `AGENTS.md`.
7. Two decided sections drop their merge caveat: §321 (reclaiming a whole region subtree) and
   §322, as the report's finding 8 gives it.
8. The newcomer path states the rule in force, with no narration (§298 (a document states what
   is in force now), §267 (a comment states the constraint as it is now)). The places found:
   - `script/setup`'s comments on the dated toolchain and on a date that "used to" repeat.
   - `script/apropos`'s header dates.
   - `CONTRIBUTING.md`'s `BUGS` opening, which dates the page by a run of milestone 117 (the
     stranger test).
   - `notes/adding-a-program.md`'s lines on when `user/` split, and on what the page told
     newcomers before §89 (`provisional` becomes the fourth provenance state).

## Follow-on

- **Done.** Items 3 and 6, in [nifeos/nife#5275](https://github.com/nifeos/nife/pull/5275).
- **Done.** Item 1, in [nifeos/nife#4071](https://github.com/nifeos/nife/pull/4071), merged
  2026-11-24 (UTC).
- **Outstanding.** Items 2, 4, 5, 7 and 8, checked 2026-12-25 (UTC) against nife's main at
  `82fc19d61f` and this repository. `notes/adding-a-program.md` still names `program.rs` and still
  narrates. `script/ci-build --list` still prints the four comment lines. `xtask/src/usage.rs` still
  omits the five commands. §321 (reclaiming a whole region subtree) and §322 (the QEMU bootstrap is
  the one QEMU check) still carry the caveat. `script/setup` still says what its comments used to
  repeat.

## Index row

The commands nife's newcomer path offers do what the page says, after the record fixes the false claims the audit found.
