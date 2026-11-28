---
status: NOT-STARTED
raised: 2026-11-28
milestone_dependencies: 494
decision_dependencies: none
machine_requirements: x86_64 PC with an Intel I219 and a wired network
specific_machine: xenon (part 1 runs its own I219-LM at the speeds it has not run)
needs_person: yes
---
# 1182. A second I219 configuration runs on silicon

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1181-1182-e1000e-interrupts-and-speeds`.)*

Ruled 2026-11-28 (UTC): this milestone is raised and promoted, ready to launch.

What drives it: `partsfoundry/e1000e` claims more than it has run. Everything the crate does at 10
and 100 Mbit/s, and everything it does on any I219 but one, is checked only against its own
simulator, which is the crate's reading of FreeBSD. What it saves: the first stranger whose switch
port or I219 differs from xenon's meeting that untested code with no log to compare against.

Reuse: the bench boot and runbook milestone 494 (a driver for the network card a PC actually has)
built, `cargo xtask network-bench` and [the I219 cabled run](../../notes/e1000e/the-i219-cabled-run.md).
The PHY's advertisement registers are already named in the crate
(`src/platform_controller_hub/physical_layer_device.rs`). No outside code is needed.

## What has run on silicon

One configuration: xenon's I219-LM, `8086:15e3`, PHY id `0x015400a0`, at 1000 Mbit/s full duplex.
The three passes, the link-up half and the data path all ran there on 2026-11-28 (UTC)
(milestone 494's exit criterion 2, and nifeos/nife#4168's
[console](https://github.com/nifeos/nife/pull/4168#issuecomment-7243420929)).
partsfoundry/e1000e#46 narrows the crate's `BUGS` to say exactly that.

What has not run:

- The link-up half's 10 and 100 Mbit/s branches, which FreeBSD's
  `e1000_check_for_copper_link_ich8lan` takes by speed (the PLL clock gate, the 10 Mbit/s half
  duplex inter-packet gap). Milestone 804 (the I219 reconfigures its PHY when link comes up) lists them.
- Any other I219 part: another device id, or another PCH generation.

## Part 1: xenon at 100 and 10 Mbit/s

`setup_copper_link` in `src/platform_controller_hub/sequence.rs` advertises every speed and
restarts autonegotiation. Part 1 adds a choice of what to advertise, so the bench boot can offer
the link partner 100 Mbit/s only, then 10 Mbit/s only.

- Advertise, do not force. A PHY forced to a speed with autonegotiation off meets a switch that
  still negotiates, and the switch then falls back to half duplex: a duplex mismatch that loses
  frames for a reason this milestone is not testing. Advertising only the speed under test keeps
  autonegotiation, and the partner settles on it. Forcing is recorded as refused, not built.
- The crate gains the choice as a parameter of the copper link setup (its name ships
  provisional). 1000BASE-T control is written with both gigabit bits clear for 10 and 100, and the
  autonegotiation advertisement register with only the bits of the speed under test.
- nife's bench build takes the speed at build time, as `NIFE_NETWORK_BENCH_PEER` is taken. A
  booted system keeps advertising every speed.
- No NVM write, ever. The crate reads the NVM and holds no path that writes it, and this change
  adds none. Advertisement lives in PHY registers, which a reset restores, so a boot that goes
  wrong is undone by the next boot.
- 10 Mbit/s if the hardware allows it. The I219 supports it; whether the switch xenon is cabled to
  links at 10 is unknown. If it does not, the log of that attempt is committed and the block says
  so.

Part 1 needs nothing part 2 needs.

## Part 2: a second I219 part

A run on an I219 with a device id other than `0x15e3` or on another PCH generation, cabled, with
the same bench boot.

Start condition: a machine with such a part. nife has none. The second part should be one
`is_supported_device` claims, so the run tests the crate as it is. A later generation the crate
refuses needs workarounds the crate does not carry, which is a milestone of its own.

## The work, in order

1. The advertisement choice in `partsfoundry/e1000e`, with a host test against the simulator for
   each speed, merged there and pinned by nife.
2. The bench build's speed setting in nife.
3. On xenon: a bench boot at 100 Mbit/s, then one at 10 Mbit/s, each through the cabled-run
   runbook.
4. When a second I219 part is at hand: the same bench boot at its full speed.

## Done when

1. Part 1. On xenon, the boot's link check reports `Up` at 100 Mbit/s, and the bench takes a lease
   and finishes its transfer with `0 CRC errors, 0 missed`. The same at 10 Mbit/s, or the log of
   the attempt and the reason it did not link.
2. Part 2. The same at that part's full speed, with its PCI survey line naming the device id.
3. Each console log is committed unedited to nife's `bench/`, with its SHA-256 in that directory's
   README.
4. The crate's `BUGS` (its README and `src/platform_controller_hub/mod.rs`) name each configuration
   that has run, and stop calling those simulator-only.

When part 1 is met and part 2 is not, the status is PARTIAL with part 2 outstanding.

## Follow-on

- **Refused.** Forcing a speed with autonegotiation off: it tests a duplex mismatch, not the
  driver.

## BUGS

- Whether xenon's switch links at 10 Mbit/s is unknown until part 1 tries it.

## Index row

Only one I219 configuration has run on silicon: xenon's I219-LM at 1000 Mbit/s full duplex. This
runs xenon at 100 and 10 Mbit/s by advertising only that speed, never writing the NVM, and then a
second I219 part once a machine with one exists.
