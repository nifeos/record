---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: 127, 225, 803
decision_dependencies: 203
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1237. The record stops planning for argon

*(The number, title and slug are provisional.)*

argon, the Jetson TX1, is not bought (ruled 2026-12-09 UTC), and krypton takes its roles. The ruling's
own pull request rewrote milestone 127, retitled milestones 225 and 803, and fixed the fatal risks,
journey 8's benchmark table, decision 203 and the aarch64 board survey. About 500 other mentions of
argon remain in `design/` and `notes/`. Most are history (a dated bench log, a quoted past ruling,
an entry that records what was believed on a date), and those stay.

This milestone is the sweep of the rest: every sentence that plans for argon as a machine that will
arrive. Find them with `grep -rIil argon design notes`, and sort each into one of three:

- **A plan or a status that assumes argon is coming.** Rewrite it for krypton, or delete it.
  Known sites: milestone 1127 and milestone 25's `specific_machine`, milestone 192's pricing and
  its keyboard plan, milestone 241 (what a fourth board would have to be for), milestone 605's
  storage table, milestone 1065's driver table, journey 3's row 10, `notes/bench-runbook.md`,
  `notes/target-hardware.md`, `notes/boot-stick.md` and `notes/boot-stick/argon.md`,
  `notes/kernel-console-arbitration-pricing.md`, `notes/timer-capability/mmio-timers.md`,
  `notes/aarch64-port.md`, `notes/aarch64.md`, `notes/interrupts.md`, and
  `notes/benchmarks/calibration-against-sel4.md`, whose "the seL4 comparison waits for real
  hardware" now means xenon.
- **A fact about the TX1 as a reference** (the published seL4 numbers, its Cortex-A57 cache sizes).
  Keep it, and say it is another machine's.
- **History.** Leave it.

Milestone 803's body also still describes the TX1: its BUGS entry says what to rewrite once krypton's
first capture exists.

What drives it: the plans above read as if a TX1 were on its way, and a lane that follows one would
prepare for a board that does not exist.
