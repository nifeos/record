# The aarch64 board for the seL4 comparison

*(Milestone 25's leftover. Surveyed 2026-08-14; prices and stock checked that day. This note is the
selection block in milestone 87's shape; the milestone file itself is the integrator's to mint, and
this note's name is provisional.)*

This note chooses a board for the seL4 comparison alone. The board for nife's first general aarch64
machine, chosen for modern features, is surveyed in [the modern aarch64 board
survey](aarch64-modern-board-survey.md).

Milestone 25 is done except for `sel4bench`, which times single operations through the PMU cycle
counter that neither QEMU-TCG nor Apple HVF provides (notes/benchmarks.md, notes/pmu.md). Milestone
74 is the driver that will read that counter; this survey picks the board it reads it on. The
purpose constrains the choice more than usual: the point is nife and seL4 on the same
silicon, so a board seL4 merely boots on fails the milestone even if our port to it is easy.

## The deciding criterion: where sel4bench really runs

"seL4 supports it" spans three tiers, and only the top two serve this milestone. All three are read
from seL4's own trees, not from the marketing page:

- Published. The seL4 performance page carries exactly one aarch64 platform: the Jetson TX1
  (Cortex-A57 at 1.9 GHz, IPC call 413 cycles, reply 426, regenerated 2026-08-13). Those are the
  numbers notes/benchmarks.md already compares against.
  Source: <https://sel4.systems/performance.html>.
- CI-run on hardware. Every push to sel4bench master builds and runs on the Foundation's
  machine queue. The aarch64 platforms in the run matrix: tx1, tx2, odroid_c2, imx8mm_evk
  (the rest are armv7a, x86, riscv). Every run's results land in seL4/sel4bench-results, which is
  public; the page carries one aarch64 row, TX1's.
  Source: `.github/workflows/sel4bench.yml` `hw-run` matrix in <https://github.com/seL4/sel4bench>,
  and `sel4bench-hw/builds.yml` in <https://github.com/seL4/ci-actions>.
- Builds only. sel4bench CI builds images for essentially every armv8a platform in
  `seL4-platforms/platforms.yml`, including rpi4, odroid_c4, and rpi5, but never runs them. RPI4 is
  marked `no_hw_test: true` (the Foundation runs no hardware CI on it at all, sel4test included),
  and RPI5's entry says in a comment "the seL4 foundation has no RPI5 hardware". ODROID-C4 has two
  units in the machine queue for sel4test but is absent from the bench matrix. Source:
  `seL4-platforms/platforms.yml` and `sel4bench/build.py` in <https://github.com/seL4/ci-actions>.

A builds-only board would mean producing the seL4 side's numbers ourselves on a configuration the
Foundation has never validated, which is the "seL4 only boots there" failure with extra steps.

## Requirements, traced to the tree

- GICv2 and GICv3. The kernel drives GICv3 (`drivers/gicv3.rs`,
  `arch/aarch64/gic_cpu_interface.rs`, `notes/interrupts.md`), proven under QEMU's TCG and under
  HVF but on no GICv3 silicon, so the "new GICv3 driver" cells in the tables below mean "an
  unproven one".
- PL011 or NS16550 UART. `kernel/src/drivers/pl011.rs` and `ns16550.rs`; the 16550 driver
  already parameterizes `reg-shift` and `reg-io-width` (built for the JH7110's DW-8250), which is
  exactly the shape Tegra's 8250-compatible UART needs.
- DTB boot. The device-tree front door (milestone 60) is how the kernel learns the machine;
  `kernel/src/smp.rs` reads `/psci` from it.
- PSCI for SMP. `smp.rs` starts secondaries with PSCI `CPU_ON` on the conduit the DTB names
  (`hvc` or `smc`, `arch/aarch64/mod.rs`) and explicitly does not speak `spin-table`. The Pi
  family's stock firmware default is spin-table (the 16a note records this), so a Pi is
  single-core for us until TF-A's upstream BL31 port is installed as the armstub.
- A PMU readable at EL1. Milestone 74's aarch64 half reads `PMCCNTR_EL0`; PMUv3 is architected
  on every core surveyed here, so this differentiates nothing below, but firmware must not inhibit
  it (a to-verify item).
- A reachable serial console (notes/target-hardware.md's third question), priced into the
  all-in cost.
- **RAM** is a non-constraint for the bench boot; anything at 1 GB or above clears it.

## The candidates

Prices and availability checked 2026-08-14.

Correction, 2026-09-24: upstream TF-A no longer has a Tegra210 port. It was removed in TF-A
commit `ab69640507e1` (2026-01-23, "deprecate tegra210 platform"), which cites NVIDIA's forum thread
"Upstream TF-A fails to boot on Tegra210"
(<https://forums.developer.nvidia.com/t/upstream-tf-a-fails-to-boot-on-tegra210/350094>). The TX1
rows below that say "TF-A BL31 (upstream tegra210 port)" describe a port that has since been
removed, so a TX1's PSCI is NVIDIA's own firmware or an old TF-A tag, and nobody has checked which
BL31 an L4T flash carries.

| board | CPU | RAM | GIC | UART | PSCI | sel4bench tier | price, availability |
|---|---|---|---|---|---|---|---|
| **Jetson TX1 dev kit** | 4x A57 @ 1.9 GHz | 4 GB | GIC-400 (v2) | 16550-compat @ `0x70006000` | yes, TF-A BL31 (upstream tegra210 port) | **published** | ~$80-105 used, eBay; EOL at NVIDIA |
| Jetson TX2 dev kit | 4x A57 + 2x Denver | 8 GB | v2 | 16550-compat | yes, TF-A | CI-run | ~$150-350 used; EOL |
| ODROID-C2 | 4x A53 | 2 GB | GIC-400 (v2) | Amlogic meson (neither of ours) | yes, BL31 | CI-run | discontinued (S905 EOL); used only, spotty |
| i.MX8MM EVK | 4x A53 | 2 GB | **GIC-500 (v3)** | i.MX UART (neither of ours) | yes, TF-A | CI-run | **$388-462 new** (Future, DigiKey); some 15-week lead times |
| Raspberry Pi 4B | 4x A72 | 4/8 GB | GIC-400 (v2) | PL011 | via TF-A armstub (upstream); stock default is spin-table | builds only (`no_hw_test`) | $55-75 new, in stock everywhere |
| Raspberry Pi 5 | 4x A76 | 4-16 GB | GIC-400 (v2) | PL011 (debug header) | TF-A rpi5 exists; stock is spin-table | builds only; Foundation has no hardware | $60-80 new |
| ODROID-C4 | 4x A55 | 4 GB | GIC-400 (v2) | Amlogic meson | yes, BL31 | sel4test hardware, **not** in bench matrix | ~$50-65 new, stock thinning (DRAM prices) |

Sources for the board facts: TX1 serial and 16550 compatibility
(<https://jetsonhacks.com/2015/12/01/serial-console-nvidia-jetson-tx1/>, J21 pins 8/9/10, `ttyS0`).
TF-A Tegra and Raspberry Pi 4 platform docs
(<https://trustedfirmware-a.readthedocs.io/en/latest/plat/nvidia-tegra.html>,
<https://trustedfirmware-a.readthedocs.io/en/latest/plat/rpi4.html>, the rpi4 port patches the DTB
to advertise PSCI and enters the kernel at EL2). seL4's per-board pages
(<https://docs.sel4.systems/Hardware/>). BCM2712's GIC-400
(<https://forums.raspberrypi.com/viewtopic.php?t=371974>), i.MX8MM's GICv3
(<https://community.arm.com/support-forums/f/architectures-and-processors-forum/54702/gicv3-interrupt-configuration-i-mx-8m-mini---arm-cortex-a53>),
Hardkernel's shop pages for C2/C4 status, and eBay listings for the used prices.

## The port cost, per candidate

What is genuinely new for nife on each board, given rule 1's board boundary and the
VisionFive 2 experience (a board directory, not a diff across the tree). Every board below shares
three items, the baseline rather than rows. The first is an EL2 to EL1 entry drop in `boot.s` (every
real bootloader here enters at EL2; QEMU's ELF path enters at EL1, so this code does not exist yet).
The others are a **board memory map** (DRAM base, MMIO windows) and the bench runbook work 16a
already modeled. The aarch64 `image_header.s` (Linux Image header) already exists, so U-Boot `booti`
and the Pi's `kernel8.img` load path are covered.

| board | UART work | GIC work | boot handoff | SMP | net new beyond the baseline |
|---|---|---|---|---|---|
| TX1 | none expected: `ns16550` with `reg-shift=2`, board clock for the divisor | none: GICv2 at a new base, driver takes addresses | U-Boot from SD (`fatload` + `go`/`booti`), stock on the dev kit | PSCI from BL31, `smc` | ~nothing but constants and the baseline |
| TX2 | same as TX1 | same | NVIDIA boot chain, more layers | PSCI | heterogeneous clusters to pin around |
| ODROID-C2/C4 | **new meson UART driver** (small, a few hundred lines) | none | U-Boot | PSCI | the UART driver |
| i.MX8MM EVK | **new i.MX UART driver** | **new GICv3 driver** (distributor + redistributors + system-register interface; the largest single item on this table) | U-Boot | PSCI | two drivers, one of them big |
| Pi 4 | none: PL011 (route it to GPIO 14/15, `dtoverlay=disable-bt`) | none | GPU firmware loads `kernel8.img` from FAT32; TF-A `bl31.bin` as armstub for PSCI | PSCI only with TF-A installed | ~nothing but config and the baseline |
| Pi 5 | none (PL011 debug header) | none | as Pi 4, newer chain | as Pi 4 | RP1 southbridge if IO beyond UART is ever wanted |

The honest reading: the Pi 4 and the TX1 are the two cheap ports, and they fail in opposite
directions. The Pi 4 is the cheapest port with the weakest seL4 story; the i.MX8MM EVK is the
strongest purchasable seL4 story with the most expensive port.

## The recommendation: no board is bought for the seL4 comparison

The Jetson TX1 (argon) is not bought (ruled 2026-12-09 UTC). The comparison runs on xenon instead,
so nife and seL4 share one machine under journey 8's controls (milestone 127 (the seL4 machine));
seL4's published TX1 figures (IPC call 413 cycles, reply 426) stay as an outside reference, labelled
as measured on different silicon. The reasons:

- krypton covers aarch64 silicon. nife's aarch64 bench machine is an Orange Pi 5 Plus (RK3588), so
  a TX1 would add a second aarch64 machine and no new architecture.
- Upstream TF-A removed its tegra210 port (2026-01), and the TX1's shipped firmware is unverified:
  whether it hands a non-Linux payload EL2, a device tree and PSCI is unread.
- The TX1 is ARMv8.0 and has no LSE atomics (nifeos/nife#4638), so the kernel would need an ARMv8.0
  atomics path for it alone.
- It is end of life, bought only on the used market.

The port-cost table above is kept as the survey's finding: every board shares the EL2 drop and the
board memory map, and the TX1 would have been the cheapest to port.

Runners-up, with reasons:

- **i.MX8MM EVK**: the only first-class bench platform purchasable new, and the GICv3 driver it
  forces is work the tree eventually wants anyway (every modern aarch64 SoC is v3). Stays the
  recorded alternative if an aarch64 board with seL4 hardware CI is ever wanted.
- **Raspberry Pi 4B**: the best board for every purpose *except this one*: cheapest, best
  documented, our exact driver set, and already notes/target-hardware.md's pick for the Pi-port
  milestone. Buy it when that milestone runs; it does not carry the seL4 comparison.
- **Jetson TX2**: everything the TX1 offers at a higher used price, plus heterogeneous
  Denver-and-A57 clusters that complicate a clean single-core comparison. Buys nothing here.
- **ODROID-C2**: CI-run and GICv2, but discontinued with spotty used supply, and the meson UART is
  a new driver. Dominated by the TX1 on every axis that matters here.
- **ODROID-C4**: purchasable and GICv2, Foundation sel4test hardware, but not in the bench matrix,
  so it shares the Pi 4's disqualification while still costing a UART driver.
- **Raspberry Pi 5**: seL4 platform support exists but the Foundation owns no hardware; weakest
  evidence tier of all while costing Pi-4-class work.

## BUGS

- The support tiers trust seL4's CI configuration as read on 2026-08-14. The results repo for the
  CI-run tier is private, so "CI-run" for TX2, ODROID-C2 and i.MX8MM is inferred from the workflow
  matrix rather than from seen numbers; only TX1's are public.
- None of these boards advances the aarch64 IOMMU story (BCM2711 has no SMMU, and Tegra's SMMU is
  NVIDIA's own design, not an SMMUv3), so milestone 16b's aarch64-on-silicon half remains ungated
  by any of them.
- This note recorded that the kernel drives GICv2 only, and said the i.MX8MM's disqualifier would
  weaken if that changed. It changed on 2026-09-19 (milestone 227), so the survey should be
  re-read before being cited: the i.MX8MM's GIC cost is now a proving run rather than a driver, and
  its UART driver is the item left.
