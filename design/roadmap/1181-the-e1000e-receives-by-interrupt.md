---
status: NOT-STARTED
raised: 2026-11-28
milestone_dependencies: 494
decision_dependencies: none
machine_requirements: x86_64 PC with an Intel I219 and a wired network
specific_machine: xenon (the polled baseline this milestone must match came from it)
needs_person: yes
---
# 1181. The `e1000e` driver waits on a receive interrupt instead of polling

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1181-1182-e1000e-interrupts-and-speeds`.)*

Ruled 2026-11-28 (UTC): calef raised this milestone and promoted it, ready to launch.

What drives it: the network bench on xenon, which drains 100 MiB at 36.2 Mbit/s on a gigabit link
while `net_stack` yields tens of millions of times. What it saves: the hart that spin holds for as
long as `net_stack` serves a socket call, on every machine with an `e1000e`.

Reuse: the kernel's own interrupt delivery, which already reaches user-space drivers (below), and
the crate's register map. The interrupt cause, throttling, mask-set and mask-clear registers are
already named in `partsfoundry/e1000e`'s `src/registers.rs`. No third-party crate fits a driver
split across nife's kernel and `net_stack`, so this lane searched only the tree.

## The gap

The receive path polls, and the kernel brings the device up with every interrupt masked.

- `kernel/src/e1000e.rs`'s bring-up writes `u32::MAX` to the mask-clear register, reads the cause
  register once, and never writes ITR, RDTR or RADV.
- `kernel/src/pci.rs`'s `find_e1000e_device` routes no interrupt for the function, and
  `kernel/src/user/e1000e_service.rs` leaves `net_stack`'s slot 1 (the `Interrupt`) empty.
- In `net_stack`, `components/src/nic_wait.rs` sends `Nic::Gigabit` to `poll_without_interrupt`.
  Within a scheduler tick of the last frame it yields; after that it sleeps to smoltcp's next timer
  or `e1000e_transport::POLL_MILLISECONDS`, rounded up to a tick.

The evidence is nifeos/nife#4167's receive trace, run on xenon's I219-LM (`8086:15e3`) on
2026-11-28 (UTC) in the same boot as nifeos/nife#4168's link check
([its console](https://github.com/nifeos/nife/pull/4168#issuecomment-7243420929)). The log is
`bench/xenon-2026-11-28/receive-trace-run.log`, which nifeos/nife#4179 commits:

```
network-bench: timing    : at the lease, RCTL 0x04008002 RDTR 0x0 RADV 0x0 RXDCTL 0x00010000 ITR 0x0 IMS 0x0
network-bench: transfer  : 104857600 bytes in 23.167 s = 36.208 Mbit/s
network-bench: per poll  : n 71268, mean 1, p50 <= 1, p90 <= 1, p99 <= 1, max 10 frames | 1:71078 2:77 4:101 8:12
network-bench: yield     : n 38359174, mean 0, p50 <= 0, p90 <= 1, p99 <= 1, max 1185 us | 0:30192782 1:8165945 128:444 512:2 1024:1
network-bench: sleep     : none
network-bench: frames    : after the transfer, received 71851 good, transmitted 35778 good, 0 CRC errors, 0 missed
```

So each poll took one frame, and the wait between frames was 38,359,174 yields over a 23.2 s
transfer, with no sleep at all.

## What reaches a user-space driver today

The capability exists. The virtio transports, the xHCI driver and the entropy driver
hold an `Interrupt`. `WAIT` blocks until the line or vector fires, the kernel masks it, and
`ACKNOWLEDGE` unmasks it once the driver has quieted the device. `net_stack` already waits this
way over virtio-net: `wait_for_nic` blocks on `INTERRUPT` (slot 1) with its retransmit timer bound
to the same notification, so a frame or one of smoltcp's deadlines ends the wait and the hart is
idle in between.

- x86_64. `function_interrupt` in `kernel/src/pci.rs` takes an MSI vector from
  `alloc_msi_vector`, and with `msi_fallback` set it takes plain MSI from a function that has no
  MSI-X. Milestone 242 (USB host and a keyboard that is not a UART) added that fallback for xenon's
  PCH xHCI, and its gate runs MSI with no MSI-X under QEMU to match.
- aarch64 and riscv64. `alloc_msi_vector` answers `None`, and the function takes its INTx line
  through the bus 0 swizzle. `sched::bind_interrupt` stores one rendezvous per intid, and the test
  legs already put a driver on every line (`notes/entropy.md`). Milestone 1065 (MSI replaces the
  interrupt lines on aarch64 and riscv64) lifts both.

So nothing here needs a new kind of capability. The e1000e function is the one PCI NIC the kernel
never routes.

## Where the work splits

- `partsfoundry/e1000e`, merged there by calef and then pinned by nife. The receive delay
  registers (RDTR at `0x2820`, RADV at `0x282c`) get names beside ITR. The moderation values
  become constants with their reasoning in the doc comment: the value of each of ITR, RDTR and
  RADV, and what latency and interrupt rate it buys at 1000 and 100 Mbit/s. The receive causes the
  driver enables become one constant. The simulator models a cause latching in ICR and clearing on
  read, so a host test can show the driver acknowledges every cause it enables. The README's
  `BUGS` line "One receive and one transmit queue, polled" narrows to what stays polled.
- nife's kernel. `find_e1000e_device` routes the function's interrupt with `function_interrupt`,
  `msi_fallback` set, as the xHCI starter does. Bring-up writes the crate's moderation values and
  sets the receive causes in the mask-set register, last, after it programs the rings.
  `e1000e_service` grants the `Interrupt` in slot 1.
- `net_stack`. `wait_for_nic` sends `Nic::Gigabit` down the interrupt path the virtio NIC already
  takes, and `e1000e_transport` acknowledges the device before `ACKNOWLEDGE`. radon's DesignWare
  port keeps `poll_without_interrupt` and `network_stack::polled_wait`.

## The open fork: who reads the cause register

Every interrupt register on this device sits on BAR0's page 0: ICR at `0x00c0`, ITR at `0x00c4`,
the mask-set register at `0x00d0`, the mask-clear register at `0x00d8`. The kernel keeps page 0
from `net_stack` by design, since it also holds `CTRL` (reset), the NVM interface and MDIO to the
PHY (`notes/e1000e.md`, "What the server holds"). RDTR and RADV sit on the receive queue page,
which `net_stack` holds.

Reading ICR is what clears a cause, and with MSI the device sends its next message only after the
pending causes clear. That is a reading of the 8254x lineage and of FreeBSD's `em` MSI handler, not
of Intel's I219 datasheet, and the lane checks it first, under QEMU and on xenon. If it holds, the
process that waits must have ICR read on its behalf, or read it itself. Three shapes, and each
changes either an existing method's behavior or a grant, so the choice is calef's:

1. Recommended: `net_stack` holds page 0 read-only, a third device page beside the two queue pages.
   A read clears ICR and cannot reset, repoint or reprogram anything, since every dangerous
   register on the page takes a write. Bring-up sets ITR and the mask once, and nothing in
   `net_stack` writes either. It survives milestone 1062 (the device control planes leave the
   kernel) step 1 unchanged, because the control process grants the same read-only page in the
   kernel's place. It needs a read-only device mapping on a startup page, which is milestone 811
   (the boot services leave the kernel)'s grant surface, so it must agree with 811's `DeviceFrame`
   rights.
2. The kernel reads ICR for this device inside `ACKNOWLEDGE`. No new grant, but a device-specific
   step in a generic method, and it moves to the control process at 1062 step 1, so nife builds it
   twice.
3. The 82574L's MSI-X auto-clear. QEMU's `e1000e` would need no ICR read, but the auto-clear
   register is on page 0 too and the I219 has no MSI-X (recalled), so xenon still needs 1 or 2. It
   would give QEMU and silicon different paths, which the gate below refuses.

Steps 1 and 2 of the work proceed before the ruling; step 3 waits for it.

## Parity

QEMU attaches an `e1000e` on every runner, so §19 (architectural parity is a tenet) asks for all
three architectures. On x86_64 the work above is the whole of it. On aarch64 and riscv64 the
e1000e takes an INTx line another driver already binds, and with one rendezvous per intid the
second bind takes the line from the first, which is a hang. Until milestone 1065 lands, those two
legs cannot wait on the e1000e's interrupt without breaking another driver.

The second fork for calef, recommended first: exit criterion 3 waits on milestone 1065, and this
milestone reaches PARTIAL when the x86_64 and xenon criteria pass. Until then `net_stack` keeps
`poll_without_interrupt` for the e1000e on aarch64 and riscv64, and its `BUGS` says so. The other
way lists 1065 as a dependency of the whole milestone, which holds the x86_64 work behind 1068's
interrupt remapping as well.

## Collisions

- Milestone 811 (the boot services leave the kernel): its table lists e1000e's two queue pages as
  a `DeviceFrame` grant, and the lane `lane/811-device-frame-run` (nifeos/record#104) is building
  the `DeviceFrame` page count. Fork option 1 adds a read-only page to the same grant, so it lands
  after that change or with its rights. 811's step 6 also moves the starter in
  `kernel/src/user/e1000e_service.rs`, which this milestone edits; whichever lands second carries
  the slot 1 grant across.
- Milestone 1062 (the device control planes leave the kernel) step 1 moves bring-up, and so the
  moderation and mask writes, to the userspace control process. This milestone puts them in the
  crate, so the move takes them unchanged.
- Milestone 1180 (the boot takes its DHCP lease when it comes) changes the progenitor's boot order
  and leaves `net_stack`'s lease loop to wait as it does. That loop waits through `wait_for_nic`,
  which this milestone changes, so 1180's test of a DHCP server that answers late must still pass
  on smoltcp's retransmit timer, which the interrupt path keeps bound to the same notification.
  They share no file, and either may land first.
- Milestone 804 (the I219 reconfigures its PHY when link comes up): its option 2 wants the
  link-change cause. That needs page 0 writes and the PHY, which `net_stack` must not have, so this
  milestone enables receive causes only and leaves the link-change cause masked.

## The work, in order

1. Measure the acknowledgement. Under QEMU, enable the receive causes and route the vector, then
   count messages with and without an ICR read between them. Record the answer in
   `notes/e1000e.md` and bring the fork above to calef with it.
2. The crate change in `partsfoundry/e1000e`, as listed under *Where the work splits*, and nife's
   pin bumped to it.
3. The kernel's routing and bring-up writes, the slot 1 grant, and the acknowledgement the ruling
   chose.
4. `net_stack`'s wait. The bench's receive trace gains an `interrupt` line counting wakes by
   interrupt and by timer, and the timer deadlines smoltcp asked for, beside `yield` and `sleep`.
5. On aarch64 and riscv64, once milestone 1065 has landed, the same wait.

## Done when

1. A QEMU system test on x86_64 runs milestone 30 (the network stack as a confined component)'s
   DHCP and TCP gates over the `e1000e` with the interrupt granted, and fails if `net_stack` takes
   `poll_without_interrupt` for it. Where QEMU can attach its `e1000e` without MSI-X, the gate
   runs MSI alone, to match the I219, as milestone 242's gate does; if it cannot, the block says so.
2. The CPU does not spin while `net_stack` waits. The bench's receive trace on xenon measures it
   in two spans: the 100 MiB transfer, and a 10 s window after it with a RECEIVE pending on the open
   connection and nothing sent. `yield` reads `none` in both. In the idle window the `interrupt`
   line counts no more timer wakes than smoltcp's own timers asked for (its `poll_delay`, which
   step 4's line prints beside them).
3. Criterion 1 holds on aarch64 and riscv64 (after milestone 1065).
4. On xenon, the bench's transfer is at least 36.2 Mbit/s, the polled rate of 2026-11-28, with the
   same peer and the same 100 MiB.
5. No missed frames: the bench's `frames` line reads `0 missed` after the transfer, on xenon and on
   each QEMU leg.
6. The `timing` line prints the ITR, RDTR, RADV and mask values the crate states, and none is 0
   unless the crate's doc comment says why.
7. nife's `bench/` holds the console log, and the `BUGS` lines that say "Polled" (the
   crate's README, `components/src/e1000e_transport.rs`, `kernel/src/user/e1000e_service.rs`,
   `notes/e1000e.md`) say what is true after it.

## Follow-on

- **Milestone 1065.** MSI on aarch64 and riscv64, which exit criterion 3 waits on.
- **Milestone 804.** The link-change interrupt, which this milestone leaves masked.

## BUGS

- That the driver must read ICR before the next MSI comes from the older datasheets and FreeBSD.
  That the I219 has MSI and no MSI-X this block recalls. Step 1 checks both.
- xenon's PCI survey prints the function's id and class, not its capability list, so nobody has
  read from the machine which interrupt capabilities the I219 offers.

## Index row

The `e1000e` driver polls: on xenon, 38 million yields to drain 100 MiB at 36.2 Mbit/s, one frame
per poll, with every interrupt masked. The kernel already delivers interrupts to user-space
drivers, so this routes the NIC's MSI, sets moderation on purpose, and has `net_stack` sleep on it.
Two forks wait on calef: who reads the cause register that only page 0 holds, and whether aarch64
and riscv64 follow once milestone 1065 lands.
