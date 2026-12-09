# 859. The one-way doors, as ruled

An appendix to [the USB mass-storage milestone](../0859-usb-mass-storage.md).

The maintainer brings each to the architect on its own, with its background, prior art, options and
a recommendation. No step builds past an unruled one. The architect has ruled all four.

1. **How a class driver reaches the controller.** Ruled A on 2026-12-08 (UTC).
   A USB host server owns the xHCI controller, and one confined process serves each claimed interface. The host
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
     index, a status byte, two zero bytes and the 4-byte count of bytes moved. The host server requires every other byte to be zero. The host server reads each index and entry once into its own memory, and
     refuses a producer index more than 64 ahead and any non-zero reserved byte.
   - Control transfers are synchronous calls against an allow-list: class requests to the caller's
     own interface or endpoints, with `wIndex` matching, and `GET_DESCRIPTOR` and `GET_STATUS`.
     Clearing a halt and changing an alternate setting are host-server operations. The host server refuses a vendor request unless the caller holds every interface of the device, because the device decides what a vendor request does. A class request to the device or other recipient is always
     refused. The host server refuses everything else with `REFUSED`.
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

3. **A device that arrives after boot.** Ruled on 2026-12-08 (UTC), in five decisions. The block
   roster tells the system that a drive appeared or went away. It becomes version 2, with a new
   magic, `blkrosv2`. Milestone 140 (mount a drive this system did not create) names it in its
   deferred section.
   - D1 B, a doorbell and two copies. The roster holds two copies of its entries and a publish
     count, and one device keeper writes it. Each reader has a doorbell, a notification, and the
     keeper signals bit 0 after every publish. There is no notice stream; a later change can add one as a separate interface. The moho_abi reader takes the clock page's shape: an unsafe constructor,
     an atomic copy-out, a retry, and a refusal only on a stable read.
   - D2 B, an attach number. Every entry carries a 64-bit attach number beside the ordinal. It
     counts from 1, is never reused within a boot, and 0 is invalid. It plays the role of Linux's
     `diskseq`.
   - D3 B, a medium change is a detach and a new attach. A no-medium answer, or any UNIT ATTENTION
     on a removable unit, fails the old endpoint with I/O errors and then destroys it. The keeper removes the entry, and a new endpoint and a new attach number follow. The number names one medium in
     one device.
   - D4 A, an entry is a device the system found. An entry is a block device the system found (for USB, the device reported a ready medium), whether or not anything serves it. An empty card reader is
     not listed.
   - D5, the layout, all four parts as recommended. A reader refuses reserved bytes on a stable read, so every change is a new version and a new magic, with no additive bumps. There is no per-entry
     state. Slots past the count are zero, and a reader refuses a non-zero one. The layout is one 4096-byte page of native-order u64 words. The first words are the magic
     `blkrosv2`, the publish count and the next attach number, which only the keeper writes. Then
     come two copies of a count and 84 entries of three words each. An entry holds the attach
     number, then the transport in the low 32 bits with the ordinal in the high 32 bits, then a
     reserved word. Interface id 5, version `2 << 16`. The progenitor learns to check
     interface 5 at spawn.
4. **A USB host on a machine without an IOMMU.** Ruled on 2026-12-08 (UTC), in two decisions.
   The driver of milestone 242 (USB host and HID) refuses to start without an IOMMU, and radon has none. §86 (an EL0 NVMe
   driver) refuses a DMA driver on such a machine by default; §260 (radon's block server serves a USB drive) needs USB on radon.
   - D1 B(i), refused by default. On a machine without an IOMMU the kernel refuses to start the USB host server. It
     runs only when two things hold: a per-board bench-proof constant exists in the kernel, and an
     opt-in that only the machine's owner sets is present. The opt-in is a kernel command-line word that lists the drivers it frees
     ([§86's appendix](../../decisions/0086-el0-nvme-driver/without-an-iommu.md#the-word-lists-the-drivers-it-frees)).
     The card writer and
     the distribution never set it. When the server runs this way it logs that the controller is
     unconfined.
   - D2 B, claims in parts. With an IOMMU, the controller stays inside its domain plus the
     firmware-reserved regions, with interrupt messages excluded on every architecture. Without an IOMMU, the record claims nothing for the controller. The class-driver window claim holds on every machine, and the record publishes it only after a falsification test lands. The record claims nothing about the controller's firmware.
   - The same terms extend to every userspace DMA driver, ruled 2026-12-09 (UTC) in
     [§86](../../decisions/0086-el0-nvme-driver.md#without-an-iommu-the-same-terms-for-every-userspace-dma-driver).
