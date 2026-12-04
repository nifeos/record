# The JH7110 watchdog: how the block counts, and what was read

*Name: provisional, minted 2026-10-24 (UTC) by comments/929-crates-18.*

`crates/jh7110_watchdog` holds the logic (the offsets, the sequences, the arithmetic and the
device-tree query), and `kernel/src/drivers/jh7110_watchdog.rs` walks its sequences. Milestone 593
(a wedged kernel resets itself, through a watchdog that does not need asking) is the plan and holds
the bench step.

## How the block counts

The block is SP805-like: its registers follow the layout of Arm's SP805 watchdog (Arm DDI 0270),
which it resembles and is not shown to be. Software loads a count of core-clock ticks and
the counter runs down. At zero it raises its interrupt and reloads. At zero again with the interrupt
still raised, it asserts reset. A write to the interrupt-clear register clears the interrupt and
reloads the counter from `WDOGLOAD`, and that is the pet: three accesses, unlock, interrupt clear,
lock (NetBSD's `jh7110_wdt_tickle` does the same).

So the reset lands `2 x LOAD / f` after the last pet. `load_for` halves the time a caller asks for,
as NetBSD's `jh7110_wdt_setmode` does, so the number a caller writes is the time to the reset.

Every register write is refused until `0x1ACCE551` is written to the lock word. Each sequence in the
crate unlocks first and locks last. A write before the unlock is dropped silently, and a sequence
that ends unlocked leaves the timer open to any stray store.

The core clock is `wdt_core`, a gate of the 24 MHz oscillator. So the longest reset the block can
arm is about 357 s (`max_reset_after_seconds`).

## Sources

- NetBSD's `sys/arch/riscv/starfive/jh7110_wdt.c` (revision 1.1, `b5c3b752fddf`). It gives the
  offsets, the control bits (interrupt enable at bit 0, reset enable at bit 1), the unlock key and
  the halving. Its `jh7110_wdt_start`, `jh7110_wdt_tickle` and `jh7110_wdt_stop` give the arm, pet
  and disarm sequences. OpenBSD has no JH7110 watchdog driver.
- Arm's SP805 manual (DDI 0270), for what each register does: the lock, the reload on an interrupt
  clear, and the masked-interrupt status register, `WDOGMIS`.
- NetBSD's `sys/arch/riscv/starfive/jh7110_clkc.c` (revision 1.8, `f8eb5459e242`). It gives
  `wdt_core`'s parent, the oscillator, and the clock numbers 122 and 123.
- The JH7110 technical reference manual (`JH7110-TRMEN-001`, preliminary version 2). It gives the
  `WDT` window, 64 KiB at `0x1307_0000`, the 24 MHz reference, and the core clock as a gate with no
  divider (SYS CRG table 124). Its SYS CRG table 194 gives the reset bits, 109 and 110, numbered
  as `jh7110_clkc.c` numbers resets.
- `StarFive`'s U-Boot `JH7110_VisionFive2_devel` branch: `arch/riscv/dts/jh7110.dtsi` and its clock
  and reset headers. It gives the vendor binding `starfive,dskit-wdt`, clocks 123 and 122, and
  resets 109 and 110.

## Limits

- QEMU has no model of this block. CI exercises the arithmetic, the sequences and the tree query,
  and only a board can test the reset itself. Run on one board, netbooted only (milestone 593's
  bench step, 2026-10-22); a reset back into a card boot is unseen. The three-access pet has run
  there only with the count near full, so its clearing of a pending first expiry is unseen.
- No evidence of a watchdog reset survives it that this crate knows of. The x86_64 TCO has
  `SECOND_TO_STS`, but no JH7110 source read here names a reset-cause register. So a second boot
  cannot say the watchdog ended the first, only that it came back in the expected window.
- The vendor node also states `clock-frequency = <2000000>`; nothing here reads it. The core
  clock's rate is the oscillator's, taken from the clock driver and not from the tree. A
  gate's rate is its parent's, and the tree names only the gate. The kernel measures the counter
  against its own timer before it trusts this number (`rate_agrees`).
