# Measurements behind §336, taken 2026-12-09

The numbers behind [§336 (nife grows with the hardware)](../0336-nife-grows-with-the-hardware.md).
Kernel builds are x86_64 release builds of `nifeos/nife@1d9de7a573` with only `CPU_ID_BOUND` and
`PROCESSOR_LINES` edited. The main page is complete without it.

## What one processor seat costs

nife sizes its per-processor arrays by `CPU_ID_BOUND` at build time, so every seat costs its memory
whether a processor sits in it or not. The image's text, data, bss and stacks totaled 2,789,376
bytes at a bound of 8, 4,075,520 at 16 and 6,639,616 at 32. That is 160,427 bytes a seat, linear
across the three builds. The file on disk grows about 8.5 KiB a seat, because only `TSS` is in
`.data`.

| item | bytes a seat |
|---|---|
| `SECONDARY_STACKS` (64 KiB stack and a 4 KiB guard) | 69,632 |
| `ist::STACKS` (three exception stacks of 20 KiB) | 61,440 |
| `interrupt_stack::STACKS` (16 KiB and a guard) | 20,480 |
| `TSS` (with its I/O permission bitmap) | 8,297 |
| `PERCPU` | 256 |
| `trace::RINGS` | 136 |
| `stall_report::WATCHES` | 128 |
| `CURRENT_CAPABILITIES`, `machine_statistics::SINK` | 64 each |
| `GDT` | 56 |

The rows sum to 160,553 bytes, 126 more than the measured slope; alignment between the arrays
accounts for the difference. Stacks are 151,552 bytes of the 160,427. Allocated when a processor
starts, as FreeBSD and Linux do, they leave about 8.7 KiB a seat that every build pays, of which the
`TSS` is 8.3 KiB. With the `TSS` allocated at start too, an empty seat costs about 0.7 KiB. Static,
the cost at each candidate bound is:

| bound | whole static image | empty seats, stacks allocated at start | empty seats, stacks and `TSS` at start |
|---|---|---|---|
| 8 | 2.7 MiB | | |
| 128 | about 21 MiB | about 1.1 MiB | about 0.1 MiB |
| 256 | about 41 MiB | about 2.2 MiB | about 0.2 MiB |
| 1,024 | about 158 MiB | about 8.7 MiB | about 0.7 MiB |
| 4,096 | about 630 MiB | about 35 MiB | about 2.8 MiB |

A build at a bound of 64 fails to compile: `machine_statistics_contract/src/lib.rs` asserts that
the page fits its 4 KiB frame, and 65 lines of 64 bytes do not. 32 is the largest power of two that
fits the statistics page's one frame. The power of two is `lock_wait`'s, which masks a processor
index by the bound less one. In the code read, any change to the bound re-mints both pages' magic;
the processor-bound ruling takes the bound out of the current-processor page's identity, and gives
the statistics page a line for each present processor.

## Booting a 96-processor guest

The unmodified bound-8 kernel, booted under QEMU with KVM on a two-socket x86_64 host, with
`-machine q35 -cpu host -m 1G` and no initial ramdisk, so the kernel self-tests ran and user
programs did not:

| `-smp` | result |
|---|---|
| 8 | 8 online |
| 9, 16, 32 | 8 online; the rest parked, with a message naming each core whose local APIC id is past the bound |
| 33 | 8 online of 32 described; the MADT read stops at `MAXIMUM_ACPI_CPUS` |
| 96 (2 sockets, 24 cores, 2 threads, 2 memory nodes) | the ACPI line counts 96 enabled; the processor list says 32 described; 8 online; the SRAT is listed and never read |

No count from 9 to 96 crashed or hung. The kernel parks what it cannot seat, so there is no failure
point above 8: there is a ceiling at 8. The boots found one defect. Past 32 the summary reports 32
processors described when the firmware described more, which [milestone 1232 (nife boots every
processor the firmware describes)](../../roadmap/1232-nife-boots-every-processor-the-firmware-describes.md)
fixes along with the bound.

## A lock's cost on two sockets, from user space

A cross-check of what milestone 1236 (a queue lock for what stays shared) expects, run in C with
pinned threads on an 80-processor, two-node KVM guest that other work was also loading. A thread
takes the lock, writes one cache line, releases it and spins about 200 iterations outside it.

| threads | ticket lock, millions a second | MCS lock, millions a second |
|---|---|---|
| 2 | 2.7 to 3.0 | 2.5 to 2.6 |
| 8 | 1.5 to 1.6 | 2.6 to 2.9 |
| 16 | 1.3 | 2.7 to 3.1 |
| 32 | 1.1 | 3.0 to 3.1 |
| 80 (every processor, host loaded) | 0.01 | 0.02 |

A ticket lock loses 60% of its throughput from 2 threads to 32, because every waiter rereads the
one line a release writes. The MCS lock holds level, because each waiter spins on its own line.
Both fall by two orders of magnitude when every virtual processor is busy on a loaded host: a
preempted holder or next-in-line stops the queue. FreeBSD's adaptive mutex stops spinning when the
owner is not running, and Linux's paravirtual spin lock yields to the hypervisor. Running well as
a guest needs one of these.

The same guest showed no difference between a cache line passed within a node and one passed
across (about 180 ns one way in both cases). The guest's two nodes do not match where the host
placed its processors. So the cost of crossing a node needs a bare-metal measurement, and a guest's
reported topology is not evidence of it.

## How the targets were chosen

The reasoning behind each number in §336's table of targets. The sources it names are in
[`prior-art.md`](prior-art.md).

- Null system call, cost per job. radon's rise from one task to four after milestone 761
  (capability lookup off the global lock) was 110 ticks to 120, 9%, with about 5 ticks of that from
  preemption. Holding that rise to 96 means no line on the path is shared.
- Independent IPC pairs. Reasoned, not measured: pairs that share nothing should add linearly, and
  0.25 covers interrupt, timer and cache effects. seL4's big lock plateaued after 3 cores in its
  paper's worst case, so the number excludes a design that serializes the kernel.
- Lock found held. Milestone 761 brought its lock to 0.05%. Boyd-Wickizer et al. show that a
  contended non-scalable lock collapses suddenly as processors are added, so a lock past 1% at 96 is
  a finding before it is a collapse.
- Memory nodes. FreeBSD's `DOMAINSET_PREF` policy, which falls back only when a node is empty.
- Crossing a socket. The hardware's floor: the call and the reply each move at least one line.
  Barrelfish measured a one-line message at 180 cycles within a shared cache and 450 to 618 across
  sockets.
- As a guest. A lock that spins behind a descheduled holder collapses under a loaded host, as the
  [lock comparison](#a-locks-cost-on-two-sockets-from-user-space) shows.

## Where nife stands

Measured 2026-12-09 on `nifeos/nife@1d9de7a573`:

- nife runs at most 8 processors on any machine. A guest with 96 virtual processors boots with 8
  online and parks the rest with an honest message. No count from 9 to 96 crashed.
- The 8 is `CPU_ID_BOUND`, part of the current-processor page's identity and so published. A
  program sizes its per-processor arrays by it.
- The kernel seats a processor at the slot its hardware id names. On a two-socket x86_64 server
  with SMT, socket 1's APIC ids begin at 64 or above, so 96 threads need a bound of at least 128
  unless ids become dense.
- Past 8, the next walls are 32 (the x86_64 MADT read, which also takes no x2APIC entries), 63 (the
  machine statistics page, one 4 KiB frame) and 64 (the online mask, one `usize`). 32 is the
  largest power of two the statistics page's one frame holds.
- Every seat costs 160,427 bytes of kernel image whether a processor sits in it or not; 151,552
  of that is stacks.
- The kernel reads no SRAT or SLIT. One frame bitmap under one lock spans all RAM, so the frames
  a processor gets land on either socket by chance.

## The one-page lists

Read 2026-12-09 on `nifeos/nife@d531ffd8ed` and the `moho_abi` it generates from:

- The block roster holds 510 devices: a 16-byte header and 8-byte entries in one page.
- The boot information page holds 102 records, `MAXIMUM_RECORDS` in
  `crates/boot_information_contract/src/lib.rs`. The kernel stages at most 16 before it writes the
  page, `MAXIMUM_STAGED` in `kernel/src/user/boot_information.rs`, and `stage` panics on the
  seventeenth. `grant` panics if the staged records do not fit the page.
- The program argument page holds 4,080 bytes. `std_runtime_contract` places it at `ARGS_PAGE`,
  `0x1400_0000`, and the resolver page at `RESOLVER_PAGE`, `0x1500_0000`. A run there could not pass
  16 MiB.
- std's `args` reads an argument page that does not parse as no arguments
  (`patches/std-nife/overlay/std/src/sys/args/nife.rs`), so a program cannot tell a refused page
  from an empty command line.

*Name: provisional. calef names files.*
