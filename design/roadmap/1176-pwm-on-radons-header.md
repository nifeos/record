---
status: NOT-STARTED
raised: 2026-11-28
milestone_dependencies: 1173
decision_dependencies: none
machine_requirements: a VisionFive 2 with a jumper from header pin 32 to pin 31
specific_machine: radon (the only JH7110 board this project has)
needs_person: yes
---
# 1176. PWM on radon's header: one channel, measured

*(The number, the title and the slug are provisional.)*

Raised 2026-11-28 (UTC) by lane `lane/radon-unexercised-hardware`. Milestone 1166 (an eMMC module in
radon's socket) says why.

## What is unexercised

The JH7110's eight PWM channels. nife has no PWM driver, and the header's two PWM pins have never
carried a waveform. The PWMDAC is a separate audio block and belongs to milestone 1172 (audio on
radon).

## The hardware, from primary sources

- The StarFive JH7110 datasheet (v1.63, JH7110-DSEN-001), section 2.9.10: eight PWM interfaces,
  each a 32-bit counter with single-run and continuous modes, PWM mode, high and low reference and
  capture registers, and an interrupt.
- FreeBSD's copy of the device-tree sources (`sys/contrib/device-tree/src/riscv/starfive`,
  freebsd-src `f5f924ebd309`): `jh7110.dtsi` has one node, `pwm@120d0000`, which serves all eight
  channels, compatible `starfive,jh7110-pwm` and `opencores,pwm-v1`. Its clock is
  `JH7110_SYSCLK_PWM_APB`, its reset `JH7110_SYSRST_PWM_APB`, and it has three PWM cells.
  `jh7110-common.dtsi` puts channel 0 on GPIO 46 and channel 1 on GPIO 59, header pins 32 and 33 in
  the VisionFive 2 datasheet's table 5-1.
- Linux, as a cross-check: at `torvalds/linux` `cbbddb6b08cc` `drivers/pwm` has no driver that
  matches either compatible string; only the binding exists. StarFive's vendor tree
  (`starfive-tech/linux` at `6d6aee034b81`) has one node, `ptc: pwm@120d0000`, compatible
  `starfive,jh7110-pwm`, and its own driver.

## What it needs

- A PWM crate for the counter: period, duty, enable and the output enable, from OpenCores' PTC
  specification and the datasheet, with StarFive's vendor driver as a cross-check on the register
  names.
- The PWM clock and reset, and the two pins through milestone 1173 (general-purpose I/O on radon's
  40-pin header).
- A person, to fit one jumper from pin 32 (PWM channel 0) to pin 31 (GPIO 39) with the board
  powered off.

## Done when

On radon, PWM channel 0 drives pin 32 at 1 kHz with a 25 percent duty cycle. A program reads the
waveform back on GPIO 39 through edge interrupts and timestamps each edge with the timer. The
measured period lies within 1 percent of 1 millisecond and the high time within 1 percent of 250
microseconds, over ten thousand periods. The same check then runs at 75 percent. The log goes under
nife's `bench/radon-<date>/`.

## Prior art

- No BSD drives this block: no file under `sys/` in OpenBSD (openbsd/src `67bfa48`), NetBSD
  (NetBSD/src `9a62250b4c30`) or FreeBSD (freebsd-src `f5f924ebd309`) is named for an OpenCores PTC
  or a StarFive PWM block. Code search finds no `opencores,pwm` driver in OpenBSD or FreeBSD.
- The device tree names the block's IP: `starfive,jh7110-pwm` with `opencores,pwm-v1`, whose binding
  calls it the OpenCores PTC core. OpenCores' PTC specification and the datasheet's section 2.9.10
  are the documents.
- Linux, as a cross-check only: no mainline driver at `cbbddb6b08cc`. StarFive's vendor kernel
  drives the block as `starfive,jh7110-pwm` and serves the `pwm` class in sysfs.
- Where nife differs: a program holds one channel and its pin by grant, and the block measures
  its output rather than trusting the register writes.

Reuse: milestone 1173's pin crate and its edge interrupt. A search of the roadmap for `PWM` found
the PWMDAC only in this lane's milestone 1172.

## Index row

The JH7110's PWM channels have never carried a waveform under nife. A small crate drives channel
0 on the header, and a jumper back to a GPIO measures its period and duty cycle within 1 percent.
