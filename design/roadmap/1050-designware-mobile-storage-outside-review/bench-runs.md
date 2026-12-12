# Bench runs

An appendix to [the milestone](../1050-designware-mobile-storage-outside-review.md). It holds what each board run of
`designware_mobile_storage` showed and what it could not show.

## radon, 2026-12-09 (UTC)

Three boots of nife's storage bench on radon (VisionFive 2, JH7110) with the crate at `v0.1.0-pre.8`
(`f3cf970a9ca9`), an eMMC module in slot 0, and a microSD card in slot 1 for two of them. The bench
record is [bench/radon-2026-12-09](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/README.md), and its storage
logs are [`r1-storage-bench-read-only.log`](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/r1-storage-bench-read-only.log),
[`r2-storage-bench-write.log`](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/r2-storage-bench-write.log) and
[`r3-storage-bench-no-card.log`](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/radon-2026-12-09/r3-storage-bench-no-card.log).

- The eMMC identified on all three boots: the recovery step reads blocks 0 to 8 from it twice, and
  they match.
- P1-1: on every boot on slot 0, and on both boots with a card on slot 1, a one-card-clock data
  timeout injected into an 8-block `CMD18` gives `DataTimeout`. The driver sends one `CMD12`, `CMD13` reads the transfer state, and
  blocks 0 to 8 read again match the read before the injection (`RECOVERED`).
- P1-2: eight single-sector and eight 8-sector writes on the microSD released `DAT0` within 3536 µs
  at the longest, 0.35% of the 1 s busy default (`WITHIN-DEFAULT`). The bench wrote the sectors back
  and read them intact.
- Reads: about 10.4 MB/s polled and 10.7 MB/s through the IDMAC, 4-bit at 24.75 MHz.

What the run could not show:

- An eMMC busy time. The busy step runs on the microSD slot only.
- P2-3. `CDETECT` reads `0x0` on both slots, with a card in slot 1 and without one. The register
  does not follow card presence on radon, so presence shows only as an answer, or `NoResponse`, to
  identification.
- The 50 MHz clock. The crate reports a 49.5 MHz card clock where the device tree asks 50 MHz.
  Nothing measured it with a scope.
- P2-4, the eMMC's bus width. The storage bench's read-only probe reads sector 0 before it prints
  what it identified. The module's sector 0 ends in `55 aa` and holds boot code text where an MBR
  keeps its partition entries, so the first partition starts at block 1948285285, past the card's
  end. The crate refuses that read with `OutOfRange`, correctly, and the probe returns, so the logs
  carry no `EXT_CSD` field and no capacity for the eMMC. The fix belongs to nife's storage bench:
  print the identification first, and read a partition start past the card's end as no partition
  table, [nifeos/nife#4799](https://github.com/nifeos/nife/pull/4799).
