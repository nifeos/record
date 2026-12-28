# The jh7110_entropy board check: a runbook for an agent session

*Name: provisional, minted by lane lane/jh7110-entropy-board-check. The bench session that item 4 of
milestone 1049 (`jh7110_entropy` is ready to publish) asks for, written so that an agent session
on the maintainer's own machine can drive it from this page alone.*

## The prompt to start the session

Paste this into a Claude session started in a checkout of nife on `main`, on the machine that has
the VisionFive 2's serial adapter and shares its local network:

> You are running the `jh7110_entropy` board check on a VisionFive 2. Read
> `notes/jh7110-entropy-board-check.md` in this checkout and follow it step by step, from "Before
> anything else" to "Record the result". Read the off-tree bench README it names before you touch
> anything, and never switch an outlet or unplug a USB hub: ask me for every power cycle and for
> anything physical. Ask before you open the serial port, start the network boot server or write
> any card. Do not claim a check that did not run. Stop and tell me at every stop condition the
> page lists, and finish by showing me the filled results table and the checker's verdict.

## What this decides, and what it does not

The crate `partsfoundry/jh7110_entropy` holds the JH7110 TRNG's register map and the function that
decides whether a generation succeeded. Its README records which commit has run on a board.
This session runs a commit on one: a small bare-metal payload, built against one commit of the
crate, performs the register sequences below and prints one checksummed line per result, and a
script on the host judges the log. One boot runs every check, in about fifteen minutes. A `--force-lockup` build is the exception:
it runs checks 0 to 3 and the lockup probe.

A row of the results table is PASS or FAIL against a criterion, or RECORDED where the board answers
a question, such as what the block resets to. The statistics in check 9 are a measurement of one capture, never
a proof that the output is random.

The payload is `tools/jh7110_entropy_board_check/`, and the checker is its `results.py`. Neither
uses the kernel, which pins an older commit of the crate than the one the release will tag.

## Before anything else

1. **Read the off-tree bench instructions** for the board, as
   [the bench runbook](bench-runbook.md#before-touching-any-machine) says, and follow their
   warnings over anything here.
2. **The rules for the whole session.**
   - Never switch any outlet, the board's included, and never unplug or power-cycle a USB hub.
     Every power cycle is the person's: ask in one sentence and wait.
   - Ask before opening the serial port, before starting `script/board-netboot`, and before any
     write to a card or a stick. Building on the host and reading a log need no ask.
   - Anything physical (a cable, a DIP switch, a card, typing at the U-Boot prompt) is the
     person's. Say what you need and wait; do not infer the state of the desk.
   - `script/board-console` sends nothing in this session. It is not a keyboard
     ([notes/board-console.md](board-console.md), "Writing to a board").
   - Do not end your turn while the board runs. Poll the log in calls of up to ten minutes.
   - A check that did not run is UNRUN in your report, never PASS.

## Preconditions

What must be true before step 1, and how to confirm each:

| what | how to confirm | if not |
|---|---|---|
| The board's serial console is attached: UART0 on the 40-pin header (pin 6 ground, 8 transmit, 10 receive), 3.3 V, 115200 8N1 | the lab README names the adapter's device; `ls /dev/cu.usb*` on macOS, `/dev/ttyUSB*` or `/dev/ttyACM*` on Linux, shows it | stop and ask |
| No other process holds that port | `lsof <device>` prints nothing | ask the person which session holds it; do not kill it unasked |
| The board's boot-mode switches select QSPI, and its microSD card carries the network-first boot script `script/board-image --tftp` writes | the person confirms; a boot prints `nife: tftp server is <address>` | ask the person; writing a new card is a media write and needs their go |
| The board and this machine share a local network, and the address the card's script asks for is this machine's | compare the `tftp server is` line with this machine's addresses (`script/board-netboot` prints its candidates) | the person types the fallback in step 5, or the card is rewritten with their go |
| UDP port 69 is free here | `lsof -i UDP:69` prints nothing | stop the other server only if the person says it is theirs to stop |
| The toolchain from `script/setup` (the pinned nightly, `rust-src`, `llvm-tools`, the `riscv64imac-unknown-none-elf` target) and `python3` | `rustc --version` in the checkout prints the pinned nightly | run `script/setup` |
| `qemu-system-riscv64`, for step 3 only | `qemu-system-riscv64 --version` | skip step 3 and say so |

## The steps

### Step 1: choose the crate commit under test

The commit under test is the one the release will tag: the tip of the crate's `main` once every pull
request that changes what the checks exercise has merged.

```
gh pr list -R partsfoundry/jh7110_entropy --state open
gh api repos/partsfoundry/jh7110_entropy/commits/main --jq .sha
```

If an open pull request changes `src/`, stop and ask whether to wait for it. Otherwise record the
40-digit commit; it is row R1. The payload's `Cargo.toml` pins a release tag, its `Cargo.lock`
records that tag's commit, and `--crate-commit` overrides it for one build. The commit that last ran
on a board is under [What has run, and what has not](#what-has-run-and-what-has-not).

### Step 2: build the payload

```
tools/jh7110_entropy_board_check/build.sh --crate-commit <commit>
```

It must exit 0 and print four lines: the crate commit, the long run's length, the payload's
SHA-256 and the `script/board-netboot` command. It stages `target/jh7110-entropy-board-check/serve/`, which holds
the payload as `nife-vf2.img` and a small placeholder as `nife-initial-ramdisk.img`: the card's
boot script asks for those two names and falls back to the card unless both transfers succeed. A
build error that names a missing constant means the crate renamed something this page uses; stop
and report it.

Two provisional flags change what the payload does. `--self-reset` (feature `self_reset`) makes
the watchdog reset the board after the run or a hang. `--force-lockup` (feature `force_lockup`)
replaces checks 4 to 9 with the lockup probe.

### Step 3: rehearse under QEMU

```
tools/jh7110_entropy_board_check/build.sh --crate-commit <commit> --model --rehearse
```

This builds the same payload with the register window replaced by a software model and runs it
under QEMU `virt`. It must end `results.py: PASS, 0 problem(s)`. It shows that the payload boots and prints
and that its log parses. It says nothing about the silicon, and `check` refuses a model log as a
board result. Record its last line in your report.

### Step 4: serve, then watch

With the person's go for both, start the server and the console, each with `nohup ... &` so that
they outlive one tool call. Write the log under `target/` in this checkout: it holds this machine's
addresses and stays local (step 8).

```
nohup script/board-netboot --root target/jh7110-entropy-board-check/serve \
    > target/jh7110-entropy-board-check/netboot.log 2>&1 &
nohup script/board-console --port <device> --until none --for 30m --quiet-after 0 \
    --log target/jh7110-entropy-board-check/board.log \
    > target/jh7110-entropy-board-check/console.log 2>&1 &
```

An empty `board.log` at this point is what you want: the board is off or halted.

### Step 5: ask for a cold power cycle

Ask: "Please power-cycle the VisionFive 2 now, from off." A cold start matters: checks 2 and 3 read
the block as it leaves reset, so a board that ran anything since power-on gives the wrong answer.
Record in row R4 how the board came up (for example "cold power-on by the person").

If the card's script cannot reach this machine, `board.log` shows `nife: payload came from card`
and the board boots whatever kernel the card holds. Ask the person to power-cycle again and, when
U-Boot's countdown appears, interrupt it and type:

```
setenv autoload no
dhcp
setenv serverip <this machine's address>
tftpboot ${kernel_addr_r} nife-vf2.img
booti ${kernel_addr_r} - ${fdtcontroladdr}
```

The payload reads no archive and needs no `fdt move`. Row R3 is then `prompt`.

### Step 6: read the first minute

In this order, with `LC_ALL=C grep -a 'board-check' target/jh7110-entropy-board-check/board.log`:

1. `nife: payload came from net` (or the typed fallback). Row R3.
2. `board-check: begin ... model=0 crate_commit=<the commit from step 1> ...`. A different commit
   means a stale payload: stop.
3. `board-check: window trng=0x1600c000 ... from_tree=1`. The vendor tree marks the node disabled,
   because U-Boot has no driver for it, so `status_okay=0` is normal.
4. Three `clock_step` lines, the last with `released=1`.
5. `reset_state`, `bring_up`, `first_reseed done=1`, and two `generation ... outcome=ready` lines.

Stop on any of these, report the last 50 lines of the log, and leave the console running:

| you see | it means |
|---|---|
| no `board-check:` line within two minutes of power | the payload did not run: check `netboot.log` for the two transfers and the console log for `Bad Linux RISCV Image magic` |
| `refused reason=no_trng_node` | the board's tree names neither TRNG compatible; capture the tree at the prompt with `fdt addr ${fdtcontroladdr}` then `fdt list /soc` (the person types) |
| a `clock_step` with `released=0` or `refused=1` | the reset never read as released; nothing after it is meaningful |
| `reset_state stat=0x00000000 ... features=0x00000000 bconf=0x00000000` | the window reads as nothing: a gated clock, a reset still asserted, or a base that is not the TRNG |
| `fault scause=...` | an exception; the line gives the cause, the instruction address and the faulting address |
| `first_reseed done=0`, or a generation outcome other than `ready` | the block did not answer; finish the run, since later checks still record what it does |

A `--self-reset` build prints `board-check: watchdog armed=<0|1> source=<tree|fallback|none>`
before `begin`. With `armed=0 source=none`, the board parks at the end.

With `--self-reset`, also stop the server and the console at any stop condition above. The
exception is `first_reseed done=0` or a generation outcome other than `ready`. There stop only the
server, and leave the console running until `board-check: end`.

### Step 7: wait for the end

The run prints `long_run_progress` every 131,072 generations and then about six minutes of
`capture` lines at 115200 baud. It is over at `board-check: end complete=1`. Poll for that line in
calls of up to ten minutes, then stop the console and the server (`kill` the two processes you
started). A `--force-lockup` build has no long run or capture, and it ends after
`lockup_verdict`.

Without `--self-reset`, the board then sits parked; it needs a power cycle before anything else
boots, which is the person's. With it, the watchdog resets the board 2 s after the end record, a
refusal or fault included. On a hang it resets 300 s after the last record. The board then boots
its next image when a netboot server answers. That reset is not a power cycle, so the as-found rows
(2a, 2b, 2g, 3a to 3d and 3f) still need a run after power-on. The rows read after the reset cycle
do not.

With `--self-reset`, stop the server and the console as soon as `board-check: end` appears. Also
stop both at a second `board-check: begin`, which means the watchdog reset a hung run.

### Step 8: judge the log

The board can boot the payload again before the server stops. So with `--self-reset`, first cut
the log, and give `run.log` to `summarize` in place of `board.log`:

```
LC_ALL=C awk '/board-check: begin /{if(n++)exit} {print} /board-check: end complete=/{exit}' \
    target/jh7110-entropy-board-check/board.log > target/jh7110-entropy-board-check/run.log
```

The cut changes nothing in a log that holds one run of a build without the flag.

```
python3 -I tools/jh7110_entropy_board_check/results.py summarize \
    target/jh7110-entropy-board-check/board.log \
    --capture target/jh7110-entropy-board-check/capture.bin \
    > target/jh7110-entropy-board-check/results.md
python3 -I tools/jh7110_entropy_board_check/results.py fill \
    target/jh7110-entropy-board-check/results.md R4 "cold power-on by the person"
python3 -I tools/jh7110_entropy_board_check/results.py fill \
    target/jh7110-entropy-board-check/results.md 9g "not run"
python3 -I tools/jh7110_entropy_board_check/results.py check \
    target/jh7110-entropy-board-check/results.md
```

`summarize` fills every row it can from the records whose checksums match, takes the last run in the
log, and writes the capture's bytes. `check` recomputes every verdict from the table's values and
exits 1 when a row fails, is blank, or carries a verdict its values do not support. If this machine
has an outside suite (`ent`, or `dieharder -a -g 201 -f capture.bin`), run it on `capture.bin` and put
its name and one-line summary in row 9g instead of "not run".

For a `--force-lockup` log, `check` reports exactly rows 4a, 4b, 5a to 5c, 6a to 6e, 7b, 7c,
8a to 8c and 9a to 9f as not filled, after R4 and 9g are filled. It exits 1. Any other problem is
real. Judge the probe by hand from
[`lockup_verdict`](jh7110-entropy-board-check/the-checks.md#the-lockup-probe).

### Step 9: record the result

- Show the person the filled table and the checker's last line. Report each FAIL row with its
  value, and each RECORDED row of checks 2 to 8 as the answer it gives.
- The raw `board.log` stays on this machine, or goes in the lab checkout: U-Boot prints this
  machine's address and the board's network identity into it. A public record carries the filled
  table, the checker's output, the crate commit and the SHA-256 of `board.log` and `capture.bin`,
  and no address.
- The results then go to two places, each in its own pull request. One is the crate's README
  "Hardware evidence" section, stating facts about the commit that ran and naming no other project.
  The other is milestone 1049 (`jh7110_entropy` is ready to publish)'s block here. Hand both to the
  maintainer rather than opening them unasked.

## The checks

[The checks, the records and the lockup probe](jh7110-entropy-board-check/the-checks.md) give each
check's register sequence and rows, and the record format.

## What has run, and what has not

Run on a host: the payload builds for `riscv64imac-unknown-none-elf` against the commit
`Cargo.lock` records, and passes `cargo clippy` with warnings denied. The model build runs the whole
sequence under QEMU `virt`, and its log summarizes and checks to PASS. `results.py --selftest`, in
`script/lint`, drives `summarize`, `fill` and `check` over synthetic logs (a damaged line, a model
run, a zero capture, a short one) and holds `results-template.md` to the code.

Run on a VisionFive 2 twice, on 2026-11-09 and 2026-11-10 (UTC), against crate commit `ee0bde8`; every
check ran (`nifeos/nife:bench/radon-2026-11-09/README-1049.md`,
`nifeos/nife:bench/radon-2026-11-10/README-1049.md`).

On 2026-12-27 (UTC) a VisionFive 2 ran crate `v0.3.0-pre.4` from an unmerged nife build, which
[milestone 1049 (`jh7110_entropy` is ready to publish)](../design/roadmap/1049-jh7110-entropy-release-review.md)
records. One forced-lockup attempt there ended `NOT_FORCED_SEED_UNCONFIRMED`. No board run of a
`--self-reset` build is recorded. The `--force-lockup` build as merged has no recorded run. The
crate's `main` has `src/` changes after `v0.3.0-pre.4` that have not run.

## BUGS

- The model in `src/model.rs` is this tree's guess wherever the sources are silent, so a passing
  rehearsal says the plumbing works and nothing about the block.
- Check 3f assumes nothing wrote `MODE` between reset and the payload. A firmware that ever gains a
  TRNG driver makes the reading wrong without saying so.
- Firmware may emulate the time CSR on this board, so one read can cost more than a tick; row 6e
  records the cost, and every timing includes it.
- Without `--self-reset` the payload parks at the end, and only a person's power cycle frees the
  board. With it, the reset is not a power-on.
- A `--force-lockup` table fails `check` on checks 4 to 9, so a person judges the probe
  from `lockup_verdict`.
- `results.py` reads only the last run in a log, so a log of two boots keeps the second.
- A card written before 2026-11-10 asks for `nife-initrd.img`, so its first boot silently falls back to
  the card; rewrite it with `script/board-image --tftp`.
