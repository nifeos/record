---
status: NOT-STARTED
raised: 2026-10-07
promoted_from: usb-mass-storage
milestone_dependencies: 163, 242
decision_dependencies: 260, unwritten
machine_requirements: an x86_64 PC with an xHCI controller behind an IOMMU and a USB mass-storage device, and a JH7110 board with a USB drive on its VL805 ports
specific_machine: radon (the booted system's storage target under §260)
needs_person: yes
---
# 859. A USB mass-storage driver: bulk-only transport and SCSI, as a confined server

*(The title and slug are provisional.)*

§260 (radon's block server serves a USB drive) is why this exists: the architect ruled that the
booted system's storage on radon is a USB drive, and accepted that it is more work than the
alternatives. Nothing else in `design/roadmap/` owns mass storage. Milestone 618 (USB keyboards
behind the console) leaves it out, and milestone 242 (USB host and HID) built the controller driver
and the keyboard only. Milestone 53 (the board's own peripherals) waits on this one, and milestone
140 (mount a drive this system did not create) defers its step 8, a stick inserted after boot, to
it.

## The destination

A USB stick or drive, on any of the three architectures, is a disk that the rest of the system reads
through the block protocol and nothing else. Concretely:

- A confined EL0 server speaks the block protocol (`file_system_contract::block`, interface 14) to
  one client, as the NVMe and virtio block servers do: read, write, size, flush and logical block
  size, `TRANSFER_BLOCKS` pages per request, errors as `service_error` codes. A caretaker or a
  filesystem above it cannot tell it from the NVMe server.
- It reaches the device through bulk endpoints only. A USB host server owns the xHCI controller,
  enumerates, drives hubs and builds every transfer request block. The mass-storage server holds the
  bulk IN and bulk OUT endpoints of the one interface the host server gave it, a window of DMA
  memory, and the control requests its class defines. It cannot touch the controller's registers,
  its rings or another device. It reaches the host server through the transfer interface of door 2
  below.
- The bulk-only transport (BOT) 1.0 carries commands: a 31-byte command block wrapper, a data stage,
  a 13-byte command status wrapper. `partsfoundry/universal_serial_bus_host`'s `mass_storage` module
  already finds the interface (class 8, subclass 6, protocol 0x50), builds the two class requests
  and the wrapper, and checks the status for length, signature, tag, status and residue. The
  transaction itself (which stage follows which, what a stall or a bad status leads to) joins it as
  a pure state machine.
- The SCSI transparent command set, as a USB stick implements it: INQUIRY, TEST UNIT READY, REQUEST
  SENSE, READ CAPACITY (10) and (16), READ and WRITE (10) and (16), MODE SENSE for the write-protect
  bit, SYNCHRONIZE CACHE. A sans-I/O crate builds every command block and parses every reply
  totally, with Kani bounding each parser, because every byte is the device's to choose.
- Error and reset recovery follow the bulk-only specification's section 5.3.4, its figures 1 and 2,
  and the thirteen cases of section 6.7. A stalled data stage clears that endpoint and reads the
  status. A failed status reads sense. A phase error, a bad signature, a bad tag or a status that
  never comes triggers the reset: the class reset, then clear-halt on bulk IN, then on bulk OUT. A
  reset that fails escalates to a port reset by the host server. No sequence of device replies
  wedges the server or reaches past its window.
- QEMU proves it with `-device usb-storage` behind `qemu-xhci` on aarch64, riscv64 and x86_64. A
  sector write and read round-trip through the block protocol. The server refuses a hostile device
  (wrong tag, wrong signature, short data, a stall in every stage, a residue larger than the
  transfer) without wedging. A test falsifies the confinement claim, as milestone 1218 (the USB
  driver cannot aim its controller outside its region) does for the keyboard driver.
- On silicon, a drive on xenon behind its IOMMU, then radon's drive behind the VL805 once
  milestone 163 (the JH7110's PCIe root complex) lands, which is what §260 asks for.

Out of scope: USB Attached SCSI (UAS), whose drives fall back to BOT; the control/bulk/interrupt
transport (CBI), which only floppy drives use; the UFI and ATAPI command sets. Each waits for a
device that needs it.

## Prior art, and what to take

Read for this milestone: OpenBSD's `sys/dev/usb/umass.c`, `umass_scsi.c`, `umass_quirks.c`,
`sys/scsi/sd.c` and `scsi_base.c`; FreeBSD's `sys/dev/usb/storage/umass.c`,
`sys/cam/scsi/scsi_da.c`, `sys/dev/usb/quirk/usb_quirk.c` and `sys/dev/usb/usb_msctest.c`; NetBSD's
`sys/dev/usb/umass.c`, `umass_scsipi.c` and `sys/dev/scsipi/sd.c`; Redox's `usbscsid`; Fuchsia's
`usb-mass-storage` driver and `lib/scsi`; the `cotton-scsi` and `scsi` crates. Licenses: OpenBSD's
and NetBSD's `umass` and `sd` are the NetBSD Foundation's two-clause license; OpenBSD's
`scsi_base.c` carries an advertising clause, so this milestone reads it for facts only; FreeBSD's
files are BSD-2-Clause; Redox's are MIT; Fuchsia's are BSD-style; `cotton-scsi` is CC0. Linux's
`usb-storage` is GPL and is a cross-check for facts, never a source.

- The transport machine is OpenBSD's. `umass.c` runs the bulk-only transaction as an explicit state
  machine over the states of the specification's figures 1 and 2 and section 6.7 (command, data,
  data-stall clear, status, status-stall clear, second status, reset). Its choices are the right
  ones and this milestone takes them. A failed wrapper send resets. A stalled data stage clears that
  endpoint and goes on to the status. A failed status read clears bulk IN and retries once, then
  resets. A bad signature, a bad tag, an undefined status or a phase error resets. Its reset ignores
  the errors of its three steps so that it cannot loop, and NetBSD's is the same code. Where we
  differ: OpenBSD's machine is callbacks inside the transfer completion path; ours returns the next
  action to its caller, so a proof and a test can drive it without a controller.
- Quirks: FreeBSD's probe, with OpenBSD's three wire quirks. FreeBSD's `usb_quirk.c` holds about 358
  mass-storage entries, the most common being "skip SYNCHRONIZE CACHE", "no INQUIRY", "no Get Max
  LUN", "ignore the residue" and "no TEST UNIT READY". `usb_msctest.c` finds most of them at attach
  by trying the command and watching it fail, rather than trusting a table. OpenBSD carries only
  three quirks at the wire (a wrong status signature, a wrong status tag, an untrustworthy residue)
  and learns the residue one at runtime, when INQUIRY's residue equals its length. This milestone
  takes the probe and the three wire quirks, and no vendor table: a table means maintenance without
  end, and the probe already covers what it lists.
- The disk layer is OpenBSD's `sd.c`. Attach issues TEST UNIT READY (retried while the medium
  becomes ready) and READ CAPACITY. It asks READ CAPACITY (16) first only when the device claims a
  newer SCSI version than SPC-2, and otherwise asks (10) and escalates when (10) answers 0xffffffff.
  MODE SENSE's write-protect bit makes the disk read-only. The driver skips SYNCHRONIZE CACHE on a
  device that refuses it. FreeBSD's `scsi_da.c` makes the same choices with more machinery.
- The command set is a library, separate from the transport. OpenBSD's `sys/scsi`, NetBSD's `scsipi`
  and Fuchsia's `lib/scsi` each serve several transports (USB, virtio-scsi, UFS) from one command
  layer. So the SCSI commands go in their own sans-I/O crate, not in the USB host crate. No crate on
  crates.io fits: nobody has maintained `scsi` since 2019, and `cotton-scsi` is async, brings its
  own transport trait and two dependencies, and proves nothing about its parsers.
- The class driver is its own process, as in Redox. Redox's `xhcid` owns the controller and serves
  each port as a scheme; `usbscsid` is a separate daemon that opens its device's endpoints through
  it. Fuchsia's mass-storage driver calls the USB device driver's request queue through Banjo, an
  in-process interface, so the two share a driver host; that is the linked-in shape. Fuchsia's
  cross-process shape is the newer `fuchsia.hardware.usb.endpoint` protocol, whose client registers
  its buffers once (`RegisterVmos`) and then queues batches of requests (`QueueRequests`). The BSDs
  keep the split inside one kernel. OpenBSD and NetBSD use pipes (`usbd_open_pipe`, `usbd_transfer`,
  `usbd_abort_pipe`); FreeBSD's usbdi(9) sets up transfers per endpoint (`usbd_transfer_setup`,
  `usbd_transfer_start`, `usbd_xfer_set_stall`). Redox's reset recovery is incomplete (its source
  comments out several of its clear-halt calls); this milestone does not follow it there.

Reuse: this milestone takes no crate. It extends `universal_serial_bus_host`, and it considered and
refused `scsi` and `cotton-scsi` for the reasons above; `usbd-storage` and the other crates.io hits
are the device side of the protocol or tied to another USB stack.

## Provisional rulings (two-way doors, the maintainer's)

- A medium that is absent or a device that is gone answers `InputOutputError`. No new
  `service_error` code; a consumer that needs to tell them apart brings that as a door.
- A write-protected medium refuses writes with `ReadOnlyFilesystem`.
- Logical unit 0 only. A device reporting more logical units serves its first; one server per
  logical unit is in `BUGS`.
- The driver probes quirks at attach, and keeps no vendor table.
- The bulk-only transaction state machine goes into `universal_serial_bus_host`'s `mass_storage`
  module, which is pre-release, as pure computation.
- nife's `crates/` holds the SCSI command crate under a provisional name. It leaves for its own
  partsfoundry repository only through the usual review, once a second transport or a second user
  exists.

## One-way doors (the architect's)

All four doors are ruled, each on 2026-12-08 (UTC). The rulings, with their background, are in
[the doors appendix](0859-usb-mass-storage/doors.md).

1. A USB host server owns the xHCI controller, and one confined process serves each claimed
   interface (door 1).
2. The class driver's transfer interface declares its slots at setup, and is interface id 27
   (door 2).
3. A device that arrives after boot is announced by block roster version 2, with a doorbell, two
   copies and an attach number per entry (door 3).
4. On a machine without an IOMMU the host server is refused unless a bench-proof board constant
   and an owner-only opt-in exist (door 4).

## Proposed constraint: the host driver is its own library crate

Proposed 2026-12-29 (UTC), not ruled. No step or door of this milestone changes until the architect
rules.

The reuse question comes first. Under §46 (we take what meets our bar, and write with a reason)
nife takes a crate that meets the four-part bar and contributes upstream to one that falls short. It
writes its own only for a reason stated in the milestone's `Reuse:` line. The candidate is
`crab-usb`, which the `Reuse:` line above does not weigh. That comparison is outstanding. The
constraint below applies only if it ends in writing our own.

The constraint: the reusable part of the USB host server is a separate library crate in
partsfoundry, a USB host driver whose first back end is xHCI. It sits on top of
`universal_serial_bus_host` (the chapter 9 protocol, for any controller), and its xHCI back end on
top of `extensible_host_controller_interface` (the xHCI logic). Neither crate takes in the driver's
code, and the two do not merge. Step 1's pure state machine still goes into
`universal_serial_bus_host`.

- The new crate holds controller reset, the rings, enumeration, hubs, and control, bulk and
  interrupt transfers. Its caller supplies register access, DMA memory, a clock and a way to wait
  for interrupts.
- Its interface leaves room for controllers other than xHCI and for isochronous transfers. calef
  expects both (2026-12-29 UTC): "I'm sure we will be adding EHCI, DWC2, webcams and USB audio."
  That is an expectation, not a ruling, and it adds nothing to this milestone's scope.
- nife's process confinement and wire formats stay in nife and out of the crate's interface. That
  includes interface 27, the transfer interface of door 2.
- Why a separate crate: outside users need a working host driver, not only the protocol layer. A
  merge would tie the protocol crate to xHCI and mix proven pure logic with hardware access. This
  milestone gives the crate a real user, and a second device type beyond keyboards.
- The crate's name is open, and is the architect's.
- Before it publishes, a keyboard, a hub and a storage stick have run on real hardware through it,
  and `extensible_host_controller_interface` is on crates.io
  (partsfoundry/extensible_host_controller_interface#69).

Open questions:

1. Does §46 favor taking `crab-usb` over writing this crate? The comparison is outstanding, so this
   text gives no answer. What it starts from: version 0.12.1 (Apache-2.0) is a `no_std` host stack
   that needs an allocator. It has xHCI, EHCI and DWC2 back ends, hub support and all four transfer
   types, and no mass-storage class (source read 2026-12-29 UTC at `rcore-os/tgoskits@33ced40b9`).
2. How cleanly does the existing logic separate? A first reading of nife at `cdaf54df6` finds the
   decisions mostly separate and the hardware access not:
   - `usb_control_transfer.rs` is pure and depends on nothing of nife's, though it builds xHCI
     blocks, so it belongs to the xHCI back end. `usb_hub_bring_up.rs` is pure too, but it reports
     failures in nife's `BringUpStep` codes and mixes hub plans with xHCI contexts.
   - `usb_keyboard_driver` needs the real work. Its ring, reset and enumeration code reaches the
     mapped windows and the clock directly, takes its memory layout and error codes from
     `driver_process_contract`, and shares one `Host` with the keyboard. Its event routing and hub
     walk both ask whether a keyboard is served.
   - `usb_host_prober` carries a second, polled copy of that register and ring code, and adds bulk
     endpoints. One crate would replace both copies.
   - `usb_transfer_service` is the server's side of interface 27, so it stays in nife.

## Steps

1. The bulk-only transaction state machine, in `universal_serial_bus_host`: the states of the
   specification's figures 1 and 2 and section 6.7, the reset recovery plan of section 5.3.4, the
   three wire quirks, Kani bounding every transition. No door.
2. The SCSI command crate, in nife's `crates/`: builders for every command above, total parsers for
   INQUIRY, READ CAPACITY (10) and (16), fixed and descriptor sense data and MODE SENSE's header,
   with Kani harnesses and host tests. No door.
3. The host and class split of milestone 242's driver: the keyboard becomes the first class driver
   of the host server, unchanged in behavior, calling the interface of door 2.
4. The transfer interface in moho_abi as door 2 rules it, and the host server serving it.
5. The mass-storage server under QEMU on three ISAs: attach and probe, the block protocol, recovery,
   the hostile-device suite and the confinement test. Waits on steps 1 to 4.
6. A stick after boot, with step 8 of milestone 140 (mount a drive this system did not create).
   It builds the version 2 roster of door 3.
7. xenon: a drive read and written on silicon. Needs a person at the bench.
8. radon: the booted system's drive, per §260. Waits on milestone 163, and runs under door 4's opt-in.

## Parity (§19 (architectural parity is a tenet))

The transport machine and the command crate are architecture-neutral and host-tested. The server
ships on all three architectures, and QEMU's `usb-storage` proves it on each. xenon (x86_64) is the
first silicon; radon (riscv64) follows behind milestone 163; aarch64 stays under QEMU until a board
with a USB host is on the bench.

## BUGS

- Logical unit 0 only.
- No UAS, no CBI, no UFI or ATAPI command set.
- No vendor quirk table: a device that fails in a way the attach probe does not detect is not
  served.

## Index row

The driver that turns a USB port into a disk. radon's storage target is a USB drive (§260), and
xenon and the live stick want one too. Bulk-only transport and SCSI, as a confined server on all
three architectures, above a host server that owns the controller.
