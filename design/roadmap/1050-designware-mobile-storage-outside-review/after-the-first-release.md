# P2: after the first release

An appendix to [the milestone](../1050-designware-mobile-storage-outside-review.md).

## P2-1. No fuzz target

Status: Done: [partsfoundry/designware_mobile_storage#10](https://github.com/partsfoundry/designware_mobile_storage/pull/10) (partition parser, card identification and read); [partsfoundry/designware_mobile_storage#19](https://github.com/partsfoundry/designware_mobile_storage/pull/19) added `Slot::from_node`, which left with the `jh7110` module in [partsfoundry/designware_mobile_storage#31](https://github.com/partsfoundry/designware_mobile_storage/pull/31). The partition target leaves with that module in [partsfoundry/designware_mobile_storage#33](https://github.com/partsfoundry/designware_mobile_storage/pull/33).

There is no `fuzz/` directory, and `fuzz.yml` opts out
(`public-crash-inputs: false`). The crate has no `unsafe` (verified by search), so it qualifies for
the public weekly fuzz. Candidates: `MasterBootRecord::parse`,
`CardSpecificData::from_sd_register`, `CardIdentification::from_sd_register`, `Slot::from_node`,
and a byte-driven `RegisterWindowAndClock` that runs `sd::identify` and one `read_blocks`. Long
random runs complement the bounded Kani totality harnesses. Two-way. M.

## P2-2. The simulator is not available to users

Status: Done: the `simulator` feature, [partsfoundry/designware_mobile_storage#12](https://github.com/partsfoundry/designware_mobile_storage/pull/12).

The crate doc in `src/lib.rs` tells readers that
the tests run every sequence against `simulator`, which is `#[cfg(test)]`. A kernel that integrates
this crate cannot run its own tests against the same fake. Recommended: a `simulator` feature that
exports it, as `embedded-hal-mock` does for `embedded-hal`. Two-way (additive). M.

## P2-3. The crate reads card presence once

Status: Done in code: `HostController::is_card_present`, [partsfoundry/designware_mobile_storage#5](https://github.com/partsfoundry/designware_mobile_storage/pull/5). Bench: radon does not wire card detect, since `CDETECT` reads `0x0` with a card and without one; polarity and hot removal stay untested on a board that wires it ([the bench-runs appendix](bench-runs.md)).

`HostController::new` samples `Identity.card_detect`, and no
method reads `CDETECT` later. A removed card surfaces as `NoResponse`, which the BUGS section of the
README says. Recommended: an `is_card_present` method, provisional, and the BUGS line kept until a bench
run tests hot removal. Two-way. S. The board confirms the polarity of the detect line.

## P2-4. An eMMC runs 1-bit at 25 MHz

Status: Done in code: `sd::switch_multimedia_card_bus_width` and `sd::switch_multimedia_card_to_high_speed`, [partsfoundry/designware_mobile_storage#11](https://github.com/partsfoundry/designware_mobile_storage/pull/11), called only by a caller that asks. Bench: radon's eMMC identified on 2026-12-09 (UTC), but the storage bench stopped before its bus width ([the bench-runs appendix](bench-runs.md)).

The BUGS sections say so; `SWITCH` is public and unused.
Recommended, in order: `EXT_CSD` byte 183 to 4 or 8 bits, then high-speed timing. Two-way. M. Needs
a board run that reaches the eMMC's bus width.

## P2-5. `reset` leaves the registers of the IDMAC alone

Status: Done: [partsfoundry/designware_mobile_storage#5](https://github.com/partsfoundry/designware_mobile_storage/pull/5); the 64-bit status offset fixed in [partsfoundry/designware_mobile_storage#19](https://github.com/partsfoundry/designware_mobile_storage/pull/19).

`HostController::reset` clears the DMA
enables in `CONTROL_REGISTER`. It never writes the software reset of `BUS_MODE_REGISTER` or clears
`IDSTS`, although firmware hands the controller over with the IDMAC selected. A test in
`src/internal_direct_memory_access.rs` models that handover. Linux resets the IDMAC at probe.
Recommended: the software reset and status clear in `reset`, behind the same deadline. Verified in
the source. Two-way. S. The board shows whether it matters.

## P2-6. Repository facts gone stale

Status: Done: [partsfoundry/designware_mobile_storage#4](https://github.com/partsfoundry/designware_mobile_storage/pull/4) (manifest comment, `CODEOWNERS`, description, topics, five keywords).

The comment beside `publish = false` in `Cargo.toml` explains
it by a path that exists in no repository a stranger can see. `CODEOWNERS` says the
`crate-maintainers` team may not exist, and it does (verified through the API). The GitHub
description is the boilerplate of the template, and the topics lack `sd`, `emmc` and `riscv`. The
manifest uses three of the five keywords crates.io allows. Recommended: fix each. Two-way. S.

## P2-7. User-facing text says "queue" for the FIFO

Status: Done: the display string says FIFO, [partsfoundry/designware_mobile_storage#3](https://github.com/partsfoundry/designware_mobile_storage/pull/3).

`Error::QueueWidth` displays as "unsupported
queue width field". The identifier follows the ruling; the display string is prose and may say
FIFO once expanded. Two-way. S.
