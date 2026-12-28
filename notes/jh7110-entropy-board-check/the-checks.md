# The jh7110_entropy board check: the checks, the records and the lockup probe

An appendix of [the runbook](../jh7110-entropy-board-check.md).

## The checks

Each check names its register sequence and its rows; the criterion column of
`tools/jh7110_entropy_board_check/results-template.md` holds each row's bar. Every offset and bit
is a `jh7110_entropy` constant, so the run tests the crate's map. The offsets: `CTRL` `0x00`, `STAT` `0x04`,
`MODE` `0x08`, `SMODE` `0x0C`, `IE` `0x10`, `ISTAT` `0x14` (write-1-to-clear), `FEATURES` `0x1C`,
`RAND0..7` `0x20..0x3C`, `AUTO_RQSTS` `0x60`, `AUTO_AGE` `0x64` and `BCONF` `0x68`, from base
`0x1600_C000`. A poll gives up after one second of the `time` CSR and counts a timeout. A
`--force-lockup` build does not run checks 4 to 9. Ticks are
of `timebase_hertz` on the `begin` line, 4 MHz on this board.

### Check 0: the run itself (rows R1 to R11)

The payload enables STG clocks 15 and 16 and releases STG reset 3 at `0x1023_0000`, the plan
`jh7110_clock_and_reset::ENTROPY_BRING_UP` gives, printing each word before and after.

### Check 1: a reseed and a generation by polling (rows 1a to 1e)

Write `SEED_DONE` (bit 1) to `ISTAT`, `RESEED` (2) to `CTRL`, poll `ISTAT` for bit 1 and write it
back. Then twice: write `RAND_RDY` (bit 0) to `ISTAT` and `GENERATE` (1) to `CTRL`, hand each
`(STAT, ISTAT)` poll to `generation_outcome` until it answers anything but `NotReady`, and write
`RAND_RDY` back after a `Ready`. This is the driver path the later checks reuse.

### Check 2: STAT.SEEDED and LAST_RESEED after reset (rows 2a to 2i)

The first read of `STAT`, before any write to the block, gives `SEEDED` (bit 9) and `LAST_RESEED`
(bits 16 to 18), where the manual gives 7 as unseeded. The payload then asserts STG reset 3 for
10 microseconds, releases it and reads the same registers again (rows 2d to 2f and 2h). Row 2i
compares the two sets: if they differ, the first read was not the reset state. Row 2c follows this
cycle: it reads `LAST_RESEED` again after check 1's reseed.

### Check 3: the output width (rows 3a to 3i, and 7a)

The same first read gives `STAT.R256` (bit 3), `MODE`, `FEATURES` and `BCONF`. After check 2's reset cycle comes the crate's
bring-up: write 0 to `AUTO_AGE` and `AUTO_RQSTS`, write `0x1F` to `ISTAT` and read the residue (7a),
set bit 3 in `MODE`, write 0 to `IE`, and read `STAT` (3e). Row 3f reads which value of `BCONF`
bit 3 means 256 bits off the width the block reset to, which holds only if nothing wrote `MODE`
since reset. Rows 3h and 3i repeat 3a and 3f on the registers read after the cycle.

### Check 4: RAND_RDY and RAND_GENERATING together (rows 4a, 4b)

A snapshot reads `STAT`, `ISTAT`, `STAT`. It counts as `together` when both `STAT` reads show
`RAND_GENERATING` (bit 30) beside `RAND_RDY`, and as `together_loose` when one does. In 4a, 1000
trials acknowledge `RAND_RDY`, write `GENERATE` and snapshot until the generation ends. In 4b, 1000
trials write a second `GENERATE` over a latched `RAND_RDY` and snapshot until a generation starts
and ends, or 64 quiet snapshots pass; 4b also counts commands accepted and `RAND` words changed.

### Check 5: the width of LAST_RESEED (rows 5a to 5c)

The payload ORs every `STAT` read together and keeps each `LAST_RESEED` value it saw. A board can
show that bits 19 to 23 stayed clear; it cannot prove the field ends at bit 18.

### Check 6: how long a generation and a reseed take (rows 6a to 6e)

Around 1000 generations and 100 reseeds, read the time CSR, write the command, poll `ISTAT` alone
for `RAND_RDY` or `SEED_DONE`, and read the time CSR. Row 6e is one read's own cost.

### Check 7: the ISTAT residue and the alarm bits (rows 7a to 7c)

Write 1 to `AUTO_RQSTS`, run four generations and OR every `ISTAT` read, then write 0, clear and
read the residue. Write 1 to `AUTO_AGE`, poll `ISTAT` for bit 2 for two seconds, write 0, clear and
read the residue. A reseed follows, since an automatic one may have run.

### Check 8: LFSR_LOCKUP over a long run (rows 8a to 8c)

1,048,576 generations on the driver path, counting each outcome. On the first `Lockup` (`ISTAT`
bit 4) the payload reseeds without acknowledging bit 4 and reads `ISTAT`, then writes bit 4 back,
reads `ISTAT` again, and runs one more generation. A run with no lockup records "none seen", and
whether a reseed clears the bit stays open. Row 8c is the run's microseconds per generation. A `--force-lockup` build runs
[the lockup probe](#the-lockup-probe) instead.

### Check 9: a capture through a statistical suite (rows 9a to 9g)

40,960 generations on the driver path, each a checksummed line, 1.25 MiB in all. `results.py` keeps
the verified lines and runs the FIPS 140-2 battery over 20,000-bit blocks, where a good source fails
about one block in 1,250. It adds Shannon entropy, a chi-square over byte values, the mean byte, the
lag-1 serial correlation and a count of repeated generations. A pass says the capture shows no gross defect, not
that the source is unpredictable.

## The lockup probe

The probe in `src/lockup_probe.rs` tries to answer whether a reseed clears `LFSR_LOCKUP`. It
answers only when it can force the flag. It prints `lockup_verdict` with one of these results:

- `FORCED_RESEED_CLEARS` or `FORCED_RESEED_DOES_NOT_CLEAR`: a seed variant set the flag. A third
  forced attempt acknowledged it and then reseeded. `CLEARS` means the flag read clear after both
  the reseed and the next generation. `DOES_NOT_CLEAR` means it was set after either.
- `NOT_FORCED_AGAIN`: a seed variant set the flag, and the third attempt did not.
- `RESEED_TIMED_OUT` or `GENERATION_TIMED_OUT`: the third attempt's reseed or generation did not
  finish in one second.
- `NOT_FORCED_SEED_HONORED`: no variant set the flag, and the two zero-seed attempts gave the same
  first output word.
- `NOT_FORCED_SEED_UNCONFIRMED`: no variant set it, and those words differ or one is missing.
- `NOT_RUN reason=no_line`: the crate gives no reset line.

`variant` names the seed variant that set the flag. Whether a reseed alone clears it is
`lockup_after` on `lockup_recovery method=reseed_without_ack`.

## The records

Each line is `board-check: <record> *<crc32>`, a kind and its `key=value` tokens followed by zlib's
CRC-32 of them. `src/checks.rs` prints them and `results.py` reads them; `begin` carries `format=2`,
which a change to any record raises.
