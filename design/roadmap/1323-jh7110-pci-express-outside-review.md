---
status: PARTIAL
raised: 2026-12-12
milestone_dependencies: 857, 163
decision_dependencies: 329
machine_requirements: none for the items; a VisionFive 2 for the board runs the review leaves open
specific_machine: none
needs_person: yes
---
# 1323. `jh7110_pci_express`: what an outside maintainer would fix before its first release

Raised by the outside review of step 11a of [the crate move](../../notes/crate-move.md) (run the
outside review), read-only on `partsfoundry/jh7110_pci_express` at `920c7c0`, where `check` and
`proofs` are green. The review changed nothing in the crate repository; later lanes built its
items, and [Finding status](#finding-status) says where each stands.

The crate has no review package. The baseline is nifeos/nife#4792 (jh7110_pci_express stands alone:
the fixes its move needs), [the crate's note](../../notes/jh7110-pci-express.md), and milestone
[163](0163-jh7110-pcie-root-complex.md) (the JH7110's PCIe root complex: a real driver for the PLDA
XpressRICH controller). The review reopens none of the limits they state. The `PERST#` pad bias
stays as reset leaves it, and the inbound entry's enable bit stays clear. The bridge forwards one bus,
with no interrupts and no regulator, at the stated window sizes.

Reuse: the template `partsfoundry/crate-workflows` at v18 (`c1720490bbfd`) and its nine workflows,
its `standalone.py`, Kani, and the crate's own harnesses and host tests. No new tool.

## Goal

A stranger can publish a crate that depends on `jh7110_pci_express`, because everything it depends
on is on crates.io. No device tree, however wrong, makes the crate drive a pin other than the reset
pin it names. The bridge and the root port forward the same ranges, and every refusal is an error
of the crate.

## What was checked, and how

- Clippy and `cargo doc` with `-D warnings` run clean, and the library builds for the RISC-V,
  Arm and x86 targets of milestone 1321 (`jh7110_audio_output`: what an outside maintainer would
  fix before its first release).
- 32 host tests and 1 doctest pass.
- Four Kani harnesses pass in 6.4 seconds at about 175 MB, and each falsification patch turns its
  own harness red at its own assertion.
- With `publish = false` removed, the template's `standalone.py` passes. `cargo publish --dry-run`
  fails (item 1).
- The full mutation run is red with 11 survivors: partsfoundry/jh7110_pci_express#2 (the full
  mutation run is red). Pull request partsfoundry/jh7110_pci_express#3 (list the first mutation
  run's equivalent survivors) exempts all 11 as equivalent, and the review agrees with its reasons.
- Probe tests reproduced the findings of items 2 and 3.
- `docs/stranger-test.md` reads `Last run: none`. That is step 12, so it is no finding here.

Not run: anything on a board. The README says port 1 has run on one board with one NVMe drive,
which the review did not check.

## Prior art

| where | shape | what a reader coming from it will miss here |
|---|---|---|
| `pci_types` 0.10.1 (472,537 downloads, 147,843 recent) | enumeration and configuration space | nothing: it does not bring up a host bridge |
| `pcie` 0.7.1 (62,369 downloads) | configuration space and capabilities | no host bring-up |
| `pci-driver` 0.1.4 (46,557 downloads) | user-space device drivers | no host bring-up |
| `axplat-riscv64-visionfive2` 0.1.4 (9,081 downloads) | a VisionFive 2 platform | no PCIe |
| `jh71xx-pac` 0.11.1 | an svd2rust access crate | no PCIe block |

The review found no PLDA, XpressRICH or JH7110 PCIe crate on crates.io. Outside it, the crate
already cites the OpenBSD, NetBSD and FreeBSD drivers and Microchip's PolarFire library. The
verdict: the only Rust crate that brings up this controller, with no unsafe code, proofs, and a
model in simulation. It is best in class by default once the checks of items 2 and 3 land.

## The items

Milestone 1321 sets [the form of an item](1321-jh7110-audio-output-outside-review.md#the-items),
its effort scale and its doors, and the items here keep them. The review raised no P0 item. Items 1 to 8 come before 0.1.0, and items 9 and 10 may
follow it.

1. The crate takes `pci_configuration_space` from git at revision `50485b72`, its tag
   `v0.1.0-pre.2`, and that crate is not on crates.io. `cargo publish --dry-run` fails with "no
   matching package named `pci_configuration_space`", and `standalone.py` does not catch it. The
   crate cannot publish before its dependency does, and milestone
   [1105](1105-pci-outside-review.md) (`pci`: what an outside maintainer would fix before it
   leaves) still reads PARTIAL. Fix: the first-publish appendix holds on that dependency. XS.
   Two-way.

2. `Port::reset_pin`, an `Option<u32>`, is never checked against the 64 system GPIO pins, neither
   in `drive_reset_pin` of `src/bring_up.rs` nor in `word_and_shift`. A probe with pin 70 writes
   offsets `0x84` and `0x44`, and `0x44` is the output word for pins 4 to 7. Pin `u32::MAX`
   overflows an addition in `src/bring_up.rs`, a panic in a debug build and a wrap in a release
   build. A tree with a wrong `reset-gpios` then drives another pin without a word. Fix: refuse a
   pin of 64 or more, with a variant of the crate's error or a pin type of its own. S. Two-way.

3. `outbound_window` in `src/bridge.rs` clears the low 12 bits of the processor address without a
   word, and does not require the address to align to the window's size. A probe placed a
   configuration window at `+0x800`, and the crate programmed it at the base below. Another
   accepted a memory window of 128 MiB at `0x3810_0000`, while `memory_base_and_limit` forwards
   `0x3810_0000` to `0x400f_ffff`. The bridge then maps one range while the root port forwards
   another, and accesses outside the overlap go nowhere. Fix: refuse an address not aligned to the
   size, restrictive first, and narrow the harness's claim that it keeps the granule. S. Two-way.

The other P1 items, 4 to 8, and the P2 items are in
[the appendix](1323-jh7110-pci-express-outside-review/before-the-release.md).

## Decisions

### Item 4: `configure` answers with a `Result`

Ruled 2026-12-13 (UTC): option A. partsfoundry/jh7110_pci_express#9 (return a `Result` from
`root_port::configure`) builds it: `configure` returns `Result<Forwarding, ConfigureError>`, and
`Configured` is gone. The names round of the same day settled the names, and
partsfoundry/jh7110_pci_express#10 (should `ConfigureError::WindowUnusable` carry the window
encoder's refusal) closed with it. The question as the review put it follows.

`root_port::configure` returns a `Configured` whose variants include three refusals: `Absent`,
`NotABridge` and `WindowUnusable`. The type has the shape of a success. A caller can match a
refusal as if it were one, and `?` cannot pass a refusal up. §329 (one error convention for the
library crates) asks in rule 1 for a refusal as a `Result` whose error is a type of the crate.

Recommendation: A, from the review, as §329 asks.

- A. `configure` returns a `Result` whose success holds what the root port forwards, and whose
  error names the three refusals. The review proposes the names `Forwarding` and
  `ConfigureError` for the names round.
- B. Keep the outcome enum, and state in its documentation which variants refuse.

Door: one-way at publish. The return type is the signature every caller matches on. Under A a
caller that wants the enum can still match on the error, and under B no `?` works.

Prior art: under §329, `pci` moved its refusals into an error type of its own in milestone 1105
(`pci`: what an outside maintainer would fix before it leaves). `jh7110_clock_and_reset` did the
same in milestone 1072 (`jh7110_clock_and_reset`: what an outside maintainer would fix before the
move). Example under A: a call on a port with no device answers
an error naming the absence, where today it answers `Configured::Absent` beside the successes.

Effort: M, with the rest of item 4 mechanical.

### Item 8: `#[non_exhaustive]`, public fields and the `Registers` trait

Ruled 2026-12-13 (UTC): option A. `Port`, `Window`, `Block` and `BroughtUp` carry no
`#[non_exhaustive]`, and `Registers` stays open: it is the trait a caller implements over its
own register access, so sealing it would leave a caller no way to drive the crate. A new field
or variant waits for 0.2.0. `BroughtUp` reports values read from the hardware, so its fields are
private with accessors, under the ruling that decoded structs get accessors (1211 D5, ruled
2026-12-07 UTC); partsfoundry/jh7110_pci_express#14 builds that. The same ruling keeps the crate
standalone, on the comparison in partsfoundry/jh7110_pci_express#12 (first publish of 0.1.0).

## Open decisions

None.

## Finding status

- Item 1 (P1), the git dependency: Waiting on the first publish of `pci_configuration_space`.
- Item 2 (P1), the reset pin unchecked: Done,
  [partsfoundry/jh7110_pci_express#8](https://github.com/partsfoundry/jh7110_pci_express/pull/8).
  `bring_up` refuses a `PERST#` pin not below `general_purpose_input_output::PINS` (64) with
  `BringUpError::ResetPinOutOfRange`, before its first write.
- Item 3 (P1), the window's alignment: Done,
  [partsfoundry/jh7110_pci_express#8](https://github.com/partsfoundry/jh7110_pci_express/pull/8).
  `outbound_window` refuses a processor address not aligned to the window's size with
  `bridge::Error::PhysicalAddressNotAligned`, and `bring_up` refuses such a window before its
  first write.
- Item 4 (P1), errors: Done,
  [partsfoundry/jh7110_pci_express#8](https://github.com/partsfoundry/jh7110_pci_express/pull/8)
  and [partsfoundry/jh7110_pci_express#9](https://github.com/partsfoundry/jh7110_pci_express/pull/9).
  The first renames `Failure` to `BringUpError` under §329 and gives `outbound_window` and
  `memory_base_and_limit` error types of the crate; the second builds the ruling under
  [Decisions](#decisions).
- Item 5 (P1), the prefetchable window: Done,
  [partsfoundry/jh7110_pci_express#8](https://github.com/partsfoundry/jh7110_pci_express/pull/8).
  `configure` writes the upper prefetch words at `0x28` and `0x2c`, so the window is closed in all
  64 bits, and the README and the crate root state the closed window as a limit.
- Item 6 (P1), the manifest's metadata: Done,
  [partsfoundry/jh7110_pci_express#8](https://github.com/partsfoundry/jh7110_pci_express/pull/8).
  The manifest carries `readme`, `keywords` and `categories`, `no-std::no-alloc` among them.
- Item 7 (P1), names: Done,
  [partsfoundry/jh7110_pci_express#14](https://github.com/partsfoundry/jh7110_pci_express/pull/14),
  under the standing naming rules. Every register offset ends `_REGISTER`, and
  `bridge::LEGACY_INTERRUPTS` is `bridge::LEGACY_INTERRUPTS_MASK`.
- Item 8 (P1), `#[non_exhaustive]`, public fields and a sealed `Registers`: Done, ruled A (see
  [Decisions](#decisions)); [partsfoundry/jh7110_pci_express#14](https://github.com/partsfoundry/jh7110_pci_express/pull/14)
  makes `BroughtUp`'s fields private.
- Item 9 (P2), types of another 0.x crate in signatures: Waiting on the 1.0 release.
- Item 10 (P2), the mutation exemptions: Done,
  [partsfoundry/jh7110_pci_express#3](https://github.com/partsfoundry/jh7110_pci_express/pull/3).
  partsfoundry/jh7110_pci_express#2 (the full mutation run is red) closed with it, and the full
  `mutation` run passed at `f6692b6` (run 49085152484) and at the tag `v0.1.0-pre.1`, `e25b9dd`
  (run 49088338257).

## Done when

- partsfoundry/jh7110_pci_express#3 has merged, and the next full `mutation` run is green.
- Items 2 to 8 close, or have a ruling, before 0.1.0.
- The publish holds until `pci_configuration_space` is on crates.io.

## BUGS

- No board run covers port 0, other drives and boards, the larger bridge and configuration windows
  of 16 MiB and 256 MiB, or the `PERST#` pad settings.
- No board run shows whether an unsupported request reads as all ones or raises a bus error.
- The crates.io figures are a point reading and will drift.

## Follow-on

- **Proposed.** The crate template's release check refuses a git dependency, which `standalone.py`
  lets through today (item 1):
  `design/roadmap/proposals/the-crate-template-refuses-a-git-dependency-at-release.md`.
- **Outstanding.** Board runs for the hardware rows of BUGS above, under milestone
  [163](0163-jh7110-pcie-root-complex.md).

## First publish

Each condition of [the publishing rule](../../notes/first-publish.md), met or open, with its source:
[the first-publish appendix](1323-jh7110-pci-express-outside-review/first-publish.md).

## Index row

An outside review of `jh7110_pci_express` before its first tag, with no P0 item. Eight P1 items
follow. A dependency not on crates.io holds the publish, and a reset pin and a window alignment go
unchecked. The rest cover the error convention, a closed prefetchable window, metadata and names,
with two design forks for the architect, both ruled A on 2026-12-13 (UTC): whether `configure`
answers with a `Result`, and whether the public types take `#[non_exhaustive]`. Two P2 items
complete it.
