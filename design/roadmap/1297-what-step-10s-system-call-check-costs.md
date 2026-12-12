---
status: NOT-STARTED
raised: 2026-11-30
promoted_from: what-step-10s-system-call-check-costs
milestone_dependencies: none
decision_dependencies: none
machine_requirements: riscv64 and x86_64 silicon with a cycle counter; an Apple Silicon host for aarch64 under HVF
specific_machine: radon (fatal risk 4's null system call numbers were taken there), xenon (the x86_64 board the bench sessions use)
needs_person: no
---
# 1297. What step 10's system call check costs

Raised 2026-11-30 (UTC) by lane `proposal/what-step-10s-system-call-check-costs`, from the attribution in nifeos/nife#4271 of the 2026W49 drift line.

Reuse: `script/bench` and its icount floors, `script/bench --real` for aarch64 cycles under HVF, the board bench sessions on radon and xenon, and the job mix of milestone 168 (a multi-tasking workload benchmark). Milestone 121 (`ripgrep` on nife) gives a macro workload that already runs. No outside crate applies, since the question is about nife's own trap path.

Name: provisional. The lane mints no name.

## The cost

Step 10 of milestone 1128 (the Moho review's rulings: the order in which they land) merged as nifeos/nife#4218, merge `0b19d54a3`, on 2026-11-29. It gave every user-mode system call two properties:

- The argument check. The kernel checks each call against the bits and values `moho_abi` defines before it runs it. An undefined number, a stray bit or an unlisted value kills the caller with an argument fault.
- The zeroed refusal. A refused call answers its code in x0 and zero in x1 to x5, so no kernel value leaks through a refusal.

The same save moved the icount floors of every row that traps from user mode:

| row | aarch64 | riscv64 |
|---|---:|---:|
| `ctx_switch` | +8.06% | +6.39% |
| `map_el0` | +6.24% | +6.50% |
| `ipc_rtt_el0` | +5.69% | +5.50% |
| `sink_throughput` | +4.64% | +4.78% |
| `spawn_el0` | +1.39% | +1.80% |

The figures are nifeos/nife#4271's, and each baseline's `# why:` line carries the same ones. The kernel-thread rows moved under 0.1%. `null_system_call` moved more, but it now times a different call, so its step is not a cost. That merge saved no x86_64 icount floor, so nobody has read the cost there.

`script/bench --check` fails only on a drift over 10%, so the save passed. Nobody has weighed the cost against what the two properties buy.

## What reading the code says, before any measurement

The shipped check is already a table with a fast path. `plainly_admitted` in `kernel/src/system_call/arguments.rs` is one mask on the method number and one masked load per argument word. An enumerated word, and the work of saying which word was wrong, are out of line in `check_further`. The zeroing is out of line too: `clear_refusal_words` is `#[cold]` and runs only on a refusal.

So the shipped code already is the obvious cheaper design, and a 5% to 8% step is more than a dozen inline instructions explains on its own. Other candidates sit in the same merge:

- `dispatch` passes its result through `core::hint::black_box`, which runs on every call, refused or not.
- Hand-assembled programs and the runtime now zero the argument words a call does not define, before `EXIT`, `EXIT_THREAD` and `SEND`. That cost is in user mode, not in the kernel.
- The method numbers moved to kind and index, and the refusals moved to new codes.

Nobody has measured any of this, which is why the attribution comes first.

## The work

1. Attribute the added instructions. The question: of the step on each row, how much is the inline argument check, how much is the refusal path (the `black_box` and the zeroing), and how much is outside the kernel, in the words callers now zero? Count instructions per symbol under icount at `0b19d54a3` and its parent, on aarch64, riscv64 and x86_64, and split each row's step by kernel symbol and by user-mode code. Write the split into `bench/attributions.tsv` as numbered lines, so the weekly drift chart reads it.
2. Try a cheaper implementation that keeps both properties, aimed where step 1's split points, and remeasure. The question: can the same two properties cost less? Candidates include folding the check into the trap entry's own decode, writing the result without `black_box`, and changing how callers clear the words they do not use. A candidate that passes the same tests and is cheaper on icount saves its floor with a `# why:` line naming this milestone. Steps 11 and 12 of milestone 1128 put more on the same path, so each remeasure names the commit it read.
3. Measure on real hardware and on one macro workload. The question: does the icount step show up as time? Read cycles per row on radon (riscv64) and xenon (x86_64) with step 10 and without it, and aarch64 cycles with `script/bench --real`. Then time one macro workload against both builds: a `ripgrep` search over a fixed tree, the job mix, or a package install. Report the difference with its spread over repeated runs. A difference inside the spread is a tie, and the report calls it one.

## Exit

The milestone closes one of two ways:

- A change cuts the cost, and both properties hold. The tests step 10 added still pass, and the floors and the cycle readings show the cut.
- No change cuts the cost far enough, and a measured case goes to an architect. The case names which property would have to weaken, how far, and what that saves, in icount, cycles and the macro workload's time.

Weakening either property changes the system call surface, so a lane never does it on its own. Such a change is an architect's call under §10 (the capability-based microkernel process model), and fatal risk 4 (the architecture imposes a per-crossing cost that cannot be engineered away) is the risk the numbers feed.

## Index row

Step 10 of milestone 1128 made every user-mode system call check its arguments against `moho_abi` and zero its words on a refusal. That costs 5% to 8% in icount on the rows that trap from user mode, and nobody has weighed it against the benefit. This finds where the instructions go, tries to win them back with both properties kept, and measures the cost on boards and a real workload.
