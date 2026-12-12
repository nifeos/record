# The USB host probe on xenon: three boots

*Name: provisional, minted 2026-12-03 (UTC) by lane/1209-usb-host-probe-runbook. calef names notes.*

Milestone 1209 (the USB host crate runs on silicon), built by nifeos/nife#4423. The boot starts
`usb_host_prober` in place of the USB keyboard driver. It enumerates every device on the controller,
descends USB 2 hubs, runs the crate's find functions and class exchanges, and prints `usb-probe:`
lines. Then it prints `usb-probe: end` and the boot goes on without a USB keyboard. `xhci-probe:`
lines come with it, and say which root ports are USB 2 and which USB 3.

Before a storage device's first class request, `GET_MAX_LUN`, it waits one second after
`SET_CONFIGURATION` and prints `mass_storage waited 1000 ms`. Linux's `usb_storage` waits as long
(`delay_use`), and
[universal_serial_bus_host#80](https://github.com/partsfoundry/universal_serial_bus_host/issues/80)
needs a run with that wait on a drive that times out on the request sent at once.

It sends a storage device no command but INQUIRY, never sets 1200 baud or a control line, and never
prints a serial-number string. Host tests in `components` hold all three. Of a hub's ports it sends
only power, reset, disable and the change clears: no port test, suspend or indicator. It holds the
USB keyboard driver's grant with 60 KiB of extra stack instead of 12 KiB.

**It logs what you type.** Each boot keyboard and boot mouse has about ten seconds in which every
report goes into the transcript. Type nothing private. Read the transcript for serial numbers before
you publish it.

It has not run on xenon or any other hardware. QEMU has no hub that is also a keyboard, mouse or
storage device, so two paths are untested. The probe stops such a hub's own endpoints before a
device behind it opens any. It also keeps those endpoints in the slot context when it configures the
hub. If the log shows such a device, note what follows it.

## Before the session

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

The classes above come from another operating system. They are not evidence about the crate: what
the log says replaces them. Nobody has read the microphone's report descriptor.

The hub is bus-powered, and its plug is USB-C. Nobody has confirmed a USB-C port on
xenon, so bring a passive adapter to USB-A that carries SuperSpeed. If the adapter carries only USB 2, the
hub's SuperSpeed side never appears; record that. The log has the hub's claim to be self-powered or
not in its configuration's attributes and maximum power. A device behind it that vanishes or stops
answering may be short of power and not a fault in the crate: write that possibility beside it, and
let boot 3, the same hub and load under Linux, be the control.

## Boot 1: root ports

Keyboard, boot stick, SuperSpeed stick and hub each on a root port of their own. Mouse, flash drive,
microphone and CDC ACM device behind the hub. Photograph the arrangement.

1. Start the serial capture, power on, boot the stick.
2. When a line says `boot_keyboard window open`, press a few letters, a modifier with a letter, and
   release them. When one says `boot_mouse window open`, move it both ways and click each button.
   Each window is ten seconds. Every keystroke in the window goes into
   the log, so type nothing private, and nothing else during the probe.
3. Wait for `usb-probe: end`. The probe takes about a minute, most of it those windows. If nothing
   has printed for a minute, record the last line and power off.
4. Check in the log: one `usb-probe: device` line for each device (the boot stick too), each
   `enumeration ... ok`, and the exchanges below. Note each one that differs.

| device | exchange to find |
|---|---|
| keyboard | `set_protocol Ok`, `bytes ... boot-report`, `BootReport ok`, `changes` |
| mouse | `set_protocol Ok`, `MouseReport ok` with both signs of motion and each button |
| each storage device | `mass_storage waited 1000 ms`, `get_max_lun` (a stall is code 6 and means one unit), `inquiry ended Passed` |
| microphone | `bytes ... report-descriptor`, `items ok`, `main_items` |
| CDC ACM | `set_line_coding Ok`, `line-coding unchanged true` |
| hub | `bytes ... hub`, `HubDescriptor ok`, a `hub-port` line for each port |

## Boot 2: swapped

SuperSpeed stick behind the hub, flash drive and mouse on root ports, everything else where it was.
Capture as in boot 1, into another file.

The probe sends no `SET_HUB_DEPTH`, and the crate at its pin does not read a SuperSpeed hub's
descriptor. The log shows the
hub's SuperSpeed side enumerated, its raw `0x2a` descriptor and `not descended`, and the SuperSpeed
stick behind it does not enumerate. Record that as the expected result and not a fault; if the stick
then appears on the hub's USB 2 side, that is worth noting.

## Boot 3: Linux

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

## Afterwards

Linux's port numbers and the controller's differ. Match devices by vendor and product, and by the
hub port digits after the first.

The firmware names its boot entries with the sticks' serial numbers, so a serial capture begun at
power-on holds them although the probe prints none. `lsusb -v` and `dmesg` hold them too. A device
may also repeat its serial number in its product string or INQUIRY data. Read each
transcript through for a repeated serial number and strip every one before you commit or publish
anything, then file the transcripts in nife's `bench/xenon-<date>/`, the probe's and
Linux's side by side. A dump line names its device, kind, offset and length, so a script can cut fixtures
from the log by name; that and the publish gate are the milestone's, after the session.
