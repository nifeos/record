---
status: SUPERSEDED
raised: 2026-10-02
superseded_by: §343
promoted_from: the-graphical-terminal-runs-full-screen-programs
milestone_dependencies: 29, 142
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 705. The graphical terminal runs full-screen programs

*Title and slug are drafts.*
Raised by a maintainer-assigned lane, from the question of whether the graphical terminal can run
`vim`, `less` and `top`, and what the engine choice that §29 (framebuffer grant) deferred has to do
with it. Parts 1 to 3 were checked in the tree or upstream on 2026-10-02 (UTC). Options F and G were
measured on 2026-10-18 (UTC). A claim from memory is marked as such.

The engine choice is a dependency decision (§46 (thin primitives or whole subsystems; we write
everything in between)). Part 4 gives options A to G, measured in October 2026. §343 (libghostty-vt
is the display terminal's engine) chooses libghostty-vt on its condition and cancels the remaining
engine plan steps.

## Part 1: The gap, and the goal

`crates/video_terminal` (milestone 29, the display terminal) implements printable text with UTF-8, CR,
LF, BS, TAB, CSI `A B C D H f J K m` (SGR with 256-color and 24-bit) and RIS (`csi_final` and `esc`
in `crates/video_terminal/src/vt.rs`). Its own header lists what it leaves out: no scrolling
regions, no alternate screen, no origin mode, fixed tab stops, no mouse, no reporting sequences, no
reflow (the crate header of `crates/video_terminal/src/lib.rs`, `notes/glyphs.md` "Honest limits"). Anything else is swallowed whole
(the last arms of `esc` and `csi_final` in `vt.rs`).

Milestone 142 (a text display good enough that people use it instead of a GUI) is PARTIAL and is about
glyph quality, scrollback, UTF-8 and grid size. None of its increments is about DEC-mode
compatibility, so this is not already owned.

Goal. `vim`-class editors, `less` and a repainting `top` draw correctly on the graphical terminal.
Today none of the three exists on nife.

- There is no full-screen program in the tree.
- There is no pager (milestone 334 (color and the pager: the spawn protocol's other two thirds) is NOT-STARTED).
- `watch` was cut (milestone 281 (`watch` holds exactly what `ps` holds, so it is nothing)), and nife's own `top` prints one table and never repaints.

So the terminal half and the program half are
separate work. This proposal is the terminal half; the programs arrive through whatever ports them
(milestone 198 (a package manager, and the trivial install that makes a second customer possible) is the road).

**Measure.** Two numbers, both taken before and after.

1. *Screens matching a reference* on the host, driving the real programs. A host harness runs the
   program in a pty, feeds its output to the engine, and compares the 80x24 grid with the same
   session captured from a reference terminal. A throwaway version, using `tmux capture-pane` as the
   oracle, produced the census.
2. *`vttest` menus passed*, by menu. Menus 1 (cursor movement), 2 (screen features) and 6 (terminal reports) are the ones full-screen programs need, with 8 (VT102 insert and delete).
   Menu 2 holds scrolling regions, origin mode and tab stops; 3, 4, 5 and 7 (character sets, double-size, keyboard,
   VT52) are out of scope. The menu names are from memory.

`vttest` cannot run on nife today. It is a C program over `termios`, `ioctl(TIOCGWINSZ)`, `select`
and signals, and the tree has no libc and no `termios`. The C seam is freestanding and makes no
system calls (§31 (the foreign-language seam: C holds no capabilities and makes no system calls)). So
`vttest` runs in the host harness: its output into the engine, a screen dump at each "Push
<RETURN>" pause, graded against goldens recorded once from a reference terminal and reviewed by a
person. Menu 6 has nothing to grade without the reply path in Part 3.

## Part 2: What the three programs need that is missing

The census, taken on the host with vim 9.1 and the OS `less`, is in [the census appendix](0705-the-graphical-terminal-runs-full-screen-programs/census.md). In short, `Vt` does not act on these:

- DECSTBM scrolling regions (vim), reverse index `ESC M` (`less`), and the alternate screen (`?1049`, both).
- Cursor position and device attribute reports, which need the reply path in Part 3.
- Insert and delete, cursor addressing, scroll by n, save and restore cursor, and small mode switches such as DECTCEM, DECAWM and DECCKM.

`top` is the nearest to working; its gap is DECAWM. The replay found the `less` backward-scroll failure deterministic (22 of 24 rows differ), and one vim split-window case flaky.

## Part 3: Replies leave the engine as bytes

Reports need the engine to produce bytes the program reads. The property worth keeping is
that the engine holds no endpoint and makes no call, not that it never has output.

libghostty-vt gives its caller a write callback (`GHOSTTY_TERMINAL_OPT_WRITE_PTY`) and
`alacritty_terminal` sends `Event::PtyWrite`; libvterm keeps an output buffer that
`vterm_output_read` drains. Proposed for the new display terminal (nifeos/nife#5222): collect
those bytes in a bounded buffer and put them on the `OPERATION_BYTES` path, where a keystroke
arrives. The line discipline in front of it, then `OPERATION_READRAW`, delivers them to the
program. A flood of queries would drop the newest reply, and `BUGS` would say so. Replies do not
change the grid, so the expected-picture check stays untouched. The new terminal lives in
`nifeos/display` (nifeos/nife#5222).

## Part 4: The engine question, as options

Answers to questions 2 and 4 of the seven are the same for A to E, so they are here once; F and G answer their own.

- *What does this tree do in the analogous case?* It built `line_editor` against the prior-art rule's
  default (`notes/line-discipline.md`, "The build-vs-reuse call"), built `video_terminal` before any
  foreign engine existed, and recorded the libghostty-vt cost in `notes/glyphs/libghostty-vt.md` and
  §37 (text as a value). Vendoring policy for a foreign library is §18 (the PCIe transport), the
  RedoxFS precedent.
- *Is the premise true?* Partly. The gap is real and measured, but it needs a program to hit it, and
  none ships (Part 1). The framing "no `std`, no allocator" is this program's inherited choice, not
  a constraint. `display_terminal` is `no_std` and keeps its grid in `.data`. A `std` process on nife
  has a heap and threads (`notes/std.md`), and `jig` is a `std` program that makes raw system_calls. What
  is still `no_std` is the kernel's witness, which predicts the scanout with `video_terminal`.
  Separately, libghostty-vt is freestanding but not allocation-free (its `allocator.h`).

The full entries for A to E are in [the engine options appendix](0705-the-graphical-terminal-runs-full-screen-programs/engine-options.md).
F and G have their own ([F](0705-the-graphical-terminal-runs-full-screen-programs/option-f.md),
[G](0705-the-graphical-terminal-runs-full-screen-programs/option-g.md), with
[G's upkeep](0705-the-graphical-terminal-runs-full-screen-programs/option-g-upkeep.md)), and vttest's results are in
[the conformance appendix](0705-the-graphical-terminal-runs-full-screen-programs/conformance.md).

- A. Extend `video_terminal`. The Part 2 list, an estimated 500 to 900 lines of engine code and as
  many of tests. No dependency, and the kernel's witness keeps predicting every feature.
- B. libghostty-vt as a second engine behind the C seam. Complete, MIT, and it needs Zig, an
  allocator and a cells-based check. Upstream promises a stable C interface across 1.x (§343).
- C. `vte` alone. A parser, not an engine: the grid, regions, second screen and replies stay ours. At
  equal cost A wins over C.
- D. A then B. A delivers the goal; B arrives later for milestone 23 (a capability-routed component OS with live replacement).
- E. libghostty-vt replaces `video_terminal`. Loses the second engine; §343 chooses this engine for
  the new display terminal in `nifeos/display`.
- F. `display_terminal` becomes a `std` program on a full Rust engine.
- G. The same `std` program on libvterm, a C engine linked through nife's C library. B's shape
  without Zig.

### F and G, measured

| | A: ours | F: `alacritty_terminal` 0.26.0 | F: `vt100` 0.17.0 | G: libvterm 0.3.3 |
|---|---|---|---|---|
| Builds for nife's three targets | yes | with its pty and event loop cut out | unmodified | compiles and links through the C library |
| Part 2 checks (15) | 0 | 15 | 13 | 15 |
| vttest screens (24) | 7 | 22 | 17 | 23 |
| Engine code | in 18 KB | about 180 KB | about 55 KB | 37 to 44 KB |
| Heap per 80x24 terminal | 717 KB static | 2.2 to 4.1 MB | 0.26 MB probe peak | 0.15 MB |
| Replies, damage | neither | both | neither | both |
| New to the base graph | nothing | 10 crates | 5 crates | one C library |
| Ran under QEMU on nife | in the suite | yes, 15 of 15 | yes, 13 of 15 | yes, 15 of 15 |

`termwiz` 0.23.3 does not build for nife and is not an engine. `alacritty_terminal`'s heap floor is
2.2 MB because `vte` reserves 2 MiB for synchronized updates; lowering its own storage step only
removes the jump to 4.1 MB.

The kernel cannot link a `std` engine, so under F or G its witness keeps `video_terminal`. The
three-witness check becomes differential: two engines drawing through one renderer must agree pixel
for pixel on the scripted screen. `video_terminal` survives as the oracle §37 values. The limit is
that the kernel predicts only what `video_terminal` implements, so the full-screen features are
graded by Part 1's host harness instead.

## Ruling

Decided 2026-12-24 (UTC): libghostty-vt is the display terminal's engine, on the condition that it
passes nife's terminal recordings and runs under QEMU on aarch64, riscv64 and x86_64; the tree then
deletes `video_terminal`. The new display terminal declares no state handoff, so an update takes
effect when a terminal next starts; `line_editor` keeps its live swap. The display programs leave
for `nifeos/display`, nife's build never needs Zig, and the tests of display behavior follow them.
Nife keeps the tests of kernel confinement. §343 (libghostty-vt is the display terminal's engine)
holds the ruling, the five-step order with its issues, and the measurements since 2026-10-21.

## Progress

The tree holds the engine plan's step 0a as of 2026-10-28 (UTC): `cargo xtask vt-replay` (name
provisional) replays crates/video_terminal/recordings' sessions through `video_terminal::Vt` and
holds every match count, so a change to the engine cannot lower one silently. The harness grades the ten
programs' sessions and vttest's menus 1, 2 and 8, and measures 22 of 84 census checkpoints and 7
of 24 vttest screens. The vttest count matches the plan's predicted starting point; the census
count does not grade the census's own sessions, which the tree never kept. Reuse: this lane wrote
the harness, and the oracle, `alacritty_terminal` 0.26.0, stays out of the tree while the hold on
its take stands; its screens live beside the recordings (recordings/README.md).

§343 (libghostty-vt is the display terminal's engine) cancels the remaining engine plan steps, 0b
and 1 to 18. The new terminal's work runs in `nifeos/display` at nifeos/nife#5222 and
nifeos/nife#5223.

## Follow-on

- **Decision.** The remaining engine plan steps are cancelled, and the order with its issues is §343's: `design/decisions/0343-libghostty-vt-is-the-display-terminals-engine.md`.
- **Recorded.** The oracle's generator, which the §46 hold on `alacritty_terminal` keeps out of the
  tree until the hold lifts; the recipe lives in `crates/video_terminal/recordings/README.md`.

## What is needed from calef

Nothing. The order is tracked by the issues §343 names.

## Part 5: Priority, and whether the serial console has the same gap

Ruled 2026-09-30: graphics is not at boot and will sit largely unused for some
time (milestone 632 (graphics on demand)). That makes the question of which terminal a customer meets first a real one.

The serial path has no such gap, because nife does not interpret escapes there.
`components/src/console.rs` copies the bytes of an `OPERATION_WRITE` to the UART verbatim, and the terminal
contract says "ANSI from the application reaches the screen intact"
(`notes/terminal-contract.md`, "What a terminal owes a program, and what it does not"). The user's host terminal (`xterm`, `Terminal.app`, `tmux`)
is the VT engine, so `vim`-class programs get a complete one for free. A program that
emits only plain sequences such as `ESC[?25l`, `ESC[H`, `ESC[K`, `ESC[7m` and a cursor-position `CSI H`
depends on nothing the display terminal lacks. Replies from the host terminal arrive on the UART
as input bytes. They reach the program through `OPERATION_READRAW` while raw mode is on
(`notes/terminal-contract.md`, "The IPC protocol"), so DSR and DA already work in principle on the serial path;
I did not test it.

The serial path has a different gap. The contract carries no window size, so a program cannot learn the
window size and a differently sized host window redraws wrongly
(`notes/terminal-contract.md`, its "Terminal size tracking" limit). That is a separate piece of work and is not this proposal.

Where this proposal matters: a screen the user is looking at, with no host terminal in the loop.
That is the `graphical_terminal` session of milestone 632, and the firmware-screen console, where
`console.rs` hands "the same stream" to `display_terminal` beside the UART (`MODE_SCREEN`).
A machine with a monitor and no serial cable meets this gap with the first
full-screen program it runs.

A second gap sits beside it. A `graphical_terminal` session is a prompt that echoes its lines and
runs no program (its module note and `BUGS`). So a full-screen program reaches the display path only
through the firmware-screen console, until a session can run one.

## Part 6: Dependencies, and what is blocked

- Milestone 632 (graphics on demand) is unaffected by the engine choice: the engine sits behind
  `display_terminal`, and the launch builds the same endpoints whichever engine answers them.
- Milestone 29 (the display terminal) and milestone 142 (a text display good enough that people use
  it instead of a GUI) are the blocks this touches. 142's remaining increments are about glyph
  quality and do not collide with the engine's state work.
- Milestone 784 (reuse what the tree wrote)'s item (b) waited on the engine choice. §343 settles it
  for libghostty-vt, which has its own parser, and `video_terminal` leaves the tree at
  nifeos/nife#5223, so the `vte` adaptation does not happen.
- A program to measure against (a port of `less`, `vim` or procps `top`) is milestone 198's road and
  not this one's. The host-harness measure does not need one.

## What would be built

The new terminal is built in `nifeos/display` on libghostty-vt (nifeos/nife#5222,
nifeos/nife#5223); §343 names every step and its issue. [The engine options appendix](0705-the-graphical-terminal-runs-full-screen-programs/engine-options.md) keeps the options and measurements of October 2026.

## Index row

`crates/video_terminal` implements printable text and a handful of CSI sequences, too little for `vim`, `less` and `top`. Options A to G are measured, vttest included. §343 (libghostty-vt is the display terminal's engine) chooses libghostty-vt to replace `video_terminal`, on its condition, and sends the display programs to `nifeos/display`.
