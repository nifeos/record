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

What drives it: the network bench on xenon, which drains 100 MiB from a wired peer at
532.6 Mbit/s on a gigabit link while `net_stack` yields two million times and never sleeps. What it saves: the hart that spin holds for as
long as `net_stack` serves a socket call, on every machine with an `e1000e`.

Reuse: the kernel's own interrupt delivery, which already reaches user-space drivers (below), and
the crate's register map. The interrupt cause, throttling, mask-set and mask-clear registers are
already named in `partsfoundry/e1000e_ethernet`'s `src/registers.rs`. No third-party crate fits a driver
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

The evidence is the bench's receive trace, run on xenon's I219-LM (`8086:15e3`) on
2026-11-28 (UTC) with the peer, 192.168.8.206:9494, on a wired port. Its console log has sha256
`b5550073aa369d124fbea2af6efebe6bc5ce9b398fc840ac6307d3febe70ac23` and is on its way into nife's
`bench/xenon-2026-11-28/`:

```
network-bench: timing    : at the lease, RCTL 0x04008002 RDTR 0x0 RADV 0x0 RXDCTL 0x00010000 ITR 0x0 IMS 0x0
network-bench: transfer  : 104857600 bytes in 1.574 s = 532.621 Mbit/s
network-bench: per poll  : n 71213, mean 1, p50 <= 1, p90 <= 1, p99 <= 1, max 10 frames | 1:71116 2:4 4:42 8:51
network-bench: yield     : n 2087156, mean 0, p50 <= 0, p90 <= 1, p99 <= 1, max 160 us | 0:1642422 1:444700 128:34
network-bench: sleep     : none
network-bench: frames    : after the transfer, received 71842 good, transmitted 35759 good, 0 CRC errors, 0 missed
```

So each poll took one frame, and the wait between frames was 2,087,156 yields over a 1.574 s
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
- aarch64 without an ITS, and riscv64 with a PLIC. `alloc_msi_vector` answers `None`, and the function takes its INTx line
  through the bus 0 swizzle. `sched::bind_interrupt` stores one rendezvous per intid, and the test
  legs already put a driver on every line (`notes/entropy.md`). Milestone 1065 (MSI replaces the
  interrupt lines on aarch64 and riscv64) lifts both where the machine has an ITS or the AIA.

So nothing here needs a new kind of capability. The e1000e function is the one PCI NIC the kernel
never routes.

## Where the work splits

- `partsfoundry/e1000e_ethernet`, merged there by calef and then pinned by nife. The receive delay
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
  port keeps `poll_without_interrupt` and `network_stack::polled_wait`, and so does the e1000e on
  aarch64 without an ITS and riscv64 with a PLIC (*Parity*, below).

## Who reads the cause register

Every interrupt register on this device sits on BAR0's page 0: ICR at `0x00c0`, ITR at `0x00c4`,
the mask-set register at `0x00d0`, the mask-clear register at `0x00d8`. The kernel keeps page 0
from `net_stack` by design, since it also holds `CTRL` (reset), the NVM interface and MDIO to the
PHY (`notes/e1000e.md`, "What the server holds"). RDTR and RADV sit on the receive queue page,
which `net_stack` holds.

Reading ICR is what clears a cause, and with MSI the device sends its next message only after the
pending causes clear. xenon's I219 holds its next message back that way, and one read clears every
cause, as the interrupt probe measured on 2026-11-28 (UTC). Under QEMU the first cause still
raises a pair of messages unread (`notes/e1000e.md`, "What acknowledges an MSI"). So the process that waits must have ICR read on its behalf, or read it itself. Three
shapes, each changing either an existing method's behavior or a grant:

1. Recommended: `net_stack` holds page 0 read-only, a third device page beside the two queue pages.
   A read clears ICR and cannot reset, repoint or reprogram anything, since every dangerous
   register on the page takes a write. Bring-up sets ITR and the mask once, and nothing in
   `net_stack` writes either. It survives milestone 1062 (the device control planes leave the
   kernel) step 1 unchanged, because the control process grants the same read-only page in the
   kernel's place. It needs a read-only device mapping, which nothing in the tree provides, so
   this milestone adds it. `MAP_INTO` maps a `DeviceFrame` read-only, still with device memory
   attributes, when the capability lacks `WRITE`, and refuses to remap a mapped page the way it
   does for a `PageFrame`.
2. The kernel reads ICR for this device inside `ACKNOWLEDGE`. No new grant, but a device-specific
   step in a generic method, and it moves to the control process at 1062 step 1, so nife builds it
   twice.
3. The 82574L's MSI-X auto-clear. QEMU's `e1000e` would need no ICR read, but the auto-clear
   register is on page 0 too and xenon's I219 has no MSI-X, so xenon still needs 1 or 2. It
   would give QEMU and silicon different paths, which the gate below refuses.

Ruled 2026-11-28 (UTC): option 1. `net_stack` holds BAR0 page 0 read-only as a third device
page and reads ICR itself.

## Parity

QEMU attaches an `e1000e` on every runner, so §19 (architectural parity is a tenet) asks for all
three architectures. On x86_64 the work above is the whole of it. On aarch64 with an ITS and
riscv64 with the AIA, milestone 1065 gives the e1000e a vector of its own. On aarch64 without an ITS
and riscv64 with a PLIC its INTx line is one another driver already binds, and the kernel refuses a
second bind, so it polls.

Ruled 2026-11-28 (UTC): exit criterion 3 waits on milestone 1065, and this milestone reaches
PARTIAL when the x86_64 and xenon criteria pass. Where the kernel routes no vector, `net_stack` keeps
`poll_without_interrupt` for the e1000e, and its `BUGS` says so.

## Collisions

- Milestone 811 (the boot services leave the kernel): its table lists e1000e's two queue pages as
  a `DeviceFrame` grant, and the lane `lane/811-device-frame-run` (nifeos/record#104) is building
  the `DeviceFrame` page count. This milestone adds the read-only `DeviceFrame` mapping and a
  read-only page 0 beside the two queue pages, and 811's grants carry both. 811's step 6 also moves the starter in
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
2. The crate change in `partsfoundry/e1000e_ethernet`, as listed under *Where the work splits*, and nife's
   pin bumped to it.
3. The kernel's routing and bring-up writes, the slot 1 grant, and the acknowledgement the ruling
   chose.
4. `net_stack`'s wait. The bench's receive trace gains an `interrupt` line counting wakes by
   interrupt and by timer, and the timer deadlines smoltcp asked for, beside `yield` and `sleep`.
5. On aarch64 with an ITS and riscv64 with the AIA, the same wait.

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
3. Criterion 1 holds on aarch64 with an ITS and riscv64 with the AIA.
4. On xenon, the bench's transfer is at least 532.6 Mbit/s, the polled rate of 2026-11-28, with
   the same wired peer and the same 100 MiB.
5. No missed frames: the bench's `frames` line reads `0 missed` after the transfer, on xenon and on
   each QEMU leg.
6. The `timing` line prints the ITR, RDTR, RADV and mask values the crate states, and none is 0
   unless the crate's doc comment says why.
7. nife's `bench/` holds the console log, and the `BUGS` lines that say "Polled" (the
   crate's README, `components/src/e1000e_transport.rs`, `kernel/src/user/e1000e_service.rs`,
   `notes/e1000e.md`) say what is true after it.

## Follow-on

- **Milestone 1065.** MSI on aarch64 and riscv64, which exit criterion 3 rests on (steps 2 and 3, built).
- **Milestone 804.** The link-change interrupt, which this milestone leaves masked.

## BUGS

- One I219 has shown how its MSI is acknowledged and which capabilities it offers: xenon's
  I219-LM. No other generation has.
- Under QEMU, a message count cannot show that `net_stack` waits on its interrupt, since the
  first cause raises a pair unread. The x86_64 gate reads the signals left pending on the stack's
  interrupt endpoint instead.

## Index row

The `e1000e` driver polls: on xenon, 2 million yields and no sleep to drain 100 MiB at
532.6 Mbit/s from a wired peer, one frame per poll, with every interrupt masked. The kernel already delivers interrupts to user-space
drivers, so this routes the NIC's MSI, sets moderation on purpose, and has `net_stack` sleep on it.
`net_stack` reads the cause register through a read-only page 0, a mapping this milestone adds.
aarch64 with an ITS and riscv64 with the AIA take the same wait, through milestone 1065.
