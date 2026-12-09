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

argon, the Jetson TX1, is not bought (ruled 2026-12-09 UTC), and krypton takes its roles. The pull
request that recorded the ruling rewrote milestone 127 (the seL4 machine), retitled milestones 225
(run the soak on radon, krypton and xenon) and 803 (krypton boots the aarch64 kernel). It also
fixed the fatal risks, journey 8's benchmark table, decision 203 and the aarch64 board survey. About 500 other
mentions of argon remain in `design/` and `notes/`. Most are history: a dated bench log, a quoted
past ruling, an entry that records what the record believed on a date. Those stay.

This milestone sweeps the rest: every sentence that plans for argon as a machine that will arrive.
Find them with `grep -rIil argon design notes`, and sort each into one of three groups.

- A plan or status that assumes argon is coming. Rewrite it for krypton, or delete it. The known
  sites in the roadmap:
  - 25 (cross-OS performance comparison)
  - 192 (a keyboard on real silicon)
  - 241 (what a fourth board would have to be for)
  - 605 (paging anonymous memory out to storage)
  - 1065 (MSI replaces the interrupt lines on aarch64 and riscv64)
  - 1127 (Moho from sound to best in class)

  The notes are `bench-runbook.md`, `target-hardware.md`, `boot-stick.md` with
  `boot-stick/argon.md`, `kernel-console-arbitration-pricing.md`, `timer-capability/mmio-timers.md`,
  `aarch64-port.md`, `aarch64.md`, `interrupts.md` and `benchmarks/calibration-against-sel4.md`.
  Journey 3's row 10 is the last.
- A fact about the TX1 as a reference, such as the published seL4 figures or its Cortex-A57 cache
  sizes. Keep it, and say it belongs to another machine.
- History. Leave it.

Milestone 803 (krypton boots the aarch64 kernel) still describes the TX1, and its BUGS entry says what to rewrite once krypton's
first capture exists.

What drives it: those plans read as if a TX1 were on its way, so a lane that follows one prepares
for a board that does not exist.

Reuse: none exists; searched the roadmap for an earlier sweep of a retired machine and found none.

## Index row

The record still plans for argon in about two dozen places after the ruling that it is not bought.
This milestone rewrites each plan for krypton and leaves the history alone.
