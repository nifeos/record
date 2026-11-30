---
status: NOT-STARTED
raised: 2026-11-30
milestone_dependencies: none
decision_dependencies: 133
machine_requirements: QEMU on three architectures; a board with a hardware watchdog milestone 593 drives, for the reset
specific_machine: none
needs_person: no
---
# 1192. A lost reschedule in a release image reports itself

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1192-1193-stall-report-and-reproducible-build`.)*

Raised 2026-11-30 (UTC), decided the same day: raise it, in the shape below.

Test and soak builds run a 60-second watchdog (`kernel/src/testing.rs`, `kernel/src/soak.rs`) that
prints a scheduler dump, `sched::dump_threads`, naming the stranded thread, the undrained inbox and
the core that owed the reschedule. That dump is how two lost reschedules were found: the `place_on`
stale-locality bug behind §133 (whether an idle core should drain its own inbox before parking),
and nifeos/nife#4241, where x86_64 `send_ipi` wrote the ICR's two words with interrupts unmasked, so
an interrupt between them left another send's destination in the high word and the reschedule IPI
went to the wrong core.

A release image has neither the dump nor milestone 593's TCO reset (cfg `soak_watchdog`, soak
builds only). A lost reschedule there hangs silently. §133 records that "it has not hung" is not
evidence a placement path pokes correctly, and says what answers that: "What answers it is a gate
or a type, not a recovery". This milestone is the gate in a release image.

Why a stranger would want it: a machine that stops making progress says why on its console, instead
of going quiet with nothing to file.

Reuse: `sched::dump_threads` (`kernel/src/sched/inspection.rs`), the test watchdog's tick check in
`kernel/src/testing.rs`, and milestone 593's watchdog drivers (`kernel/src/arch/x86_64/tco.rs` and
`kernel/src/drivers/jh7110_watchdog.rs`) with their arm and pet sequences. A search of the roadmap
for `stall`, `watchdog`, `lost wakeup` and `reschedule` found 593, which arms the watchdog in soak
builds only, and nothing that watches a release image.

## The shape

- A stall detector built into release images. It reports and never recovers. When a thread has been
  runnable without running for longer than a threshold, it prints the same scheduler dump the test
  watchdog prints.
- Where a hardware watchdog exists (xenon's TCO, radon's JH7110), the image resets after the dump,
  carrying milestone 593's mechanism into release. The dump is on the console before the reset, as
  593's soak already orders it.
- It does not drain the inbox at idle, or rescue the thread any other way. §133 declined that, and
  the detector exists so a missed reschedule stays loud.

## Left to this milestone, by measurement

- The threshold: long enough that no legitimate run of a release image trips it, measured from the
  longest runnable-but-not-running interval seen across the gates and a soak.
- Whether a release image resets after the dump or only reports.

## Dependencies

- Milestone 593 (a wedged kernel resets itself): its drivers and arm sequence are built for xenon and
  radon. This milestone takes them as they are; argon's outstanding step is not needed here.
- §133: the detector must leave the failure loud, which is that section's reason for declining the
  idle drain.

## Done when

A release image on each architecture, given a deliberately dropped reschedule (a test feature, as
593's `wedge_soak_test` is), prints the dump naming the stranded thread and the core that owed the
reschedule within the threshold. On a board with a hardware watchdog it then resets or does not, as
the measurement decided. No gate or soak trips it on a healthy run.

## Index row

Release images hang silently when a reschedule is lost, because the scheduler dump and the
watchdog reset are built into test and soak images only. A stall detector in release prints the same
dump and, where hardware allows, resets after it, without the idle drain §133 declined.
