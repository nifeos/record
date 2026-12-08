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
140 (mount a drive this system did not create) defers its step 7, a stick inserted after boot, to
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

The maintainer brings each to the architect on its own, with its background, prior art, options and
a recommendation. No step builds past an unruled one. All four doors are ruled.

1. **How a class driver reaches the controller. Ruled A on 2026-12-08 (UTC).** A USB host server
   owns the xHCI controller, and one confined process serves each claimed interface. The host
   server alone writes transfer request blocks. A class driver holds only its endpoints and a window
   of the controller's DMA region, and does its transfers through the host server. The controller
   has one requester id, so the rings and every class driver's window share one IOMMU domain. The
   IOMMU keeps the controller inside that domain; the host server's window check, that each buffer
   a caller names lies inside the caller's window, keeps class drivers apart. A stick and a keyboard
   share one controller on xenon (milestone 242's BUGS: one controller, the first xHCI on the bus)
   and on radon behind the VL805, which is why the controller cannot go to one class driver.
   Milestone 773 (a live stick) asks for this split for its P1. Milestone 788 (Wi-Fi on a PC that
   has no Ethernet) asks only for bulk endpoints for its T1, and a CDC-ECM class driver needs the
   same split.
2. **The USB transfer interface. Ruled D on 2026-12-08 (UTC): slots declared at setup, in
   FreeBSD's style.**
   - Setup. A class driver's one setup call registers its window and declares up to 64 slots. Each
     slot fixes an endpoint of the caller's own interface (bulk or interrupt only), a range in the
     window's data pages and a maximum length. The host server checks every slot once, at setup,
     with an explicit overflow check on each range.
   - Requests. A request names only a slot index and a length. The host server checks that the
     index is below the declared count, that the slot is idle and that the length is within the
     slot's maximum. The slot index is the tag. A slot is idle or in flight, so no more than 64
     requests are ever outstanding and the completion ring cannot overflow. A doorbell call tells
     the host server that requests wait; a notification tells the class driver that completions
     wait.
   - Stalls. A stall completes the stalled slot with `STALLED`, and the host server cancels the
     slots still queued on that endpoint. The class driver asks the host server to clear the halt,
     which resets the endpoint on the controller and sends `CLEAR_FEATURE(ENDPOINT_HALT)`, then
     submits again. This is nife's own design: OpenBSD keeps its queue running after a stall.
   - The window. One control page, then 32 data pages; the host server never points a transfer at
     the control page. The control page holds four 4-byte indices at bytes 0 to 15 (request
     producer and consumer, completion producer and consumer), the request ring at bytes 64 to 575
     and the completion ring at bytes 576 to 1087. Each ring has 64 entries of 8 bytes. A request
     entry is a slot index, three zero bytes and a 4-byte length. A completion entry is a slot
     index, a status byte, two zero bytes and the 4-byte count of bytes moved. All other bytes are
     reserved and zero. The host server reads each index and entry once into its own memory, and
     refuses a producer index more than 64 ahead and any non-zero reserved byte.
   - Control transfers are synchronous calls against an allow-list: class requests to the caller's
     own interface or endpoints, with `wIndex` matching, and `GET_DESCRIPTOR` and `GET_STATUS`.
     Clearing a halt and changing an alternate setting are host-server operations. A vendor request
     is refused unless the caller holds every interface of the device, because the device decides
     what a vendor request does. A class request to the device or other recipient is always
     refused. Everything else is refused with `REFUSED`.
   - Status. One byte from a closed set: `COMPLETED` (the count may be short), `STALLED`, `BABBLE`,
     `TRANSACTION_ERROR`, `TIMEOUT`, `DEVICE_GONE`, `CANCELLED` and `REFUSED`. A reader treats an
     unknown value as an error, and a new value is an additions change.
   - Identity. Interface id 27, version `1 << 16`. The module's name and its other names are
     provisional.

   Not chosen, in three options. One transfer per synchronous call: milestone 788's T1 needs
   several receive buffers posted at once, so the host server would carry two transfer paths.
   Rings that name a window offset per request: looser, and a later additions change can still add
   it. A shared ring in the controller's own format, checked and copied (§86's option 4, the design
   of nife's `direct_memory_access_validator::validate_and_shadow`): it would tie every class
   driver to xHCI.

3. **A device that arrives after boot. Ruled on 2026-12-08 (UTC): five decisions.** Who tells the
   system that a drive appeared or went away is the block roster, which becomes version 2 (a new
   magic, `blkrosv2`); the deferred section of milestone 140 (mount a drive this system did not
   create) names it.
   - D1 B, a doorbell and two copies. The roster holds two copies of its entries and a publish
     count, and one device keeper writes it. Each reader has a doorbell, a notification, and the
     keeper signals bit 0 after every publish. There is no notice stream; one can be added later as
     a separate interface. The moho_abi reader takes the clock page's shape: an unsafe constructor,
     an atomic copy-out, a retry, and a refusal only on a stable read.
   - D2 B, an attach number. Every entry carries a 64-bit attach number beside the ordinal. It
     counts from 1, is never reused within a boot, and 0 is invalid. It plays the role of Linux's
     `diskseq`.
   - D3 B, a medium change is a detach and a new attach. A no-medium answer, or any UNIT ATTENTION
     on a removable unit, fails the old endpoint with I/O errors and then destroys it. The entry is
     removed, and a new endpoint and a new attach number follow. The number names one medium in
     one device.
   - D4 A, an entry is a device that was found. An entry is a block device that was found (for
     USB, a ready medium was reported), whether or not anything serves it. An empty card reader is
     not listed.
   - D5, the layout, all four parts as recommended. Reserved bytes are refused on a stable read, so
     every change is a new version and a new magic, with no additive bumps. There is no per-entry
     state. Slots past the count are zero and are refused otherwise. The layout is one 4096-byte
     page of native-order u64 words: the magic `blkrosv2`, the publish count, and the next attach
     number (written by the keeper only), then two copies of a count and 84 entries of three words
     each (the attach number; the transport in the low 32 bits and the ordinal in the high 32
     bits; a reserved word). Interface id 5, version `2 << 16`. The progenitor learns to check
     interface 5 at spawn.
4. **A USB host on a machine without an IOMMU. Ruled on 2026-12-08 (UTC): two decisions.**
   Milestone 242's driver refuses to start without an IOMMU, and radon has none. §86 (an EL0 NVMe
   driver) trusts a DMA driver on such a machine; §260 needs USB on radon.
   - D1 B(i), refused by default. On a machine without an IOMMU the USB host server is refused. It
     runs only when two things hold: a per-board bench-proof constant exists in the kernel, and an
     opt-in that only the machine's owner sets is present. The mechanism of the opt-in (a kernel
     command-line word is one candidate) is open to the step that builds it. The card writer and
     the distribution never set it. When the server runs this way it logs that the controller is
     unconfined.
   - D2 B, claims in parts. With an IOMMU, the controller stays inside its domain plus the
     firmware-reserved regions, with interrupt messages excluded on every architecture. Without an
     IOMMU, nothing is claimed for the controller. The class-driver window claim holds on every
     machine, and is published only after a falsification test lands. Nothing is claimed about the
     controller's firmware.
   - A separate question, whether the same opt-in terms extend to the other userspace DMA drivers
     (§86), is pending with the architect.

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
6. A stick after boot, with step 7 of milestone 140 (mount a drive this system did not create).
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
