---
status: DECIDED
raised: 2026-12-24
decided: 2026-12-24
ratified_by: calef
---

# 343. libghostty-vt is the display terminal's engine, and the display programs leave nife

*(The section number is provisional until the merge queue lands it.)*

Decided 2026-12-24 (UTC). It replaces two earlier rulings. One is the engine ruling of 2026-10-21 in
[milestone 705 (the graphical terminal runs full-screen programs)](../roadmap/0705-the-graphical-terminal-runs-full-screen-programs.md).
The other is the part of the 2026-10-19 rulings in
[milestone 23 (a capability-routed component OS with live replacement)](../roadmap/0023-component-os-live-replacement.md)
that says a swap of `display_terminal` carries everything. It answers the VT engine question that
[§37 (text as a value)](0037-text-as-a-value.md) left open.

## The rule in force

1. `libghostty-vt` replaces `video_terminal` as the engine of the display terminal, on the
   condition in step 4 of the order below.
2. The new display terminal declares no state handoff under
   §209 (state handoff is an opaque blob over a granted frame, and it is optional).
   An update takes effect when a terminal next starts. `line_editor` keeps its live swap.
3. The ruling cancels the remaining steps of milestone 705's engine plan now: step 0b and steps 1
   to 18. The tree holds step 0a.
4. `display_terminal` and its libghostty-vt engine live in `nifeos/display-terminal`. The
   compositor and the display and keyboard drivers live in `nifeos/display`, created when the
   compositor is ready to move. Nife's build never needs Zig. Nife keeps the tests of kernel
   confinement; the tests of display behavior go with the program they test. The terminal has
   its own repository because only it needs Zig, it meets the compositor only through the
   messages that move to `nifeos/moho_abi`, and a text-only machine can use it without the
   compositor.

## The order

1. [nifeos/moho_abi#98](https://github.com/nifeos/moho_abi/issues/98) and
   [nifeos/nife#5220](https://github.com/nifeos/nife/issues/5220): the messages of
   `graphics_contract` and of `compositor::proto` move into `nifeos/moho_abi`.
2. [nifeos/nife#5221](https://github.com/nifeos/nife/issues/5221): `nifeos/display` is created
   when the compositor is ready to move, after nifeos/nife#5220, and the compositor moves there
   first, with its behavior tests.
3. [nifeos/nife#5222](https://github.com/nifeos/nife/issues/5222): in `nifeos/display-terminal`,
   which exists, the new terminal takes libghostty-vt as its engine. It needs step 1 and can run
   beside the compositor's move.
4. [nifeos/nife#5223](https://github.com/nifeos/nife/issues/5223): the new terminal becomes the
   default once it passes nife's terminal recordings and runs under QEMU on aarch64, riscv64 and
   x86_64. `video_terminal` leaves the tree then.
5. [nifeos/nife#5224](https://github.com/nifeos/nife/issues/5224): the display and keyboard
   drivers move last, to `nifeos/display`, because the kernel starts some of them itself.

## What changed since 2026-10-21

The October ruling did not build libghostty-vt. vt-1.0.0 came out on 2026-11-06 and vt-1.1.0
on 2026-12-10, under MIT. Upstream promises a stable C interface across 1.x, and the
freestanding build needs an allocator and no operating system.

Measured on a Linux host with vt-1.1.0 and Zig 0.17.1:

|  | libghostty-vt 1.1.0 | `video_terminal` |
|---|---|---|
| Program census | 79 of 84 | 22 of 84 |
| vttest screens | 22 of 24 | 7 of 24 |
| Code size | 1.03 to 1.14 MB, or 0.77 MB with `-Dvt-features=-all,+render-state` | 18 KB |

- The `video_terminal` counts come from the manifest of 2026-10-28; nobody ran them again.
- The seven misses are errors in the references. Four references drop an accent that libghostty-vt
  keeps, and a spelling sweep edited the `htop` one. In vttest 2.7 and 2.9 the reference engine lets
  the cursor leave the scrolling region, and tmux 3.6 agrees with libghostty-vt.
  [nifeos/nife#5219](https://github.com/nifeos/nife/issues/5219) corrects all seven.
- It builds unmodified for the three freestanding targets, with settings approximated from
  nife's own. The only undefined symbol at link was the allocator.
- The freestanding x86_64 build ran on Linux with an allocator that never reused memory: 1.6 MB
  after creation, 3.3 MB at the peak.
- It has not run on nife or under QEMU. The condition in step 4 covers that.
