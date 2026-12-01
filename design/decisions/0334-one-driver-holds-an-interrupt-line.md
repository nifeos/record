---
status: PROPOSED
raised: 2026-12-01
---

# 334. One driver holds an interrupt line

*The merge queue mints this section's number; 334 holds the place until then.*

Milestone 1065 (MSI replaces the interrupt lines on aarch64 and riscv64) raised this section. Its
step 1 carries a ruling of 2026-11-11 (UTC), and a ruling of 2026-12-01 (UTC) ordered that step
built alone. nifeos/nife#4273 builds it.

## The rule

- `sched::bind_interrupt(intid, ep)` returns `Result<(), InterruptLineHeld>`. It refuses, and
  changes nothing, when a rendezvous other than `ep` holds the route for `intid` and that rendezvous
  still exists. The error names the line and the rendezvous that keeps it. The first driver keeps
  its line and keeps receiving its interrupts.
- A bind that repeats the same rendezvous names no second driver, and the kernel allows it.
- A line binds again once either of two things happens:
  - its owner leaves the thread table. The thread that becomes the driver calls
    `sched::own_interrupt(intid)` as its first act, and `Threads::remove` clears every route that
    thread owns. A driver that exits, dies to a kill or loses its region gives its line back by that
    one path.
  - its rendezvous dies. A route to a name that no longer resolves holds nothing.
- A route with no owner, to a rendezvous in the kernel's own chunk, holds its line for the boot. A
  boot-long service wants exactly that, and `virtual_io::bind_to_current_thread` already treats a
  device nobody binds the same way.
- Clearing a route leaves the line's mask at the controller as it stands. An interrupt that arrives
  on a line with no route masks that line, because a level-triggered device whose driver has gone
  would otherwise fire again at every end of interrupt and starve the core. On riscv64 the handler
  keeps the claim, which masks the source the same way. The next driver follows its own bind with
  its own `enable`, which unmasks it.
- `sched::retire_interrupt_driver(intid)` takes an owned line back and arms a kill on its owner. A
  caller uses it only to replace a driver it started itself. The display wiring calls it, because
  there is one GPU and the kernel's next GPU driver replaces its last. It never takes a line held
  for the boot.
- A refused caller grants no `Interrupt` capability for that line. `Interrupt::WAIT` follows the
  route, not the capability, so such a grant would receive the first driver's interrupts. The
  caller fails where people can see it, or runs without the line when its driver can poll.

The names `InterruptLineHeld`, `own_interrupt` and `retire_interrupt_driver` are provisional.

The sections below hold the analysis behind the rule.

## The question

`sched::bind_interrupt` stored one rendezvous per intid and overwrote whatever sat there. On aarch64
and riscv64 every PCI function takes one of four INTx lines. A second driver on a line therefore
took it from the first in silence, and the first then waited for interrupts that went elsewhere: a
hang, not an error. Milestone 1065's rule says the kernel refuses that bind until MSI lands. What
counts as "already has a driver", and how does a line come free again?

## What the tree already does

This describes nife main at the commit nifeos/nife#4273 starts from.

- The route table is `INTERRUPT_ROUTES: [AtomicU64; 256]`, which every architecture's interrupt
  handler reads without a lock. It holds a rendezvous name and nothing about who bound it.
- Most drivers make their interrupt rendezvous with `create_rendezvous()` in the kernel's own chunk,
  and those never die. A rule of "the old rendezvous still exists" alone would hold a line forever
  after its driver exited. A test that starts the same driver twice would then fail the second time.
- `virtual_io::bind_to_current_thread(vid)` already solves the same problem for a device's slot. The
  driver thread binds it first thing, and `Threads::remove` releases it. A device nobody binds lives
  for the boot.
- `Interrupt::WAIT` and `ACKNOWLEDGE` look the route up by intid and check no rights.

## Prior art

This list comes from memory; nobody re-read the sources for it.

- Linux: `request_irq` without `IRQF_SHARED`, on a line that already has a handler, fails with
  `-EBUSY`. A shared request fails the same way when the first handler did not ask to share.
  `free_irq` gives the line back, and a driver's teardown calls it.
- FreeBSD: `bus_alloc_resource` for an interrupt without `RF_SHAREABLE` fails while another driver
  holds the line, and `bus_release_resource` frees it.
- seL4: `IRQControl_Get` on a line that already has an `IRQHandler` capability fails with
  `seL4_RevokeFirst`. Deleting the handler capability frees the line, so a dead driver's line comes
  back when its capabilities go.
- Zircon: binding a second interrupt object to one vector fails with `ZX_ERR_ALREADY_BOUND`, and
  closing the last handle frees it.

Where nife differs: the driver holds no capability for the route, so no handle exists whose
deletion frees it. The owner record stands in for one, and the release rides the thread removal
that already frees a driver's `VirtualIo` slot. Unlike Linux and FreeBSD, nife offers no opt-in
sharing. Milestone 1065 leaves shared lines open, to build only if a board has no usable MSI
controller.

## The options

- **A. Refuse while the old rendezvous exists, and add an owner whose death frees the line.** The
  rule above. Drivers that come and go bind again; boot-long services keep their lines.
- **B. Refuse while the old rendezvous exists, with no owner.** The smallest change. Every driver
  whose rendezvous lives in the kernel chunk holds its line for the boot, even after it exits. The
  test legs start the same drivers many times, so the kernel would refuse every start after the
  first, and rebind after a driver exits would not work.
- **C. Refuse only while some thread blocks on the old rendezvous.** No owner table. A driver
  between two waits holds nothing, so a second bind could still take the line from a live driver:
  the race the refusal exists to close.
- **D. Add an explicit `unbind_interrupt` that each caller makes.** Every exit path, including a kill
  and a reclaimed region, would have to reach it, and the one that forgets leaks a line.

## Recommendation, and the seven questions

A. Only A both closes the silent takeover and keeps rebind working, and its release has one path:
the one a thread's slot already takes. The owner table adds 256 words beside the route table and a
counter, so a boot with no owned line pays one load at each thread removal.

1. *Reversible?* The refusal changes an existing kernel method with no user-mode caller, so a later
   rule can relax it. Relaxing stays compatible; tightening later would not.
2. *Who else has acted on it?* Kernel callers only.
3. *Elegance?* One release path, shared with `VirtualIo` slots.
4. *Performance?* The interrupt handlers' lookup stays as it was. `script/fastpath-footprint`
   reports no change.
5. *What fails if wrong?* A refused driver prints and does not start, or polls.
6. *Tests?* `sched::tests::a_second_bind_on_a_held_line_is_refused_and_the_first_driver_still_receives`.
7. *Names?* `InterruptLineHeld`, `own_interrupt` and `retire_interrupt_driver`, all provisional.

## A concrete example

On the aarch64 test leg the virtio-rng and the virtio-net PCI functions swizzle onto one INTx line.
The kernel wires the entropy service once, for the boot. Had it bound that line, the kernel would
have refused every net test after it. On a shared INTx line it now routes the service no interrupt,
and the service polls the used ring, which it already read before blocking. The net driver binds the
line, owns it, and gives it back when the test reclaims its region, so the next net test binds it
again.
