---
status: NOT-STARTED
raised: 2026-12-09
milestone_dependencies: 1249
decision_dependencies: 336
machine_requirements: an aarch64 core that implements FEAT_LSE, for the run instruction counts cannot settle
specific_machine: none
needs_person: yes
---
# 1251. LSE atomics for the aarch64 kernel

*(The number, title and slug are provisional. The branch that writes this block is
`lane/adopt-the-open-proposed-milestones`.)*

Adopted 2026-12-11 (UTC), from the proposal in nifeos/nife#4638. nifeos/nife#4584 moved
`IPC_TABLES` to a ticket lock, and the maintainer accepted its cost on 2026-12-09 (UTC) rather
than give ARMv8.0 cores a second kernel. This block takes the cheaper atomics as separate work and
leaves the shape to measurement.

Reuse: `crates/ticket_lock`, which nifeos/nife#4584 brought and milestone 1249 (IPC_TABLES becomes
a queue lock whose waiters park) replaces, the `lock_wait` feature in `kernel/src/lock_wait.rs`,
and the `script/bench` and `script/icount` harnesses. No existing crate supplies a kernel atomics
layer; the choice is among the three shapes below.

## Why

On the aarch64 bench build, without FEAT_LSE, every atomic read-modify-write is an exclusive-pair
loop: `ldxr`, the operation, `stxr`, and a branch back. The ticket lock's uncontended take costs
about 9 instructions there, against 5 for the test-and-set lock it replaced, and most of the
difference is the loop on `next`. One `call_reply` iteration takes and releases `IPC_TABLES` about
11 times, so the loop accounts for about 54 instructions per iteration.

The measured cost, on the aarch64 leg with TCG and icount:

| row | test-and-set lock | ticket lock | ticket lock's share |
|---|---|---|---|
| `call_reply` | 83,875 | 87,250 | +4.0% |
| `yield_switch` | 73,500 | 76,500 | +4.1% |
| `ipc_rtt` | 76,563 | 80,188 | +4.7% |
| `ipc_rtt_el0` | 1,036,876 | 1,067,934 | +3.0% |

riscv64 pays 0.7%, because its draw is one `amoadd.w`, and x86_64 nothing measurable, because it
draws with `lock xadd`. These are instruction counts under emulation, not measured time. An LL/SC
loop and an LSE atomic differ in cost on real cores by more than the instruction counts suggest,
in either direction, which is why the choice needs a hardware run.

## The shapes

1. Build time, with `-C target-feature=+lse`. There is no branch at run time, and the kernel no
   longer runs on an ARMv8.0 core. Argon is no longer a planned target (nifeos/nife#4638's comment
   of 2026-12-09), so architectural parity no longer binds this to ARMv8.0; the price is a second
   kernel build or dropping ARMv8.0.
2. Chosen at boot, as FreeBSD's arm64 `atomic.h` does. Each atomic tests `lse_supported` and calls
   the LSE or the LL/SC version, unless the kernel is built with `LSE_ATOMICS`. That costs a load
   and a branch per atomic, and in Rust it means a kernel atomics layer in place of
   `core::sync::atomic` on the hot paths. Linux patches the instructions at boot through its
   alternatives mechanism, which is prior art and not this milestone's mechanism.
3. Two images, one built for ARMv8.0 and one for ARMv8.1, picked by the loader or the distribution.

## What the milestone decides and measures

- Which shape, with prior art from OpenBSD and NetBSD arm64, which the proposal has not read yet.
- `script/bench` and `script/icount` on each option, and a `--real` run on a core with FEAT_LSE,
  because icount alone cannot settle it.
- Whether the QEMU `-cpu` the bench uses changes to a model with FEAT_LSE.

## What this is not

Not a kernel atomics API for programs. The kernel keeps `core::sync::atomic` where the chosen
shape leaves it there, and no program's atomic operation changes.

## Done when

One shape is chosen and recorded with its measurements, the kernel builds and boots on every
architecture with it, and the aarch64 bench rows are no worse than the ticket lock's.

## Index row

The aarch64 kernel's atomics stop paying for an exclusive-pair loop when the core offers LSE, and
the choice between build time, boot time and two images is made by measurement.