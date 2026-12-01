---
status: DECIDED
raised: 2026-12-01
decided: 2026-12-01
ratified_by: calef
---

# 334. One driver holds an interrupt line

*The merge queue mints this section's number; 334 holds the place until then.*

Milestone 1065 (MSI replaces the interrupt lines on aarch64 and riscv64) raised this section. Its
step 1 carries a ruling of 2026-11-11 (UTC), and a ruling of 2026-12-01 (UTC) ordered that step
built alone. nifeos/nife#4273 builds it.

Decided 2026-12-01 (UTC): option A is the rule for step 1, and a held line comes free when the
thread that owns it leaves the thread table. Option E, a region-backed `Interrupt` object for the
line, is a later step of milestone 1065, and it replaces A when built.

## The rule

- `sched::bind_interrupt(intid, ep)` returns `Result<(), InterruptLineHeld>`. It refuses, and
  changes nothing, when a rendezvous other than `ep` holds the route for `intid` and that rendezvous
  still exists. The error names the line and the rendezvous that keeps it. The first driver keeps
  its line and keeps receiving its interrupts.
- A bind that repeats the same rendezvous names no second driver, and the kernel allows it.
- A line binds again once either of two things happens:
  - its owner leaves the thread table. The spawner names the owner: after `spawn` returns the new
    thread's id, it calls `sched::own_interrupt_line(intid, ep, driver)`. That call checks under the
    scheduler's lock that the route still leads to `ep`, that `ep` exists and that no other live
    thread owns it. A driver already gone by then has its route cleared on the spot, so no window
    exists in which a driver runs unowned. `Threads::remove` clears every route its thread owns, so
    a driver that exits, dies to a kill or loses its region gives its line back by that one path.
  - its rendezvous dies. A route to a name that no longer resolves holds nothing.
- A route with no owner, to a rendezvous in the kernel's own chunk, holds its line for the boot. A
  boot-long service wants exactly that, and `virtual_io::bind_to_current_thread` already treats a
  device nobody binds the same way.
- A starter registers its device before it binds the line, and gives the line back when a later
  step fails, so no error path leaves a line held.
- The change touches no system call, no error code and nothing in `moho_abi`. The one new agreement
  between two binaries is the entropy service's spawn word `POLL_WITHOUT_INTERRUPT` (value 1), in
  `driver_process_contract::entropy`, which tells the service it has no line and must poll.

The name `InterruptLineHeld` is provisional, as is `own_interrupt_line`.

## The maintainer's provisional calls

Each of these is a two-way door the maintainer took on 2026-12-01 (UTC) to make step 1 safe to run.
None needs a ruling unless the architect wants one.

- **Masking a line with no route, on all three architectures.** An interrupt that arrives on a line
  with no route masks that line. aarch64 and x86_64 call `disable`; on riscv64 the handler keeps the
  claim, which masks the source the same way. The next driver follows its bind with its own
  `enable`. Without it a level-triggered device whose driver has gone fires again at every end of
  interrupt and starves the core. A route to a dead rendezvous already behaved this way before any
  release existed: the handler masks every routed line until its driver acknowledges, so the mask
  keeps that behavior once a release clears the route. On x86_64, `disable` masks only a
  level-triggered line at the I/O APIC; an edge line does not storm, so leaving it unmasked is safe.
  A level line still asserted when the next driver enables it reaches that driver once, as a stale
  wakeup the driver already tolerates.
- **`sched::retire_interrupt_driver(intid, driver)`.** It takes a line back from the driver its
  caller names and arms a kill on that driver. It refuses when `driver` does not own the line, so it
  never takes a line held for the boot or another PCI function's. The display wiring alone calls it,
  because there is one GPU and the kernel's next GPU driver replaces its last. A retired driver
  blocked on a rendezvous nothing signals never runs its kill and stays in the thread table; the
  code's BUGS section records that leak.
- **What a refused caller does.** It grants no `Interrupt` capability for the line, because
  `Interrupt::WAIT` follows the route and such a grant would receive the first driver's interrupts.
  It prints one line naming the line and the holder, and either fails visibly or, when its driver
  can poll, runs without the line. The entropy service and the e1000e driver poll; every other
  driver fails.

## A limit this rule does not close

An `Interrupt` capability names only its intid. `WAIT` receives on whatever rendezvous the line is
routed to now, and `ACKNOWLEDGE` unmasks the line. A copy can outlive its driver's route, in a
retired driver still alive or any thread granted one. That copy follows the line to its next driver
after a free and a rebind, and can take that driver's interrupts or unmask its line. Every
`Interrupt` capability today comes from the kernel, which grants it to the driver it spawns. One
copy does outlive its driver's route today. A GPU driver that the display wiring retires stays
alive and blocked, still holding the `Interrupt` capability for its line (38 on aarch64), after the
next GPU driver owns that line. Only the kill armed at its retirement keeps it from calling `WAIT`
again if it ever runs. The code records the limit in a BUGS section, and option E below closes it.

The sections below hold the analysis behind the rule.

## The question

`sched::bind_interrupt` stored one rendezvous per intid and overwrote whatever sat there. On aarch64
and riscv64 every PCI function takes one of four INTx lines. A second driver on a line therefore
took it from the first in silence, and the first then waited for interrupts that went elsewhere: a
hang, not an error. Milestone 1065's rule says the kernel refuses that bind until MSI lands. The
question was how a held line comes free again: A answers it now, and E follows as a later step.

## Is the premise true?

Yes, measured. With the refusal in place and nothing else changed, the QEMU legs refused binds on
all three architectures. The collisions were PCI functions sharing a swizzled INTx line, a
test-started driver still holding its line when the next test began, and one builder after another.
nifeos/nife#4273 lists each collision and how the kernel now handles it. Before the refusal, each of
those binds overwrote the route in silence.

## What the tree already does

This describes nife main at the commit nifeos/nife#4273 starts from.

- The route table is `INTERRUPT_ROUTES: [AtomicU64; 256]`, which every architecture's interrupt
  handler reads without a lock. It holds a rendezvous name and nothing about who bound it.
- Most drivers make their interrupt rendezvous with `create_rendezvous()` in the kernel's own chunk,
  and those never die. A rule of "the old rendezvous still exists" alone would hold a line for ever
  after its driver exited. A test that starts the same driver twice would then fail the second time.
- `virtual_io::bind_to_current_thread(vid)` already solves the same problem for a device's slot. The
  driver thread binds it, and `Threads::remove` releases it. A device nobody binds lives for the
  boot.
- `Interrupt::WAIT` and `ACKNOWLEDGE` look the route up by intid and check no rights.
- A capability is a value with no count of its copies. §16 (object revocation) chose region
  ownership and generational names over a capability derivation tree, so an object dies with its
  region, and no event in the kernel means "someone deleted the last copy of this capability".

## Prior art

We read each claim below in the source at the commit named.

- Linux (torvalds/linux@7d0a66e4bb9081d75c82ec4957c50034cb0ea449, v6.18). `request_irq` reaches
  `__setup_irq` in `kernel/irq/manage.c`. When the line already has a handler, it goes to `mismatch`
  and returns `-EBUSY` unless both the old and the new handler set `IRQF_SHARED` and agree on the
  trigger type. `free_irq` gives the line back, and a driver's teardown calls it. Separately,
  `kernel/irq/spurious.c` disables a line that went unhandled 99,900 times in 100,000 ("Disabling
  IRQ #%d"): Linux too masks a line nobody serves, though only after it has stormed.
- FreeBSD (freebsd/freebsd-src@8c9ce319fef765890ce518cab85d3a470b669849, release 14.3.0). An
  interrupt is a resource from `bus_alloc_resource(9)`. In `rman_reserve_resource_bound`
  (`sys/kern/subr_rman.c`), a request without `RF_SHAREABLE` that finds no free region returns NULL,
  and a shared request matches only a region with the same sharing flags. `bus_release_resource`
  frees it.
- seL4 (seL4/seL4@cd6d3b8c25d49be2b100b0608cf0613483a6fffa, 13.0.0). In `src/object/interrupt.c`,
  `IRQControl` `Get` on an active line fails with `seL4_RevokeFirst`. Deleting the final
  `IRQHandler` capability calls `deletingIRQHandler`, and then `deletedIRQHandler` sets the line
  inactive (`src/object/objecttype.c`). The kernel masks an inactive line that fires. A line whose
  handler has no notification prints "Undelivered IRQ", and the kernel masks it too, as it masks
  every delivered line until its driver acknowledges (outside RISC-V, where the claim does the
  same).
- Zircon (fuchsia.googlesource.com/fuchsia@d064d57c53219447f288fbe93675f0f164c7aed7). In
  `zircon/kernel/dev/pdev/interrupt/interrupt.rs`, registering a handler on a vector that has one
  fails with `ZX_ERR_ALREADY_BOUND`. An interrupt object's `on_zero_handles` calls `destroy`, which
  masks the vector and unregisters its handler (`zircon/kernel/object/interrupt_dispatcher.rs`), so
  closing the last handle frees the vector.

Where nife differs: all four refuse a second owner, as nife now does. Linux and FreeBSD free a line
by an explicit call; seL4 and Zircon free it when the last capability or handle goes. A nife driver
does hold an `Interrupt` capability, but that capability names only an intid, carries no ownership
and has no copy count, so its deletion is not an event the kernel sees. The owner record stands in
for the handle, and the release rides the thread removal that already frees a driver's `VirtualIo`
slot. Unlike Linux and FreeBSD, nife offers no opt-in sharing; milestone 1065 leaves shared lines
open, to build only if a board has no usable MSI controller.

## The options

How a held line comes free:

- **A. When the owning thread leaves the thread table** (built, the rule in force). The spawner
  names the owner, and thread removal clears its routes. Drivers that come and go bind again;
  boot-long services keep their lines.
- **B. Only when the old rendezvous dies, with no owner.** The smallest change. Every driver whose
  rendezvous lives in the kernel chunk holds its line for the boot, even after it exits. The test
  legs start the same drivers many times, so the kernel would refuse every start after the first.
  It lost because rebind after a driver exits would not work.
- **C. Whenever no thread blocks on the old rendezvous.** No owner table. A driver between two waits
  holds nothing, so a second bind could still take the line from a live driver. It lost because it
  reopens the race the refusal exists to close.
- **D. By an explicit `unbind_interrupt` each caller makes**, as Linux's `free_irq` and FreeBSD's
  `bus_release_resource` do. Every exit path, a kill and a reclaimed region included, would have to
  reach it, and the one that forgets leaks a line. It lost because nife already has the one path
  every exit takes.
- **E. When the line's `Interrupt` object dies**, the seL4 and Zircon shape. "When someone deletes
  the last capability" has no meaning in nife as it stands, because no copy count exists (§16). So
  the nife form makes the `Interrupt` capability name a kernel object retyped from a region, with a
  generational name. The line frees when its owner reclaims that region, and every stale copy goes
  stale by generation, which closes the limit above. Its costs come in three parts. The capability
  changes from naming an intid to naming an object, a change to the capability model (§10 (process
  model: capability-based, microkernel)). A driver that exits keeps its line until its owner
  reclaims the region, not at its exit. And boot-long services need an object in the kernel chunk.
  It lost for step 1, not on its merits: see question 7. A later step of milestone 1065 builds it.

## The decision, and the seven questions

A for step 1. E as a later step of milestone 1065, which replaces A.

1. *What else did we consider, and why did each lose?* B, C, D and E, each with its reason above.
2. *What does the tree already do?* `VirtualIo` slots free on thread removal, the path A shares.
3. *Prior art?* Above, read at pinned commits.
4. *Is the premise true?* Yes: the QEMU legs refused binds on all three architectures, above.
5. *What does each option cost, measured?* A adds `INTERRUPT_OWNERS`, 256 eight-byte words (2 KiB of
   `.bss`) beside the route table, and a counter. A boot with no owned line pays one load at each
   thread removal and a boot with one pays a scan of 256 words. The interrupt handlers' lookup stays
   as it was. `script/fastpath-footprint` on nifeos/nife#4273 measures the IPC round trip at 6,528
   bytes on aarch64, 4,914 on riscv64 and 7,114 on x86_64, every figure within its 5% drift band. B
   and C cost less code and fail on behavior, not cost. D costs a call on every exit path. E was not
   built; its cost is a new kernel object kind and a capability-model change.
6. *How reversible, and who has acted on it?* Kernel callers only. `bind_interrupt` has no
   user-mode caller, and no system call or `moho_abi` item changes, so moving from A to E later
   rewrites kernel code and nothing a program depends on.
7. *Would we still choose A if A and E cost the same?* Not clearly. E closes the stale-capability
   limit and matches seL4 and Zircon, and A does not. A frees a line at its driver's exit, where E
   waits for the region, and A needs no change to the capability model. So the choice of A for this
   step is partly about effort, and about scope. The 2026-12-01 ruling ordered step 1 alone, and
   MSI, in 1065's later steps, gives each function its own vector, which is where an `Interrupt`
   object would naturally live.

## A concrete example

On the aarch64 test leg the virtio-rng and the virtio-net PCI functions swizzle onto one INTx line.
The kernel wires the entropy service once, for the boot. Had it bound that line, the kernel would
have refused every net test after it. On a shared INTx line it now routes the service no interrupt,
and the service polls the used ring, which it already read before blocking. The net driver binds the
line, its spawner owns it for it, and the line comes back when the test reclaims the driver's
region, so the next net test binds it again.
