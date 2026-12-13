# Done when, on a host, in CI and on hardware

An appendix to [the milestone](../1050-designware-mobile-storage-outside-review.md).

- Every P0 item has closed or carries a recorded decision from the list in the milestone.
- Every P1 item has closed. The storage bench confirms the recovery item (P1-1) and the deadline
  item (P1-2) on a VisionFive 2, and the measurements go in the `BUGS` section of the milestone or
  the README of the crate. Done: radon confirmed both on 2026-12-09 (UTC), as
  [the bench-runs appendix](bench-runs.md) records.
- `weekly` on `main` passes: the mutation shards complete, an exemption or a test covers each
  survivor, and the stranger run carries a date within the last 28 days.
- The git tag `v0.1.0-pre.1` exists on the first green commit after the P0 items, placed with the go of
  the architect, and the semver rule holds a pull request that breaks the API. Nothing goes to
  crates.io.
- The README states the trait contract and adds the dependency line; docs.rs and GitHub show the
  same front page.
- The P2 items sit as issues in the repository of the crate, or in a follow-on block here.

## What needs the board

The review ran none of these. Each is a line in the storage bench of the kernel, run on a VisionFive 2.
radon ran the bench on 2026-12-09 (UTC) with an eMMC module in slot 0, in three boots. Their console
logs are nife's [`bench/radon-2026-12-09/r1-storage-bench-read-only.log`](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/r1-storage-bench-read-only.log),
[`r2-storage-bench-write.log`](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/r2-storage-bench-write.log) and
[`r3-storage-bench-no-card.log`](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/r3-storage-bench-no-card.log), at nife commit `a90523e`. A microSD
card sat in slot 1 for R1 and R2 and not for R3.

- The IDMAC path on silicon: a multi-block read and write through a region, read back through the
  polled path. Done: nifeos/nife#3488 and #3695, on a microSD card.
- The eMMC socket: identification, the `EXT_CSD` read and the capacity, with an eMMC module fitted.
  Identification done: on all three boots the eMMC identified, and blocks 0 to 8 read twice from it
  match. The `EXT_CSD` read and the capacity are open, and the logs carry neither. The bench's
  read-only probe took the boot code in the module's sector 0 for a master boot record and stopped
  before printing what it identified (the bench README's section "The eMMC's read-only probe").
  [nifeos/nife#4799](https://github.com/nifeos/nife/pull/4799) moves that print ahead of the partition
  parsing. The first publish waits for a bench session that logs them
  ([partsfoundry/designware_mobile_storage#80](https://github.com/partsfoundry/designware_mobile_storage/issues/80)).
- Recovery (P1-1): a read interrupted by pulling the card or by an injected CRC error, then a
  successful command on the same card. Done: a one-card-clock data timeout injected into an 8-block
  `CMD18`, then `CMD12`, `CMD13` in the transfer state and a matching re-read, reads `RECOVERED` on
  slot 0 on all three boots and on slot 1 on the two with a card.
- Busy durations (P1-2) for a single-block and a multi-block write on both the microSD and the
  eMMC, logged against the deadline defaults. Done for the microSD (R2, 3536 µs at the longest).
  Open for the eMMC: the busy step runs on the microSD slot only.
- The polarity of `CDETECT`, and hot removal (P2-3). Open on a board that wires card detect. radon
  does not: `CDETECT` reads `0x0` on both slots with a card and without one, so it has no polarity,
  and hot removal there cannot rely on it. Hot removal was not tried.
- The 50 MHz card-interface clock assumption against the clock tree or a scope, and the 25 MHz card
  clock it yields. Open: the card clock ran at 49,500,000 Hz on both slots, where the tree asks
  50,000,000 Hz, and the transfer clock at 24,750,000 Hz. Nothing measured it with a scope.
- The `VERID` and `HCON` words of both controllers, logged, so the 2.40a FIFO offset and the
  interface fields of the IDMAC are facts rather than readings of the tree. Done: nifeos/nife#3488
  for the microSD controller, and both controllers on radon on 2026-12-09 (UTC), `VERID`
  `0x5342290a` and `HCON` `0x00c43cc1` on each.
- The scratch write (`MasterBootRecord::scratch_sector_range`) written and restored on the boot
  card. Done: nifeos/nife#3695.
