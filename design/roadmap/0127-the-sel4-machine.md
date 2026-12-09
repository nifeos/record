---
status: NOT-STARTED
raised: 2026-08-15
milestone_dependencies: none
decision_dependencies: none
machine_requirements: x86_64 silicon
specific_machine: xenon (the machine every system in journey 8's table shares, so both kernels run on one machine)
needs_person: yes
---
# 127. The seL4 machine: xenon, so one machine under journey 08's controls referees the comparison

*(Title provisional.)*

seL4 and nife both run on xenon, an x86_64 Core i5-7500T. Both run under the controls of
[journey 8's benchmark](../journeys/08-a-second-kernel-for-moho/benchmark.md) and
[the reference columns](../../notes/cross-os-reference-columns.md). Coremark and STREAM agree before
any other row counts, each system gets a fresh image on the same physical machine, and every row
records its mitigations state. The milestone completes when `sel4bench` runs on xenon at the
Foundation's manifest, its Skylake row sits beside the published one, and nife's message-passing and
context-switch rows come from the same machine. The comparison itself remains milestone 25's,
sequenced behind the customer path by the ranking function.

Why one machine. notes/benchmarks.md carries a caveat: "a large part of the gap closing is the
machine, not the kernel". Only one machine under both kernels removes it, and xenon is the machine
the whole journey 8 table shares. seL4's own CI runs `sel4bench` on x86 hardware, and its
performance page publishes a Skylake row (an i7-6700) with xenon's core. Our run reproduces that row
before anyone trusts it beside nife's.

The outside reference. seL4's published Jetson TX1 figures (IPC call 413 cycles, reply 426) stay
in notes/benchmarks.md, labeled as measured on different silicon: the Cortex-A57 is another core
with another clock. No aarch64 comparison runs on one machine, since no aarch64 board with seL4
hardware CI is on the bench (notes/aarch64-board-survey.md).

The state of the work. The build and the boot exist and rehearse cleanly: sel4bench at the page's
manifest, packed into one UEFI file per configuration that GRUB boots on xenon by network or stick
(`bench/xenon-sel4bench/`). It has not run on xenon. It needs calef at the power button, up to five
boots. [notes/benchmarks/sel4bench-on-xenon.md](../../notes/benchmarks/sel4bench-on-xenon.md) has
the runbook and the verdict criteria, fixed before the run. It also lists what is not
apples-to-apples: the x86 "cycle" is a TSC tick, xenon's microcode may make seL4 refuse the
published configuration, and the Foundation's clock settings are unpublished.

What stays an aarch64 board's, whichever machine runs the comparison: the `PMCCFILTR_EL0` question
milestone 25 (cross-OS performance comparison) records, and nife's own aarch64 cycle counts, on
krypton.

## Prerequisite 1 (2026-09-02): the EL2 to EL1 entry drop, built and rehearsed on QEMU

**Built.** The EL2 to EL1 drop is one of the two pre-board prerequisites of any aarch64 board
(the other is the aarch64 half of milestone 74 (cycle counters)). It is not this milestone's
deliverable, and nothing here has run on silicon.

nife had only ever been started by QEMU's `virt`, which puts a payload at EL1. No real aarch64
bootloader does. `boot.s` now reads `CurrentEL` and drops itself to EL1 when it finds itself at
EL2, and continues unchanged when it is already there. Detection rather than a build-time switch,
because a switch means one binary for QEMU and a different one for a board, which is the arrangement
that produces a defect nobody can reproduce on the machine they have.

**Both entries take the drop, and the second is not defensive symmetry.** PSCI starts a core at
the highest implemented non-secure exception level whichever level called `CPU_ON`, so under an
EL2 the secondaries arrive at EL2 even though EL1 asked. A kernel that dropped only core 0 would
come up single-core-correct and fault on its second, which is the worst shape a bug can have.

The registers configured before the `eret`, and where the list comes from. Every one is a
register whose reset value is UNKNOWN or which a bootloader may leave however it liked, so at EL1
it is either invisible (the kernel cannot write `HCR_EL2`) or reads as something the kernel would
then believe. The register semantics are Arm DDI 0487 (the Arm Architecture Reference Manual for
A-profile); the choice of which ones was checked against Linux's `arch/arm64/kernel/head.S`
`init_el2`, which is the same list arrived at independently by people who have booted on
everything.

| register | why it is on the list |
|---|---|
| `SCTLR_EL1` = `0x30d0_0800` | RES1 bits only: MMU, caches and alignment checking off, little-endian. The MMU-enable further down `boot.s` read-modify-writes this register, so entering at EL2 without it would `orr` three bits into garbage. Linux's `INIT_SCTLR_EL1_MMU_OFF`. |
| `HCR_EL2.RW` | EL1 is AArch64. Zero means AArch32, which is what a cleared `HCR_EL2` gives. Every other bit stays zero, which is what says stage-2 is off and EL1 does not trap up. |
| `CPTR_EL2` = `0x33ff` | RES1 with `TFP` clear, so FP and SIMD work at EL1 and EL0. A set `TFP` faults the first floating-point instruction anywhere in the system, which on this ISA includes the compiler's own `q`-register `memcpy`. |
| `HSTR_EL2` = 0 | No AArch32 system-register traps. One instruction to make the answer definite rather than inherited. |
| `MDCR_EL2` | No debug or PMU traps to EL2, and `HPMN` = `PMCR_EL0.N` so every event counter is EL1's. **This one is on the other prerequisite's path**: `MDCR_EL2.TPM` traps every EL1 access to `PMCCNTR_EL0`, which is exactly what the aarch64 half of milestone 74 (cycle counters) reads. A flat zero is wrong: zero is a reserved `HPMN` without FEAT_HPMN0, which an A57 lacks, and 74's boot line then shows `0 event counters visible` under `NIFE_EL2=1`. Linux's `init_el2` writes `PMCR_EL0.N`, and so does this. |
| `MDSCR_EL1` = 0 | No EL1 debug exceptions armed. A bootloader that was itself debugged can leave single-stepping on. |
| `CNTHCTL_EL2` bits 0-1 | `EL1PCTEN` and `EL1PCEN`: EL1 access to the physical counter and timer does not trap. |
| `CNTVOFF_EL2` = 0 | Subtracted from the physical counter to make the **virtual** one, which is the counter `arch/aarch64/timer.rs` deliberately uses. Leaving it is leaving the system clock offset by an arbitrary 64-bit number. |
| `VPIDR_EL2`, `VMPIDR_EL2` | **These are what `MIDR_EL1` and `MPIDR_EL1` return at EL1 once EL2 is implemented.** Not copying the real values across leaves the core-parking branch, `arch::isa`'s refusal check and the SMP bring-up all reading garbage, each failing far from the cause. |
| `VTTBR_EL2` = 0 | Stage-2 is off, but this register's VMID still tags the EL1 TLB entries about to be created, so a stale value tags them with a number nothing invalidates by name. |
| `SPSR_EL2` = `0x3c5` | D, A, I, F masked, `M[3:0]` = EL1h. Masked interrupts are what EL1 entry looks like on the QEMU path too, and nothing can take one until `exceptions::initialize` writes `VBAR_EL1`. |
| `ELR_EL2` | The continuation, as a physical address (`adr`, not `ldr =`: the MMU is off). |

**Deliberately not on the list, each for a stated reason.** `SCTLR_EL2` is left alone, because
the arm64 boot protocol requires the MMU and caches off on entry and this kernel takes that
contract rather than re-proving it. `ICC_SRE_EL2` is a GICv3 register and `drivers/gic.rs` speaks
GICv2 only (notes/aarch64-board-survey.md), which is the same reason this board was chosen.
`CNTFRQ_EL0` is writable only at the highest implemented level and is firmware's to set; writing
our own guess would replace a real number with an invented one.

### QEMU could rehearse it, which is much better than reasoning

`qemu-system-aarch64 -machine virt,virtualization=on` gives the machine a hypervisor level and
starts the payload there, which is what U-Boot does on a board. `NIFE_EL2=1` in the aarch64 runner
turns it on (TCG only; HVF has no nested virtualization to offer, and asking for both fails loudly
rather than silently ignoring one).

What was run and what it showed:

- `script/test`, default: green on all three architectures, `smp: psci over hvc`, four cores
  online. The unchanged path.
- `NIFE_EL2=1 script/test`: green on all three architectures, `smp: psci over smc`, **four cores
  online**, which is the secondaries' drop working and not merely core 0's.
- The boot banner, both ways: `exception level : EL1  (entered here)` by default, and
  `exception level : EL1  (entered at EL2, dropped in boot.s)` under `NIFE_EL2=1`. Two numbers
  because on a board's first boot they are the two different questions.

**The rehearsal corrected an assertion, which is the part that could not have been reasoned to.**
`the_psci_call_was_read_from_the_machine` asserted the conduit was `hvc` as a constant, and the
EL2 run failed it. It should have: with a real EL2, an `hvc` from EL1 lands in that EL2 rather
than in firmware, so QEMU implements PSCI on `smc` and says so in the tree, and TF-A will do the
same on a board. The test now asserts the *pairing* of entry level and conduit, which is stronger
than the constant was, because the machine is not free to say either.

### What only silicon can confirm

The rehearsal proves the mechanism on an emulator whose EL2 QEMU implements. It cannot prove
anything about NVIDIA's boot chain. These stay open and are the first items on the bench list:

- The entry level from this U-Boot really is EL2, rather than EL1 with a hypervisor already
  installed, or something a JetPack-specific chain does differently.
- `x0` really holds the DTB pointer. Linux's `Documentation/arch/arm64/booting.rst` says a
  `booti` payload gets the device tree's physical address in `x0` and zero in `x1`-`x3`. That is a
  **firmware contract, not a measurement**, and this project has a scar exactly here: it once told
  calef QEMU passed a device tree in `x0`, printed it, and got zero. What is verified today is
  QEMU's behavior, continuously, by `device_tree_pointer_was_provided`.
- PSCI states `smc` and answers a non-Linux payload on the shipped TF-A revision.
- `PMCCNTR_EL0` is readable at EL1 once `MDCR_EL2` is cleared, with the shipped secure-world
  settings. `MDCR_EL2.TPM` is the EL2 half; `MDCR_EL3`/`SDCR` is TF-A's and is not ours to write.
- Whether U-Boot leaves the MMU on. The boot protocol says off, and `enter_el1` takes that
  contract rather than checking `SCTLR_EL2.M`.

### The bench procedure, in order

The first light of an aarch64 board, krypton, whose board memory map milestone 803 (krypton boots the aarch64 kernel) carries. The console is the board's own UART.

1. Power on with no SD card and capture U-Boot's own banner. Expected: a U-Boot version and
   an autoboot countdown. Failure: silence means the cable, the baud, or a boot chain too old to
   reach U-Boot, and the flashed-L4T-revision detour the block above budgets for. Nothing below
   is meaningful until this prints.
2. Interrupt autoboot and run `bdinfo` and `printenv fdt_addr_r kernel_addr_r`. Records the
   DRAM base and where U-Boot intends to place things, which is what the board memory map in
   `boot.s` will be written against. Expected: the board's own DRAM base, not the
   `0x4000_0000` QEMU `virt` hardcodes.
3. Boot the image with `booti`, kernel image and DTB loaded from the SD card. Expected: the
   banner, and specifically `exception level : EL1  (entered at EL2, dropped in boot.s)`. **This
   line is the milestone's deliverable**: a byte over serial from the board, and it happens to be the
   byte that reports this prerequisite worked.
   - Failure, silence: the machine faulted before the UART came up. The map in step 2 is the first
     suspect, then the entry level in step 4.
   - Failure, `(entered here)` with `EL1`: U-Boot entered at EL1 after all, the drop was a branch
     not taken, and everything below still holds. Record it; it makes the board *less* interesting
     as a rehearsal, not broken.
   - Failure, garbage characters: the UART divisor, not the kernel. The board's UART driver and clock are the suspects.
4. Read the device tree line in the same banner (`device tree : 0x...`). A zero is the `x0`
   contract failing, which is the one item on this list with a scar behind it. If it is zero, print
   `x1`-`x3` too before concluding anything, because `booti` and `go` differ here and the survey
   left which one open.
5. Confirm four cores. Expected `smp: psci over smc, CPU_ON 0xc4000003` and `4 core(s)
   online`. One core online with a PSCI error is TF-A refusing the call; one core online with no
   error is `/psci` absent from the DTB U-Boot passed. Four cores online is the secondaries' drop
   confirmed on real firmware, which is the claim the QEMU rehearsal can only make about QEMU.
6. Then milestone 74's half, which is now a line the boot prints rather than a step to perform.
   Since 2026-09-19 every core starts and checks its own `PMCCNTR_EL0` in `timer::initialize`, and
   the boot prints `cycles : PMCCNTR_EL0 running on 4 of 4 cores (...)` right after step 5's `smp`
   line.
   - `running on 4 of 4 cores`: the counter runs with the shipped secure-world settings. Then run
     `script/bench` on the board and read the `cycles_per_tick` probe. It should be near the core
     clock over `CNTFRQ` and **not** a clean integer, which is
     the emulator's signature (QEMU prints exactly 16.00). Record it, and publish no cycle figure
     until calef has ruled on `PMCCFILTR_EL0` (design/roadmap/proposals/the-aarch64-half-of-74.md).
   - `enabled but did not advance ...; refused`: the registers were writable and the counter did
     not count, which on a board means the secure world prohibits Non-secure counting
     (`MDCR_EL3`, TF-A's). A fact about the firmware, not a kernel bug; record it.
   - `no PMUv3`: the core has PMUv3, so this would mean `ID_AA64DFR0_EL1` is not what the part is.
   - Silence or a fault before this line, and after step 5. This ordering changed and it is
     worth knowing: the kernel's **first** PMU access is milestone 228's `PMUSERENR_EL0` write in
     `timer::initialize`, which runs on core 0 *before* the banner and on each secondary during step
     5. If TF-A left `MDCR_EL3.TPM` set, that write traps to EL3 and the boot stops there, so the
     earlier step list's promise that nothing touches the PMU until step 6 no longer holds. The
     last line printed says how far it got. The kernel makes the first PMU access at init, so the
     order is not the procedure's to choose, and the procedure says where to look instead.

## Scope note

This is the machine and the same-machine run, nothing else; milestones 25 (the comparison) and 74 (the
counters) stay themselves. The survey's other finding is recorded where it belongs and not here:
`gic.rs` is GICv2-only, and a GICv3 driver milestone should be minted deliberately someday, since
this is the last GICv2 generation anyone will buy. Nothing here advances the aarch64 IOMMU story;
16b's silicon gate stands.

## Index row

seL4 and nife run on xenon under journey 8's controls, so one machine referees the comparison.
seL4's published TX1 figures stay as an outside reference measured on different silicon; the
Jetson TX1 is not bought. The comparison work stays milestone 25's, behind the customer path by the
ranking function.
