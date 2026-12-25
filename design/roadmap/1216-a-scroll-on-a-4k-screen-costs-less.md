---
status: NOT-STARTED
raised: 2026-12-02
milestone_dependencies: none
decision_dependencies: none
machine_requirements: an x86_64 PC with a 3840x2160 monitor on the firmware framebuffer, and its serial console
specific_machine: xenon (the one machine where a 4K scroll has been timed)
needs_person: yes
---
# 1216. A scroll on a 4K screen costs less

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1216-a-scroll-on-a-4k-screen-costs-less`.)*

Reuse: the scroll-as-movement damage and the batcher of milestone 624 (the x86_64 paint path stops
repainting the world), which is BUILT. Its follow-on is the QEMU swish leg's time, not a monitor's.

## Goal

A line printed at the bottom of a full 4K screen appears without a visible wait, and a screenful of
output is fast enough that a person does not notice the screen falling behind the wire.

## Evidence

On xenon, 2026-12-02 (UTC), nife commit e34677d9fddb2725715e268224d22f199cbf85b3 (nifeos/nife#4408),
release build, a 3840x2160 screen holding a 137x41 terminal. The screen was full already, and the
commands came over serial:

| command | result | per line |
|---|---|---|
| eight `echo`s in `time scope { ... }`, three runs | 1.133, 1.132, 1.133 s | 142 ms |
| `time help`, 63 lines, two runs | 8.829, 8.835 s | 140 ms |

- Each line is one scroll. A 41-line screenful is about 6 s.
- The figures include the serial line's share.
- xenon has no baseline: nobody has timed the earlier 10-row terminal there.
- calef judged it no worse off by feel, accepted it for nifeos/nife#4408, and wants it faster later.

A QEMU pair, not a forecast for hardware: 20 `echo` commands under TCG, release, took 5.3 s with the
old 137x10 grid and 19.3 s with 137x41. TCG does not model write-combining.

Another boot of the same screen, 2026-12-03 (UTC), with a diagnostic image (nifeos/nife#4408 merged
with nifeos/nife#4416 and an unpushed test pattern), serial captured with a timestamp on each line:

- The kernel painted all 3840x2160 pixels (8.3 million, 33 MB, as one test pattern) in about 93 ms:
  00:00:38.875, when its `screen` line arrived, to 00:00:38.968, when its `pattern painted` line did.
  This is an approximate bound from serial timestamps, not a benchmark. It is one run and includes
  a console line and whatever the reading host added. It is not comparable with the 142 ms, which is
  a scroll by way of `display_terminal` and `framebuffer_driver`, serial share included.
- MTRR 1 is type 0 (uncacheable) over 0xd0000000 for 256 MiB, which covers the screen. PAT is
  0x7040600070106, so entry 1 is write-combining, and the kernel's entry for the screen selects it.
  The driver's entries were not read.

## Where the time may go

Read at e34677d9fd, and the scroll path reads the same at nifeos/nife@9161dc1aae. One scroll of the
1920x1080 surface does three things.

- `display_terminal` moves the surface up in memory: about 8 MB read and written.
- It paints the new row.
- It flushes the whole surface. `framebuffer_driver` doubles it into 33 MB of aperture, as about
  4.1 million eight-byte stores. If all 142 ms were those stores, that is 34 ns a store, or 234 MB/s.
  That is an upper bound on the stores' cost, not a measurement of them.

The write completes before the console acks the line, so the costs add up line by line.

At 9161dc1aae the kernel hands over only the rows that read back (nifeos/nife#4422). On xenon the
last 44 of the 2160 rows do not, which leaves 2116. A boot there on 2026-12-03 (UTC) of an unpushed
merge of nifeos/nife#4408 and nifeos/nife#4422 printed a 137x40 terminal; no boot of main has
confirmed it. A figure taken at 40 rows is not row-for-row comparable with the 41-row ones above.

## First step, before any fix

1. Measure on xenon how the 142 ms divides among the copy within the surface, the copy to the
   aperture, the paint, and the console and serial path.
2. Find out whether the mapping the driver writes through is really write-combining there. PAT
   entry 1 is, and the MTRR under it is uncacheable (above). Nothing shows the driver's entries in
   use, or the bandwidth they give. Time the same copy through a mapping known to be uncacheable.
3. Take the missing baseline: the same commands on the same machine, with the old aperture cap and
   with the 4K one, in the same profile.
4. Write down which of the levers below the numbers pick.

## Levers

- A scroll-aware flush. The flush says "moved up by n rows, then this rectangle", so the driver
  need not rewrite what it can derive. Reading the aperture back is slow, so it helps
  only with a shadow in ordinary memory, or with the panning below.
- The batcher. `SCREEN_BATCHING_ENABLED` in `components/src/console.rs` is off. It paints at most
  once per window, which cuts scrolls per line, not the cost of one. It is off because the
  x86_64 leg killed a user thread with a wild transfer, and nobody knows why. That cause comes first.
- A panning offset (from the code, untried). A scroll moves the start of what the display reads,
  in a taller aperture, and writes only the new row. The firmware framebuffer offers no such control
  and nife has no driver for the display engine, so it needs one. Today's aperture covers one
  screen.
- Coalescing scrolls in `display_terminal` (from the code, untried). A write holding several
  lines can move the surface once by their sum and flush once. It helps a program that writes
  several lines at a time, not one that writes a line per call. This belongs to the new terminal
  ([nifeos/nife#5222](https://github.com/nifeos/nife/issues/5222), §343 (libghostty-vt is the
  display terminal's engine)).

The direct transport of nifeos/nife#4315 is `gpu_driver`'s. `framebuffer_driver` has no device
transport, so it does not change this path.

## Done when

- The record holds the division of the 142 ms, the baseline and the mapping's answer.
- The chosen lever works, and the same two commands on xenon give a figure beside these.
- The 1080p and QEMU legs are no slower, measured.

## Bench runbook

Needs xenon with its 4K monitor and serial console.

1. Boot a release image that records its own commit. Wait for the prompt.
2. Run `help` once, to fill the screen.
3. Run `time scope { echo ; echo ; echo ; echo ; echo ; echo ; echo ; echo }` three times.
4. Run `time help` twice.
5. Repeat on the baseline image, same profile.

A healthy run prints the `time:` line with no fault. Record every number, not the best one.

## Index row

A scroll on a full 4K terminal takes 142 ms on xenon, about 6 s a screenful. Measure where that goes
and whether the mapping is write-combining there, then build the lever the numbers pick.

## Follow-on

- **None.**

*Name: provisional (milestone 1216, the number, title and slug).*
