---
status: PARTIAL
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
the core that owed the reschedule. That dump found two lost reschedules. One was the `place_on` stale-locality
bug behind §133 (whether an idle core should drain its own inbox before parking). The other was
nifeos/nife#4241: x86_64 `send_ipi` wrote the ICR's two words with interrupts unmasked. An interrupt
between them left another send's destination in the high word, and the reschedule IPI went to the
wrong core.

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

## What is built

The report half, in nifeos/nife#4257. Each core checks itself from its own tick
(`sched::stall_report`). It counts two conditions: its inbox holds a thread while the core has
adopted nothing since its last tick (a lost reschedule), and its run queue holds a thread while the
core has switched nothing (preemption not landing). Past the limit it prints a `STALL:` line, one
`stranded:` line per thread in the inbox naming the core that placed it (`Thread::placed_by`, set
in `place_on`'s remote branch), then `sched::dump_threads`, once per boot. The thread keeps its
placer because the trace ring is 16 entries deep and has wrapped long before the limit. It never
drains or switches on the thread's behalf.

A healthy tick costs four relaxed loads and four stores to the core's own cache line: 29
instructions on aarch64, 27 on x86_64 and about 30 on riscv64 in a release build, read from the
disassembly. The tick reads the counter only while a condition holds.

## The threshold, measured

The limit is 10 s. An instrument printed each core's longest wait whenever it grew past 1 ms. It
timed a wait from the first tick that saw the condition, and ticks come 10 ms apart, so a reported
wait undercounts the real one by up to 10 ms. All runs used QEMU's emulator (TCG):

| run | build | aarch64 | riscv64 | x86_64 |
|---|---|---|---|---|
| `script/swish-check`, twice each | release | 4 cores, none | 4 cores, none | 1 core and 2 cores, none |
| `script/test` (the system tests) | debug | 4 cores, none | 4 cores, 18 ms | 2 cores, 19 ms; 1 core, none |
| `script/soak-test --for 5m` | soak | 4 cores, none | 4 cores, none | 2 cores, none |

"None" means no condition held across two consecutive ticks. The longest healthy wait seen is
therefore under 30 ms, in the system tests' cross-core migration tests, and every wait seen was an
inbox wait. 10 s is over 300 times that, and fires before the 60 s test watchdog. No healthy run
printed a `STALL:` line. A host that stops a vCPU for more than 10 s could trip it falsely; no run
here did.

The proof is `script/swish-check --release --lost-reschedule`. Its kernel feature,
`lost_reschedule_test`, drops every reschedule owed to the first core a remote placement targets.
The report printed 10.1 s after the first drop on aarch64 and x86_64 (two cores) and 10.4 s on
riscv64, naming the stranded thread, its placer and the stalled core's undrained inbox.

## Dependencies

- Milestone 593 (a wedged kernel resets itself): it built the drivers and arm sequence for xenon and
  radon. This milestone takes them as they are, and does not wait on argon's outstanding step.
- §133: the detector must leave the failure loud, which is that section's reason for declining the
  idle drain.

## Done when

A release image on each architecture, given a deliberately dropped reschedule (a test feature, as
593's `wedge_soak_test` is), prints the dump naming the stranded thread and the core that owed the
reschedule within the threshold. On a board with a hardware watchdog it then resets or does not, as
the measurement decided. No gate or soak trips it on a healthy run.

## Follow-on

- **Outstanding.** Whether a release image resets after the report or only reports. The lane built
  the report half alone and put the question to an architect on nifeos/record#184. A reset on
  xenon and radon would also need a bench run, which no lane has made.
- **Outstanding.** The lane measured the threshold under emulation only. A soak on silicon with the
  report in place is the check that 10 s holds there.
- **Proposed.** A release swish-check that kills a user program at its abort trap, seen while
  measuring and reproduced on unmodified main:
  `design/roadmap/proposals/a-release-swish-check-kills-a-user-program-at-a-trap.md`.

## Index row

Release images hang silently when a reschedule is lost, because only test and soak images
carry the scheduler dump and the watchdog reset. A stall detector in release prints the same
dump and, where hardware allows, resets after it, without the idle drain §133 declined.
