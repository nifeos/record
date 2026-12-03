# The bench boots: what each prints, and why it prints it

*Name: provisional, minted 2026-10-23 (UTC) by comments/929-kernel-bench-rest. calef names notes.*

A bench boot is a kernel feature that replaces the hand-over to the progenitor with one experiment
on a real machine, prints what it found and halts. Each prefixes every line with its own word, so a
photograph of the screen and a serial capture are read the same way. Each runs the measured-boot
chain itself through `trust::require_program`, because it replaces the progenitor that would have:
the archive's table must be the one the kernel image vouches for, and each program's bytes must hash
to its entry. That is also what keeps `TRUST_ROOT` in a release image, and so what `uefi_loader`'s
seal finds. Which machine to take an evening on is [bench-runbook.md](bench-runbook.md).

## `disk_throughput`: fatal risk 6 on xenon

`kernel/src/disk_throughput.rs`, for risk 6 of `design/fatal-risks/README.md` and
[risk-6-bench-evening.md](risk-6-bench-evening.md). The experiment is one real, non-virtio device on
real silicon, confined, at throughput. Two things have to be true on the night that no code can make
true: the VT-d unit this kernel programs must own the NVMe's requester id, and the namespace's LBA
size must give `blocks_per` in `1..=8`. Either failing could arrive as something that looked like a
result, a throughput number from a device nothing was translating or a test that said "skipped". So
the boot prints both verdicts before it measures, and one verdict line whose first word cannot read
as a pass unless both held. Every line starts `disk-throughput:`.

1. `preflight 1/2 dmar scope : PASS|FAIL`, with which unit owns the controller and how.
2. `preflight 2/2 lba size   : PASS|FAIL`, with the LBA size and `blocks_per`.
3. `ipc floor`, `write`, `flush` and `read`, each with its count and its time.
4. `verdict CONFINED-AT-RATE | UNCONFINED | SKIPPED | FAILED`, and nothing after it.

The client is the kernel's boot thread, playing a client process. Every block is one `CALL` into the
EL0 server, which builds one NVMe command, rings the doorbell, polls the completion's phase tag and
replies. So a figure is one command in flight, 4096 bytes per command, polled, plus two context
switches per block. That is a lower bound on the device and an honest measure of this driver, not
comparable to `fio` at queue depth 32. The `ipc floor` line, the same path with no device on it,
lets whoever quotes the figure subtract the IPC share. The write phase stamps each block's first and
last words with its number, and the read phase clobbers the stamp first, so a read that never
reached the device fails rather than passing on what the write left. A debug build says `DEBUG` on
its line, because its figures understate the driver.

BUGS:

- It writes: `WINDOW_BLOCKS` blocks from 1 MiB into the namespace are overwritten and read back.
  On any machine but a wiped xenon it destroys data, which is why no gate builds the feature and why
  the verdict names the window it wrote.
- The client is in the kernel, so the figure leaves out the cost of a client that is itself a
  process. The server, which risk 6 is about, is the same process either way.
- Sequential only, one pass, no warm-up and no repeats. A second boot is the repeat.

## `network_bench`: the NIC on xenon, and the port on radon

`kernel/src/network_bench.rs`, for exit criterion 2 of milestone 494 (a driver for the network card
a PC actually has). It asks for the PCI survey line naming the card, a DHCP lease from the house
router, and a measured transfer from a host on the local area network, photographed. The tour prints
the survey. This boot runs the other two through exactly the code the QEMU gates prove
(`e1000e_service`, `net_stack`, `socket_test_client`) and prints them in the order they can fail,
every line `network-bench:`.

1. `nic`: the device id and model, its requester id, whether the link came up, the MAC address.
2. `phy`: the PHY's identifier, read over MDIO at bring-up (`0x01410cb0` under QEMU; on an I219 the
   bring-up's own `e1000e:` lines come first).
3. `preflight dmar scope : PASS|FAIL`, which IOMMU unit owns the NIC, risk 6's condition applied to
   this device.
4. `dhcp`: the leased address, after a line saying it is waiting, so a boot with no lease ends on
   that line rather than on silence.
5. `transfer`: bytes, time and rate from the peer the image was built for.
6. `verdict LEASED-AND-MEASURED | UNCONFINED | NO-PEER | FAILED`, then `done, halting.`

The number is one TCP stream into `net_stack` through a 16 KiB window, received one `RECEIVE` per
chunk, with a polled NIC watched while frames flow (`socket_contract::polled_wait`). It measures
this stack as built, not the I219 or radon's port: the window bounds the rate to 16 KiB per round
trip. It is what a package download gets today.

A riscv64 machine whose tree names a JH7110 Ethernet port runs the same boot over
`designware_ethernet_service`, with the bring-up's own account first. That account is the clock and
reset words before and after, the syscon select, the controller and PHY identities, where the
station address came from, and both reset times. Then come the coherence probe's verdict with the
words it was judged on, and the link. Its preflight line is `coherence` where xenon's is `dmar
scope`; each is the one condition that decides whether the numbers after it mean anything there.
[designware-ethernet.md](designware-ethernet.md) has the runbook.

BUGS:

- The DHCP wait has no bound. `net_stack` retries DISCOVER forever, and the kernel blocks on its
  report, so a boot with no lease ends on the `waiting` line, which is the diagnosis.
- The peer is baked into the image (`NIFE_NETWORK_BENCH_PEER`), because the boot has no way to be
  told one. A different peer is a rebuild.

## `storage_bench`: radon's SD/MMC controller

`kernel/src/storage_bench.rs`, riscv64 only. Nothing emulates radon's SD/MMC controller, so a bench
boot is the driver's first meeting with the part, and it has to say everything at once. For the
microSD slot (slot 1) and then the eMMC socket (slot 0), every line `storage-bench:`:

1. The slot as the tree describes it.
2. Its clocks and reset as found, walked through `SD_IO_BRING_UP`, every step idempotent.
3. The controller's identity (`VERID`, `HCON`, the FIFO, `CDETECT`) and the five registers the
   firmware's driver last wrote, read before anything is written.
4. The read-only probe (`storage_bench::bench::run_read_only_probe`): identification, the CID, the
   capacity, sector 0's partition table, the first partition's boot sector, and a timed 8 MiB
   sequential read from the start of that partition.
5. Only on the microSD slot, and only in a build made with `NIFE_STORAGE_BENCH_WRITE=scratch`, the
   scratch write test: up to eight sectors before the first partition, read, overwritten with a
   pattern, read back, restored, read back.
6. The same reads through the IDMAC, and in a write build the write test.
7. On the microSD slot, the same card through the EL0 block server, called the way the FS server
   calls one. In a read-only build the window is the first partition: block 0 must be the boot
   sector, `WRITE` must be `EROFS` and a block past the window `EINVAL`. In a write build it is the
   scratch range, and one block is read, overwritten, read back and restored.

Then one verdict line about the microSD slot, and a halt. The design of the driver is
[designware-mobile-storage.md](designware-mobile-storage.md).

BUGS:

- The booted system has no block device on radon yet. This boot proves the EL0 server on a window
  it picks for the test; which window the booted system serves is an architect's call, in milestone
  53's block.
- It re-initializes the card U-Boot booted from. `CMD0` puts the card back to idle, which is
  harmless (the next power-on does the same) and means the boot cannot hand the card back to
  anything that expected it selected, so it halts.
- The eMMC socket is probed read-only, always. Whether radon has a module fitted is a bench fact the
  boot reports, and nothing writes to one.

## `disk_read_bench`: an NVMe drive read through the disk tree's window

`kernel/src/disk_read_bench.rs`, every architecture, for milestone 163 (the JH7110's PCIe root
complex) on radon. The feature name is provisional. A board booted over the network starts no file
service, so it never starts the NVMe server and never mounts `/disk/nvme0`. This boot starts the
confined EL0 NVMe server itself, with the boot thread as the client the disk tree would be, and
sends every request through the disk tree's window (`DISK_TREE_WINDOW`). The server refuses `WRITE`
and `FLUSH` on that window's capability, and the boot sends neither, so nothing writes the drive. Every line starts `disk-read-bench:`.

1. `measured`: the NVMe server's table entry, checked against the image the kernel vouches for.
2. `controller nvme bb:dd.f (rid ...)`, and whether an IOMMU confines its DMA, with the scope
   that says why. `controller none` if no function on the bus is NVMe class.
3. `namespace`: the size in bytes, the LBA size and `blocks_per`.
4. `size`: `GET_SIZE_BYTES` through the window, which must agree with the bring-up's figure.
5. `landing`: blocks 0 to 16 read twice, the window filled with `0xaa` before the first read and
   `0x55` before the second. The two digests must agree, so a read whose data never reached the CPU
   fails instead of reporting one of the fills.
6. `read`: up to 256 sequential 64 KiB reads from block 0, timed, with the rate and the time per
   read.
7. `verdict READ-AT-RATE | SKIPPED | FAILED`, then `done, halting.` and nothing after it.

`SKIPPED` is no controller, or a namespace whose LBA size gives no `blocks_per` in `1..=8`; it is
not a pass. `FAILED` names the step that failed, on the line above it. A figure is one request in
flight, polled, plus two context switches per request: the driver's figure, not the drive's.

`cargo xtask disk-read-bench` boots it under QEMU on all three architectures, with the suite's NVMe
controller in front of a patterned image. It wants the `landing` digest the host computes from that
image, and it fails if the image changed by a byte. A second case boots with
no controller and wants `SKIPPED`. `script/board-image --tftp --extra-features disk_read_bench`
builds it for the VisionFive 2, and [jh7110-pci-express-bench.md](jh7110-pci-express-bench.md) is
the runbook that reads it.

BUGS:

- It reads the first 16 MiB of the namespace at most, so a fault further into the drive does not
  show here.
- The `landing` digest covers the first 64 KiB. Comparing it with another machine's reading of the
  same drive is by hand.

## `xhci_port_probe`: what an xHCI's ports read, and when

`kernel/src/xhci_port_probe.rs`, an instrument for one question about xenon: the driver's scan
reported `0 of 26 ports in use` with a keyboard and the boot stick plugged in. Was nothing
connected, or was the scan early? It prints `xhci-probe:` lines at two moments.

1. Before the firmware handoff: the controller as the firmware left it (`USBCMD`, `USBSTS`,
   `HCCPARAMS1`, `USBLEGSUP`, `USBLEGCTLSTS`), which ports are USB 2 and which USB 3 (the Supported
   Protocol capabilities), and every port's `PORTSC`.
2. After the driver's bring-up report, which follows its reset and scan: every port's `PORTSC` at
   once, then each port whose value moved, at fixed offsets out to five seconds, with `USBSTS` and
   interrupter 0's `IMAN` and `ERDP` beside them.

It only reads. A `PORTSC` read has no side effect, so the driver running beside it sees the
controller it would have seen anyway. The boot stalls about five seconds in the second step. The
driver itself is [usb.md](usb.md).

## `usb_host_probe`: the USB host crate on xenon's own devices

Milestone 1209 (the USB host crate runs on silicon), built by nifeos/nife#4423. The boot starts
`usb_host_prober` in place of the USB keyboard driver. It enumerates every device on the controller,
descends USB 2 hubs, runs the crate's find functions and class exchanges, and prints `usb-probe:`
lines. Then it prints `usb-probe: end` and the boot goes on without a USB keyboard. `xhci-probe:`
lines come with it, and say which root ports are USB 2 and which USB 3.

It sends a storage device no command but INQUIRY, never sets 1200 baud or a control line, and never
prints a serial-number string. Host tests in `components` hold all three.

### Before the session

1. Build at the commit the bench is to credit, from a clean tree:
   `cargo xtask uefi-image --features usb_host_probe`. Note the commit, the pins of
   `universal_serial_bus_host` and `extensible_host_controller_interface` in `Cargo.lock`, and the
   image's SHA-256. The publish gate counts only a tagged crate pin. An untagged pin is a rehearsal.
2. Copy the image to a FAT32 stick as `/EFI/BOOT/BOOTX64.EFI`. Put a Linux live image on another
   stick. Write down its name and version.
3. Follow [bench-runbook.md](bench-runbook.md#before-touching-any-machine) before touching xenon.
   Bring a monitor, its serial console and a keyboard at power-on, as
   [xenon-bench-2026-10.md](xenon-bench-2026-10.md) lists.
4. Lay out the devices and label each with its vendor and product, never its unit:

| device | identity | what it is expected to be |
|---|---|---|
| boot keyboard | `c0f4:08f5` | low speed, two interfaces, both 3/1/1 |
| boot mouse | `30fa:0400` | low speed, one interface 3/1/2 |
| non-boot human interface device | microphone `046d:0ab7` | high speed, 1/1/0, 1/2/0, 1/2/0, 3/0/0 |
| flash drive, and the Linux live image | SanDisk `0781:5530` | high speed, 8/6/80 |
| SuperSpeed device | stick `05dc:a838` | 8/6/80, `bMaxPacketSize0` 9 |
| hub | Realtek, `0bda:5411` and `0bda:0411` | USB 2 side class 9 protocol 2; a SuperSpeed side; bus-powered |
| CDC ACM device | WCH CH343 `1a86:55d3` | full speed, 2/2/1 and 10/0/0 |
| boot stick | any | carries the probe image |

The classes above were read on another operating system. They are not evidence about the crate: what
the log says replaces them. The microphone's report descriptor has not been read.

The hub is bus-powered, and its plug is USB-C. Whether xenon has a USB-C port is not confirmed, so
bring a passive adapter to USB-A that carries SuperSpeed. If the adapter carries only USB 2, the
hub's SuperSpeed side never appears; record that. The log has the hub's claim to be self-powered or
not in its configuration's attributes and maximum power. A device behind it that vanishes or stops
answering may be short of power and not a fault in the crate: write that possibility beside it, and
let boot 3, the same hub and load under Linux, be the control.

### Boot 1: root ports

Keyboard, boot stick, SuperSpeed stick and hub each on a root port of their own. Mouse, flash drive,
microphone and CDC ACM device behind the hub. Photograph the arrangement.

1. Start the serial capture, power on, boot the stick.
2. When a line says `boot_keyboard window open`, press a few letters, a modifier with a letter, and
   release them. When one says `boot_mouse window open`, move it both ways and click each button.
   Each window is ten seconds. Nothing is typed anywhere else during the probe.
3. Wait for `usb-probe: end`. The probe takes about a minute, most of it those windows. If nothing
   has printed for a minute, record the last line and power off.
4. Check in the log: one `usb-probe: device` line for each device (the boot stick too), each
   `enumeration ... ok`, and the exchanges below. Note each one that differs.

| device | exchange to find |
|---|---|
| keyboard | `set_protocol Ok`, `bytes ... boot-report`, `BootReport ok`, `changes` |
| mouse | `set_protocol Ok`, `MouseReport ok` with both signs of motion and each button |
| each storage device | `get_max_lun` (a stall is code 6 and means one unit), `inquiry ended Passed` |
| microphone | `bytes ... report-descriptor`, `items ok`, `main_items` |
| CDC ACM | `set_line_coding Ok`, `line-coding unchanged true` |
| hub | `bytes ... hub`, `HubDescriptor ok`, a `hub-port` line for each port |

### Boot 2: swapped

SuperSpeed stick behind the hub, flash drive and mouse on root ports, everything else where it was.
Capture as in boot 1, into another file.

The crate does not read a SuperSpeed hub's descriptor and has no `SET_HUB_DEPTH`. The log shows the
hub's SuperSpeed side enumerated, its raw `0x2a` descriptor and `not descended`, and the SuperSpeed
stick behind it does not enumerate. Record that as the expected result and not a fault; if the stick
then appears on the hub's USB 2 side, that is worth noting.

### Boot 3: Linux

Boot 1's arrangement, booted from the flash drive's live image. Some firmware does not boot from a device
behind a hub. If xenon's does not, move the flash drive to a free root port, or to the boot stick's, and
write down that the flash drive's port differs from boot 1 (boot 2 has it on a root port, which compares).
For each device, as root:

1. `/sys/bus/usb/devices/<path>/descriptors`, saved as bytes.
2. `lsusb -v`, the hub section of each hub.
3. `/sys/bus/hid/devices/<id>/report_descriptor`, saved as bytes. Linux rewrites a few quirky ones;
   where it differs from the probe's, record the difference and the reason.
4. The SCSI device's `vendor`, `model` and `rev` in sysfs.
5. `stty -F` on the CDC ACM device, read only; never set 1200 baud.
6. `dmesg`, for a hub or device that dropped out.

### Afterwards

Linux's port numbers and the controller's differ. Match devices by vendor and product, and by the
hub port digits after the first.

The firmware names its boot entries with the sticks' serial numbers, so a serial capture begun at
power-on holds them although the probe prints none. `lsusb -v` and `dmesg` hold them too. A device
may also repeat its serial number in its product string or INQUIRY data. Strip every one before
anything is committed, then file the transcripts in nife's `bench/xenon-<date>/`, the probe's and
Linux's side by side. A dump line names its device, kind, offset and length, so fixtures are cut
from the log by name; that and the publish gate are the milestone's, after the session.
