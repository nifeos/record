---
status: NOT-STARTED
raised: 2026-12-01
milestone_dependencies: none
decision_dependencies: none
machine_requirements: riscv64 silicon with a DesignWare Mobile Storage Host controller and a microSD card
specific_machine: radon (the polled baseline of 10,959 KiB/s came from it)
needs_person: yes
---
# 1195. `designware_mobile_storage` waits on its interrupt between polls

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1149-designware-mobile-storage-waits-on-interrupts`.)*

What drives it: the SD block server on radon spins on the counter for every wait, so the hart it
runs on stays busy for as long as a transfer lasts. What it saves: that hart's time while the
controller works, measured below, and the same for any other caller of the crate that owns an
interrupt.

Reuse: the kernel's `Interrupt` capability, which the virtio, xHCI and entropy drivers already hold.
Also the `Timer` object of milestone 106 (a wait that ends on either the interrupt or the deadline),
which `net_stack` already binds beside its interrupt. No crate offers a DesignWare driver that keeps
a polled path and a caller-owned wait; the prior art below is what this lane read instead.

## The gap

The crate polls with the line masked, and says so in its README's `BUGS`. Every wait in
`src/host_controller.rs` and `src/internal_direct_memory_access.rs` goes through
`HostController::is_condition_met_within`. It loops reading a register and
`RegisterWindowAndClock::now_microseconds` until a condition holds or a deadline from `Deadlines`
passes. The deadlines are 100 ms for a command, 500 ms for a data phase with no progress and one
second for the card holding `DAT0` busy. `HostController::reset` clears `CONTROL_INTERRUPT_ENABLE`
and writes 0 to the interrupt mask. Nothing in the loop yields.

On the nife side, `components/src/designware_mobile_storage.rs` implements `now_microseconds` as
`monotonic_nanoseconds() / 1000`, and `kernel/src/user/designware_mobile_storage_service.rs`
grants the process no `Interrupt`. The JH7110's controllers sit on platform-level interrupt
controller (PLIC) sources 74 and 75. `machine_discovery`'s `jh7110::designware_mobile_storage::Slot`
reads them from the tree's `interrupts`, but the vendor tree radon's firmware hands over has none
(`SLOT_INTERRUPT_NUMBERS` holds mainline's two).

Ruled 2026-12-01 (UTC), milestone 1142 (`designware_mobile_storage`: the release review's
findings), door D6, option A: the crate keeps its one trait with a clock read, not a delay. This
milestone keeps that: the clock stays the only judge of a deadline.

## What the crate gains

A caller that owns the interrupt may sleep between polls; a caller without one polls as today. The
crate never owns an interrupt, registers a handler or blocks on its own. Two shapes do that.

1. Recommended: an optional wait hook. A provided method on `RegisterWindowAndClock`,
   `wait_for_interrupt(&mut self, wait: Wait, deadline_microseconds: u64)` (names provisional),
   whose default returns at once. `is_condition_met_within` calls it between a failed look and the
   next clock read. `Wait` names what the crate waits on: a command, a data request, the end of a
   data phase, the engine's completion or the card busy. The caller can then spin through a short
   wait and sleep through a long one. Before each call the crate unmasks the interrupt bits that end
   that wait, and it clears them in `RINTSTS` or `IDSTS` after. The hook may return early, late or
   for no reason; the crate reads the register and the clock again whatever it returns, so a missed
   or spurious interrupt costs a look, never a wrong answer. An associated constant,
   `WAITS_FOR_INTERRUPT: bool = false` (provisional), decides whether `reset` sets the controller's
   interrupt enable, so a default caller's line stays masked as the README says.
2. A sans-I/O split: each operation becomes a start step and a finish step that reports
   "not yet" or the answer, and the caller loops, sleeps or awaits between them. This fits an async
   executor best, as embassy's driver shows. It loses on moving parts: every operation gains a
   state value, the polled calls become wrappers over two steps, and the 22 Kani harnesses restate
   their properties over that state. Nothing asks for an async caller today. It stays possible
   later beside option 1, since both add rather than replace.

A separate trait passed as a third type parameter, as `D` is for the engine, also works. It
splits what D6 kept as one trait, which is why option 1 puts the hook on the existing one.

### Additive and breaking changes

The crate is at 0.1.0-pre.4 with `publish = false`, and nife pins `f52f89ac` (0.1.0-pre.3).

| change | kind |
|---|---|
| the provided hook with a default that returns at once | additive; a caller type with a method of that name may need a qualified call |
| the `Wait` enum, `#[non_exhaustive]` | additive |
| the associated constant, default `false` | additive |
| unmasking and clearing bits only under that constant | additive |
| a third type parameter with a default type | additive in practice |
| start and finish steps beside the polled calls | additive |
| a required hook, a required bound, or the polled calls removed | breaking |
| `reset` enabling the interrupt by default | breaking, in behavior |
| a delay in place of `now_microseconds` | breaking, and refused by D6 |

Nothing here must land before the first publish, provided the change keeps to the additive rows.
Landing it before 0.1.0 still costs less, since the first publish then documents the hook and the
release review reads it once.

## What nife's service gains

`designware_mobile_storage_service` binds the slot's PLIC source to a rendezvous, enables it and
grants the process an `Interrupt` in a free slot, the way `entropy_service` grants a virtio
device's line. The source comes from the tree's `interrupts` when present and from
`SLOT_INTERRUPT_NUMBERS` otherwise. The service also binds a notification for a `Timer`, as
`net_stack`'s `wait_for_nic` does, so a wait ends on the line or on the deadline. `interrupt_wait`
alone blocks until the line fires, which would turn a silent controller into a hang.

The driver program implements the hook: arm the timer for the deadline, `interrupt_wait`, then
return. It calls `interrupt_acknowledge` after the crate clears the status, on the hook's next
entry, so a level line cannot fire again on status the crate has not read. The timer fires at the
first scheduler tick after the deadline, up to 10 ms late, which the deadlines tolerate.

No JH7110 device line reaches a user-space driver yet: the entropy driver and the Ethernet port on
radon poll. So the first bench step is the line itself, under the vendor tree, before any number.

## Measuring the benefit

Today's timed 8 MiB read runs inside the kernel's `storage_bench`; the EL0 server answers one
request there. The measurement needs a timed read through the EL0 server, so this milestone adds one
to the same bench boot: 64 MiB at 128 blocks per request. That takes about six seconds at the polled
rate, so the 10 ms tick resolves the hart's time to about 1%.

- CPU time. `machine_statistics_contract`'s per-hart `BUSY_TICKS` and `IDLE_TICKS`, read before
  and after the read, for a build that polls and a build that waits, on the same card in one boot.
- Latency per command. The server records each request's start and finish with
  `monotonic_nanoseconds` and prints a histogram (p50, p90, p99, maximum) for one-block and
  128-block reads, for both builds. An interrupt adds a PLIC claim and a scheduler wake to each
  wait, so a short command may get slower; the record says so if it does.
- Throughput, against the polled 10,959 KiB/s.

The two data paths differ. Through the FIFO the processor still moves every word, so a wait ends at
each FIFO threshold, roughly every 23 µs at that rate, and the interrupt may cost more than the spin
it saves. Through the engine (IDMAC) one interrupt ends a whole transfer. The EL0 server uses the
FIFO only, and the engine path is the outstanding item of milestone 53 (the board's own peripherals:
network and storage on real silicon). So the FIFO run comes first and the engine run follows when 53
delivers it.

Milestone 833 (the same storage benchmark on nife and Linux, by porting real fio) does not fit yet:
it measures the NVMe server on xenon and waits on milestone 812 (`std::thread::spawn` runs real
threads in one address space). Once it runs, an SD leg on radon is a follow-on there, not a
dependency here.

## Prior art

Each read 2026-12-01 (UTC) at its default branch: OpenBSD `7ee2438ea8f0`, Linux `19cc08c1a6a6`,
FreeBSD `b393df657811`, embassy `5776522d99fc`.

| system | how it waits | its bound |
|---|---|---|
| OpenBSD `sys/dev/fdt/dwmmc.c` | `dwmmc_exec_command` sleeps until `dwmmc_intr` reports the engine done; the rest polls in `delay(100)` steps | one second per sleep (`tsleep_nsec`), then a count of polls |
| Linux `drivers/mmc/host/dw_mmc.c` | `dw_mci_interrupt` and a work item drive a state machine; `dw_mci_wait_while_busy` still polls the busy bit | one watchdog `hrtimer` per request leg (`dw_mci_wd_arm`); 500 ms for busy |
| FreeBSD `sys/dev/mmc/host/dwmmc.c` | `dwmmc_intr` completes the request | a callout armed in `dwmmc_start_cmd`, `dwmmc_req_timeout`: one second, ten with data or busy |
| embassy `embassy-stm32/src/sdmmc/mod.rs` | `complete_datapath_transfer` awaits a waker that `InterruptHandler` wakes; `exec_command` spins | the controller's own data timer (`data_transfer_timeout`); `try_until` bounds only the voltage switch |

Where nife differs: the systems above own the interrupt inside the driver. This crate leaves it to
the caller, as it leaves the clock and the register window, so one crate serves a kernel, an EL0
server and a bare-metal loop. Like OpenBSD and Linux, it keeps the busy wait polled, since the
controller has no interrupt for `DAT0` going idle. Like Linux, it keeps a software deadline beside
the interrupt rather than trusting the controller's timers.

A worked example: a 128-block read through the engine. The crate starts the chain and calls the
hook with the engine's completion and the remaining 500 ms. The program arms its timer and waits.
The line fires about 47 ms later at the polled rate; the program returns, the crate reads `IDSTS`,
clears it and finishes. The hart sat idle in between, where today it reads the clock in a loop.

## Two repositories, in order

1. `partsfoundry/designware_mobile_storage`: the hook, `Wait`, the constant, the masks, and the
   simulator raising its line so a host test shows each wait unmasks the bits that end it and
   clears them after. The README's `BUGS` line "Polled, with interrupts masked" says what stays
   polled. Its own queue merges it.
2. nifeos/nife, a separate pull request that bumps the pin and cites
   `partsfoundry/designware_mobile_storage@<sha>`: the service's grant, the program's hook, and the
   bench's EL0 read. That pull request names step 1 as what it waits for.

## Doors, for later rulings

None is ruled here.

One-way, since a caller outside the repository acts on each once 0.1.0 is out:

- The shape: a provided hook on `RegisterWindowAndClock` (recommended), a separate trait, or the
  start and finish split.
- The hook's contract. Recommended: the crate promises nothing about how often it calls the hook,
  and the hook may return at any moment. A promise added later loosens nothing for an implementer;
  one withdrawn after release breaks the implementers that relied on it.
- Whether the masked default stays a documented guarantee. Recommended: yes, the stricter choice.
- Names of the hook, `Wait`, its variants and the constant.

Two-way:

- Whether the crate spins a short budget before calling the hook, as OpenBSD polls after its wake.
  Recommended: no budget in the crate; the caller decides from `Wait`.
- Which waits nife's program sleeps through: settled by the latency histogram.
- The FIFO thresholds when the FIFO path waits on interrupts.
- If the `Timer` binding cannot end an `interrupt_wait` for this program, a deadline on
  `Interrupt::WAIT` itself is a change to the system call surface, and the lane stops and writes it
  up rather than building it.

## Collisions

- Milestone 1181 (the `e1000e` driver waits on a receive interrupt) is the same change for the NIC
  on xenon; the two share no file.
- Milestone 1142's findings P0-1 to P0-6 change the same crate's interface. Whichever lands second
  carries the other's tests.
- Milestone 53 owns the engine path; this milestone does not build it.

## Done when

1. The crate's host tests show the hook called for each `Wait`. The default build writes 0 to the
   mask and never sets the interrupt enable. Every deadline still fires with a hook that never
   returns early and with one that returns at once.
2. On radon, the EL0 server reads 64 MiB through its hook with the line granted, and the bench log
   shows the program woke on the interrupt, not only on its timer.
3. The bench prints busy ticks, the latency histogram and throughput for the polled and waiting
   builds, FIFO path, and the record states which waits the program sleeps through and why.
4. nife's `bench/` holds the console log, and the `BUGS` lines that say "Polled" in the crate's
   README, `components/src/designware_mobile_storage.rs` and
   `notes/designware-mobile-storage.md` say what is true after it.

## Follow-on

- **Milestone 53.** The engine path through the EL0 server; criterion 3's engine run follows it.
- **Milestone 833.** An SD leg on radon, once fio runs there.
- **Milestone 1299.** The card-detect interrupt, in
  `design/roadmap/1299-designware-mobile-storage-card-detect-interrupt.md`. The card-detect work is
  milestone 1299 (the designware_mobile_storage driver learns of a card change from its interrupt).

## BUGS

- The FIFO threshold interval is an estimate from the polled rate and a 128-word FIFO, not a
  measurement.
- Whether radon's PLIC delivers source 75 under the vendor tree is untested.

## Index row

The SD and eMMC driver spins on the clock for every wait. An optional wait hook lets a caller with
the interrupt sleep between polls while the clock keeps every deadline. nife's EL0 server gets the
controller's PLIC line with a timer beside it, and radon measures busy ticks and latency per
command against the polled build.
