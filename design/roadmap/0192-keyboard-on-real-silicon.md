---
status: BUILT
raised: 2026-08-30
built: 2026-12-04
milestone_dependencies: 242
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: yes
---
# 192. A keyboard on real silicon: the input half of every graphical story, which nothing owns

Journey 3 (login to `kilo` on real silicon) needs a keyboard on real hardware. Built on xenon
2026-12-04 (UTC) by option B, milestone 242: `echo hello` typed on a USB keyboard plugged into
xenon printed `hello` on the monitor plugged into xenon. nife's `bench/xenon-2026-12-04/README.md`
(nifeos/nife@94fb8c082e) records the boot, and a photograph of the monitor, which the maintainers
keep off-tree, shows the output. Option A's wiring is built and has not run on a board; "What
option A built" below says what it is.

**Decided 2026-08-30 by calef:** *"we will do Option A first and follow with Option B
later."* Both options are in scope; the decision is their order, not a choice between them.

**Decided 2026-10-21 by calef**, asked whether milestone 242's xenon bench step should be the next
192 action, ahead of option A's board run: *"Yes"*. [Milestone
242](0242-usb-host-and-a-keyboard-that-is-not-a-uart.md)'s bench step on xenon is what met this
milestone's completion criterion. The order above stands for radon and
argon, where B is large and A goes first.

## What done looks like, and option A does not meet it

**calef, 2026-08-30:** *"192 isn't done until
we can sit down at the keyboard connected to the computer and display the OS on the dedicated
monitor."*

So the completion criterion is literal and it is option B: **a keyboard plugged into the machine, and
the OS on a monitor plugged into the machine.** Option A is a first increment that reaches `PARTIAL`
and nothing more. A block that let serial input close this milestone would be claiming a story the
system cannot tell, which is what §39 says a name must never do and what a completion criterion must
never do either.

Why A still goes first. It gets pixels onto the real monitor and a usable keystroke path with no
new driver. So every other step of journey 3 (login to `kilo` on real silicon, on all three
architectures) can be exercised on real hardware while the USB work is still unwritten. It buys
sequencing, not completion.

What that requires of A's implementation, and this is the part that is easy to get wrong: nothing
in A may assume keystrokes arrive on a UART. Both paths feed the same `DECISIONS §21`
line-discipline contract, and A is finished when the keystroke's source is the only thing B has to
change.

In brief. Every graphical story this project tells assumes a keyboard, and on real hardware there
is no way to press a key. Milestone 29 (a display terminal: framebuffer, virtio-gpu, and a foreign
component) gets keystrokes from virtio-input, which is a QEMU device. None of the three
boards has one. Milestone 242 (USB host and HID) is the driver stack that answers it.

## Why it went unnoticed for so long

Because every consumer of input so far has been either a test harness or a serial console, and both
work. The plain UART `console`/`input` pair the real interactive boot spawns today reads keystrokes
over the UART, which is real on all three boards. Nothing broke, so nothing asked.

It only becomes visible when the story is *a person sitting at the machine*, which is what journey 3
is and what journey 1 is a QEMU-shaped rehearsal for.

## What option A built

Option A cannot close this milestone, by the completion criterion above: nothing it built lets
anyone sit down at a keyboard. Option B closed it, on xenon. Milestone 159 (a real hardware entropy
source) stops short of BUILT for the same reason option A does: a lane may advance a milestone
without being allowed to close it.

Input already had an owner:

- `components/src/input.rs` is the UART receive driver. It holds `WRITE` on one terminal endpoint,
  `READ` on the UART receive `Irq`, and one device-typed page of registers. It forwards bytes as
  `line_editor::proto::OPERATION_BYTES`, up to eight per `CALL`.
- `components/src/keyboard_driver.rs` is a virtio-input driver holding `WRITE` on one fixed
  endpoint, sending byte for byte the same `OPERATION_BYTES` framing.
- So the two sources are interchangeable at DECISIONS §21 (the terminal is a userspace
  component)'s line-discipline contract.

Option A puts them behind one choice, made when a `graphical_terminal` session launches, in
`crates/system_initializer`'s `build_graphical_terminal_session` (milestone 632 (graphics on
demand)). With a keyboard the session gets `keyboard_driver` behind its own line discipline;
without one it reads the boot line discipline's endpoint raw, which on a board is the UART. The session
cannot tell which source it got, and that it cannot is the property this block asked option A to be
finished by.

Option B is not an arm of that choice. The USB keyboard driver feeds the boot's line discipline,
beside the UART `input` driver, and nothing else in the guest is downstream of it.

## What authority the serial source holds, which is the risk-6 claim

Stated precisely, because precision is what makes a confinement claim evidence rather than a
slogan, as milestone 159 shows (its own driver: one page of device memory and two
rendezvous capabilities, no DMA page and no `Irq` cap).

`input` holds two capabilities and one mapping:

| What | Rights | Why that and no more |
|---|---|---|
| the terminal endpoint (slot 0) | `WRITE` | it may `CALL` exactly one destination, fixed at spawn by the kernel, and can name no other |
| the UART receive `Irq` (slot 1) | `READ` | WAIT and ACK. No `GRANT`, so it cannot hand the interrupt on |
| one page of UART registers | device-typed | the receive side of a PL011 or an NS16550 |

It holds no DMA page, no `VirtualIo` transport, no budget, no report endpoint, and no
capability naming any other process. It cannot print, cannot spawn, and cannot read what anyone
else typed. This is `components/src/input.rs`'s documented authority.

The honest comparison with option B, since risk 6 is what this is evidence for. A UART is a
memory-mapped register file with an interrupt. Confining one proves considerably less than
confining a bus that enumerates whatever a stranger plugs in. An xHCI driver needs DMA, and on a
board with no IOMMU (`notes/verification.md` on the JH7110) that is the whole question. Option A
is not evidence about xHCI. It is evidence that the *seam* holds: a real, non-virtio input source
reaches the line discipline through a capability naming one endpoint.

## What is proven, and where

In QEMU on aarch64 and riscv64, `script/swish-check`'s graphical legs launch a
`graphical_terminal` session from the normal UART boot, with a virtio-gpu and no keyboard, and a
keystroke reaches the screen over the UART path. Both legs are green in CI. They prove option A at
session launch rather than at boot.

On x86_64 the session reads the boot's line discipline raw, fed by `input` over a COM1 `PortRange`
(milestones 299 and 505), so the serial source needs no new driver. x86_64 has an interactive boot,
`swish-check-x86_64` in CI, but no virtio-gpu in its runners (milestone 270 (wire `virtio-gpu-pci`
and `virtio-input` into the x86_64 test runner)), and milestone 632's BUGS lists what a graphical
leg needs.

## The bench procedure, and the fork

Two appendices hold what the page has no room for:

- [`bench-procedure.md`](0192-keyboard-on-real-silicon/bench-procedure.md): the ordered bench
  procedure for option A on radon, and why it cannot run yet.
- [`the-fork.md`](0192-keyboard-on-real-silicon/the-fork.md): options A, B and C, with why option C
  is closed and what would start option B.
- [`pricing.md`](0192-keyboard-on-real-silicon/pricing.md): what each option costs on argon, radon
  and xenon, with the controllers each board wires to its ports and the basis of every estimate.

## What option B needs on radon and argon

Option B is milestone 242: a confined xHCI driver that enumerates a HID boot keyboard, built under
QEMU on aarch64, riscv64 and x86_64 and run on xenon. It needed no change to `line_editor`,
`display_terminal` or `swish`. The driver is one more keystroke source. `crates/system_initializer`'s
`start_keystroke_sources` sends it `WRITE` on the boot line discipline's endpoint, the endpoint the
UART `input` driver writes to. `build_graphical_terminal_session` has two arms: `keyboard_driver`
behind the session's own discipline, or the boot's discipline read raw.

On the boards the missing piece is not the driver. radon needs milestone 163 (the JH7110's PCIe
root complex) and a way to confine an xHCI with no IOMMU, since the driver refuses a controller its
IOMMU does not own. argon needs milestone 127 (the seL4 machine), Tegra's XUSB glue and firmware,
and a Tegra SMMU driver. `pricing.md` gives the basis of each.

## Why A goes first, which was the recommendation

AGENTS.md's rule is to recommend on reversible forks and give options only on irreversible ones,
and this fork is reversible. Choosing
serial input forecloses nothing, because option B can be built at any point afterward, against the
same `DECISIONS §21` line-discipline contract that both the UART console and `display_terminal`
already speak identically.

The reasoning is about what journey 3 is for. That journey exists to test two of the nine
entries in design/fatal-risks/README.md: risk 9 (the HAL is a fiction and an architecture costs a
restructure) and most of risk 6 (a confined driver cannot drive real hardware). A framebuffer on
real silicon tests both of those. A keyboard adds almost nothing to the test. It adds to the
story, and the story matters, but not enough to spend months on a bus driver before the other seven
risks have been answered at all.

The honest cost, stated so it is a known trade rather than a hidden one: while only A exists the
demonstration is *a person typing into the machine across a null-modem cable* rather than *a person
sitting at the machine*. That is weaker, and anyone watching will notice. It is why A cannot close
this milestone.

What moves B up the queue: a customer, or an audience, for whom the difference between those two
sentences is the product. B is also the better answer the moment nife has survived enough of the
fatal-risk list that months of driver work is a reasonable thing to spend.

## What is true either way

- On radon and argon the framebuffer half is milestone 157, and is unaffected by this fork.
- Option A is a strictly smaller superset of nothing: it needs no new milestone at all, which is
  why it is worth pricing honestly against B rather than dismissing.
- Option B is milestone 242 on every architecture. radon also needs milestone 163 and argon
  milestone 127 before a USB keyboard works there.

## BUGS

- The pricing is line ranges scaled from Linux by a ratio two drivers set, never hours, and the
  JH7110 and Tegra210 reference manuals were not read (`pricing.md`'s BUGS).
- It says nothing about a mouse, which milestone 33 (a compositor: one screen, mutually distrusting clients)'s compositor will eventually want and which
  the same stack would carry.
- The decision is a sequencing call, not a claim that option B is wrong. A demonstration
  operating system that cannot accept a keyboard is limited in a way no scope note repairs, and this
  block should not be read as saying otherwise.
- Option A has never been run on a board, and that is where the unglamorous problems live. The
  wiring exists and comes up in QEMU, so "zero new drivers" is more than a reading of the code. But
  nobody has displayed a terminal on a *board's* framebuffer while taking keystrokes over that
  board's UART, and nobody can until milestone 157 lands.

## Follow-on

- **Milestone 242.** Option B, the xHCI driver, USB core and HID keyboard, plus the scoping pass
  this block asks for, is `design/roadmap/0242-usb-host-and-a-keyboard-that-is-not-a-uart.md`, so
  option B is not priced as a line item here.
- **Done.** Milestone 242's xenon bench step 3: `echo hello` typed on a USB keyboard printed
  `hello` on xenon's monitor. `bench/xenon-2026-12-04/README.md` at nifeos/nife@94fb8c082e holds
  the serial log's keyboard line. An off-tree photograph shows `hello` on the monitor. Together they
  meet this milestone's completion criterion (decided 2026-12-04 UTC).
- **Milestone 157.** Option A on a board, framebuffer output with serial input, waits on milestone
  157 (real display output on the board) putting a pixel on a board's framebuffer. 157's lane
  inherits the six-step bench procedure in `bench-procedure.md`.
- **Milestone 179.** A mouse is milestone 179 (pointer input: a mouse in text mode), rather than an unnamed gap
  this block has to carry.
- **Done.** Both options are priced per board in `pricing.md`. On xenon option B needs no known
  new code, only the bench step of milestone 242 (USB host and HID). On radon it needs milestone
  163 (the JH7110's PCIe root complex) and a way to confine an xHCI with no IOMMU. On argon it
  needs milestone 127 (the seL4 machine), Tegra's XUSB glue and firmware, and a Tegra SMMU driver.
- **Recorded.** The order is a sequencing call rather than a claim that option B is wrong. A system
  that cannot accept a keyboard is limited in a way no scope note repairs, and calef's completion
  bar for this block stays literal.
- **Recorded.** Option C is closed: the 7050 Micro has no PS/2 port and calef owns neither a
  keyboard nor an adapter, so there is no cheap native shortcut on any of the three machines.

## Index row

A keyboard on real hardware, the input half of every graphical story. Built on xenon 2026-12-04 by
option B (milestone 242): `echo hello` typed on a USB keyboard plugged into xenon printed `hello` on
the monitor plugged into xenon, which is done as this block defines it. Option A (serial input,
framebuffer output, no new driver) is wired. Its keystroke source is one choice made when a
`graphical_terminal` session launches (milestone 632): a virtio keyboard when the boot has one, and
the boot's UART read raw when it does not. Option A's board run waits on milestone 157 (real display
output on the board). The one cheap shortcut is closed: the OptiPlex has no PS/2 port.
