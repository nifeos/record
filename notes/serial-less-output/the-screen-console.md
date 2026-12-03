# The screen console's design, type by type

*Name: provisional, for the crate it describes.*

A page beside [`notes/serial-less-output.md`](../serial-less-output.md). It holds the reasoning
behind `crates/screen_console`'s types, whose doc comments link here. Why the console is not
`video_terminal` is in [`framebuffer-handoff-choices.md`](framebuffer-handoff-choices.md).

## The scale

Each font pixel is drawn as a square block at the largest integer scale that leaves
`MINIMUM_COLUMNS` columns, which is 120. So 1920x1080 gets a scale of two, and anything under 1680
wide gets one. The font is the one `bitmap_font` holds for the graphical terminal too, so early-boot
letters match it.

## The screen can only be written

A framebuffer aperture on real hardware is mapped uncacheable or write-combining. Reading either is
slower by orders of magnitude: a read has to cross to the device and back, one word at a time, where
a write is posted and forgotten. A scroll that moved the picture up with `copy_within` over the
aperture would read most of 8 MB back for every new line on xenon. xenon's console was seen to
redraw in sections that way.

So the console's only handle on the screen is `PixelSink`, which has no way to read. Its slice is
private and its one method is a store, so a painter that reads the screen back does not compile. It
is rung 1 of the ladder in `AGENTS.md`: the wrong state is unrepresentable, and no test has to
remember to look for it. A `compile_fail` doctest on the type holds that.

## Only the rows that keep what is written

Firmware can describe a screen whose last rows are not memory anyone can write. On xenon the linear
map of a 3840x2160 screen runs into 1 MiB the graphics controller reserves. The controller drops
writes there and reads return 0, so the monitor shows nothing below row 2116, and nothing says so.

`console::attach_screen` asks first. `machine_discovery::screen_read_back` (provisional name) writes
one word to the first pixel of each 4 KiB page, last page first, then reads them all. It is the only
read of the screen, one word a page, and it happens before the console exists, so `PixelSink` still
cannot read. The answer is one of three:

- Every page reads back. The kernel uses the whole screen and prints nothing.
- One run of pages at the end does not. The kernel keeps the whole rows before that run and prints
  a line with both heights and the byte.
- Anything else (the first page fails, or a failed page has a good one after it). The kernel keeps
  every row, because it knows no height to be right, and prints a line that says so.

The console, the handover, the aperture and the kernel's map of the screen all take the height from
there. The device still decodes the rows left off, so the kernel never places a device window over them.
The probe erases what firmware drew, which the clear that follows erases anyway.

Limits: a page that keeps its first word but loses others passes, and a read that a
cache answers proves nothing, so a screen behind a write-back range always passes.

## The text grid is a separate value

The console redraws from `Cells`, one byte per character cell, rather than from the screen. That is
what makes a scroll cost writes and no reads. `Cells` is a separate value from `ScreenConsole`
because of its size, `Cells::CAPACITY` bytes, about 35 KiB. The kernel's boot stack is 64 KiB, and
`notes/stack.md` records an incident from a 16 KiB array on it. The kernel keeps the grid in its
console's `static`, initialized at compile time, so it is never built on a stack. `ScreenConsole`
stays a small `Copy` value that holds no pointer to device memory, so a caller can put it in a
`static`.

## The aperture, and the width of a store

`Aperture` is the arithmetic a driver needs to copy a rectangle of pixels onto a screen the
firmware set up. It lives in this crate rather than in the driver because it is a pure function of
five numbers, and a stride bug is only catchable on the host. Clipping is in surface pixels, against
the screen divided by the scale. A screen that is not a whole multiple of its scale leaves fewer
than `scale` pixels uncovered at its right and bottom edges. The scale is the kernel console's
rule, so the shell after the handover has at most the boot tour's columns.

`Aperture::copy_wide` pairs two pixels into one `u64` store where the alignment permits. The
aperture is mapped uncacheable (on x86 there is no PAT programming yet). Under QEMU's TCG,
store-heavy guest code runs about 3.8 times slower per instruction than arithmetic
(`notes/benchmarks/icount-tick-scales.md`). The one-word-per-pixel copy was most of the `x86_64`
swish leg's 321 s. Pairing the pixels halves the store count and changes nothing else.

A `u64` is also the widest store this tree's `x86_64` target can legalize. The kernel and initial
ramdisk build for `x86_64-unknown-none`, whose spec is `-mmx,-sse,+soft-float`, so there is no
vector store to reach for; `xtask/src/archive.rs` records the target. With the base's misalignment
passed in, every geometry still takes its widest path. A padded or odd stride only earns head and
tail words on some rows. The host test that proves `copy_wide` equals `copy` pixel for pixel runs
on a little-endian machine, as all three of this tree's targets are.
