---
status: NOT-STARTED
raised: 2026-12-10
promoted_from: the-kernel-thread-stack-has-a-few-hundred-bytes-spare
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1320. The kernel thread stack has a few hundred bytes spare on aarch64

Raised by lane/spawn-image-ceiling while it built nife#4663 (§336 (nife grows with the hardware) fork 8.1, the
spawn image ceiling). `script/stack-depth-check` failed that pull request's CI on aarch64, and
the frames that tipped it came from a dependency pin bump rather than from new kernel code.

Reuse: none exists; the gate and the measurement are nife's own `script/stack-depth-check` and
watermark, which this milestone extends rather than replaces.

## What was measured

`script/stack-depth-check` walks the call graph from the entry points a kernel thread stack starts
at and fails when the deepest chain does not fit `thread::STACK_PAGES`, 24576 bytes. It warns past
18432 bytes, the thread row of [the watermark](../../notes/stack-high-water.md).

Spare bytes of 24576 on the system_tests image with [nifeos/nife#5198](https://github.com/nifeos/nife/pull/5198), which pins
`static_elf` at `v0.1.0-pre.3` and keeps the program parse off the mapping frame in
`kernel::user::loader`:

| architecture | before nife#5198 | with nife#5198 |
|---|---|---|
| aarch64 | 768 to 1168 | 1136 to 1536 |
| riscv64 | 1232 to 1680 | 1776 to 2272 |
| x86_64 | 7504 | 8000 |

`script/stack-depth-check` gives different figures from run to run on one image, because it follows
Python's hash seed ([nifeos/nife#5207](https://github.com/nifeos/nife/issues/5207)). The ranges are readings from the
[review of the record change](https://github.com/nifeos/record/pull/779#pullrequestreview-6475641835)
on one host: "before" at nife `44026736b3` over 5 hash seeds, "with" at `b0b5d2a6`. The merge queue
[run 51273240980](https://github.com/nifeos/nife/actions/runs/51273240980) on the same tree read 1568 on aarch64, 1776 on
riscv64 and 8000 on x86_64. On the kernel test image it read 3776 on aarch64 and riscv64 and 10256
on x86_64.

The aarch64 and riscv64 images are past the warn line, so the warning prints on every run and no
longer tells anyone that the headroom is going.

The deepest aarch64 chain is a kernel thread that runs a user program and loads its image:
`e1000e_service::spawn_server`'s closure (3328 bytes), `entry::run_with` (1376), `loader::load`
(592), `loader::build_space` (2400), `loader::map_segments_in_band` (896), then static_elf's
segment iterator and `Headers::load_at` (1184). It ends in the panic path that a slice copy's debug
precondition check can reach: `panic_fmt`, `testing::dump_threads_after_panic`,
`sched::inspection::dump_core` and the console and kernel log writers. The next change that adds a
frame anywhere on that chain spends the headroom, whichever lane it belongs to.

## What the milestone does

1. Measure. Run `script/stack-depth-check --report` on every architecture, for the kernel image
   and the system_tests image, and record the deepest chain of each with its largest frames. Run
   it in CI as well as locally and record the difference, so that a lane can compare its own figure with
   the gate's. Until [nifeos/nife#5207](https://github.com/nifeos/nife/issues/5207) has a fix, fix `PYTHONHASHSEED` or give a
   range, since one reading does not compare with another.
2. Then choose one of the following, and state the reason in the milestone's built text:
   - Shrink the frames. The candidates on the chain today are the large frames
     (`spawn_server`'s closure, `build_space`, `run_with`) and the panic report's path. A panic report
     that ran on a stack of its own would take the whole tail off every thread chain.
   - Raise `STACK_PAGES`. Milestone 124 (a thread is born where it lives: the spawn path's
     copies) refused this as a fix for a stack overflow, and milestone 454 (the two stack sizes
     this tree has parked rather than measured) records that refusal. The guard page stays one page however large the stack is,
     so a frame over 4096 bytes can step over it. A raise is in scope only with a stated reason
     that answers that refusal, for example that `script/stack-depth-check` already fails on any
     reachable frame over the guard page, which closes the hole the refusal names.
3. Make the gate say when the headroom is going. Either move `WARN_AT` to a number the chains are
   below again, or replace the warning with a floor of spare bytes that fails, so that the next
   lane is not the one that finds the cliff.

## Done when

- The deepest kernel thread chain on every architecture leaves at least 2048 bytes spare in CI.
  That figure is provisional, and the measurement in step 1 may justify another.
- `script/stack-depth-check` fails, or warns, before a chain crosses that floor, and prints no warning
  on a run within the floor.
- `notes/stack-high-water.md` and `notes/scripts/analysis-and-supply-chain.md` state the new
  figures.

## Index row

The kernel thread stack keeps headroom on aarch64, and the stack gate measures it before a pin bump spends it.
