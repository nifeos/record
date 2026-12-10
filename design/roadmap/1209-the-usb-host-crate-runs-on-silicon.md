---
status: PARTIAL
raised: 2026-12-01
milestone_dependencies: 242, 1035, 1111
decision_dependencies: none
machine_requirements: an x86_64 PC with an xHCI controller behind an IOMMU, a monitor, its serial console, and the USB devices listed under "What the architect brings"
specific_machine: xenon (the one machine where nife's xHCI driver has run; the maintainers keep unit-specific details off-tree)
needs_person: yes
---
# 1209. The USB host crate runs on silicon

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1209-the-usb-host-crate-runs-on-silicon`.)*

Raised 2026-12-01 (UTC). `partsfoundry/universal_serial_bus_host` widened that day to the host side
of USB 2.0 chapter 9 for any device ([the scope ruling](1111-usb-outside-review.md#scope)). Its
modules are the descriptor walk, the device states, enumeration as a plan the host follows
(partsfoundry/universal_serial_bus_host#24, merged), and six class modules: `hub`, `boot_keyboard`,
`boot_mouse`, `mass_storage`, `human_interface_device` and `communications_device`. Each is
host-tested and proved with Kani against the bytes its tests and harnesses invent.

Only one of them has met a real device. nife's xHCI driver (`components/src/usb_keyboard_driver/`)
finds a low-speed boot keyboard on a root port of xenon and types with it
([notes/usb.md](../../notes/usb.md#per-architecture)). Everything else in the crate has seen QEMU's
devices or none. A parser that is total and proved can still misread a real device, because the
proofs check the parser against the specification as the crate reads it, and a device follows
the specification as its vendor read it. This milestone puts every module in front of real
devices once, keeps what they sent as test fixtures, and holds the first publish until that has
happened.

Reuse: nife's xHCI driver and the grant its kernel side makes, the port reading of
`kernel/src/xhci_port_probe.rs`, the crate's own modules, and Linux's usbutils and sysfs for the
comparison. The log takes its shape from `hid-tools` (under *Prior art*). No new dependency and no
new tool.

## What it builds

### A probe program in nife

A build of nife whose xHCI program is a probe instead of the keyboard driver. It is a build
feature, as `xhci_port_probe` and `disk_read_bench` are (`kernel/Cargo.toml`). The kernel starts it
through the function that starts the keyboard driver, `spawn` in
`kernel/src/user/usb_keyboard_service.rs`. So it holds the same capabilities, register pages and
DMA pages: the controller less its MSI-X page, with its DMA confined by the IOMMU. Its stack is
larger. It gets 60 KiB beyond the first page, where the driver gets 12 KiB, because it formats text
from inside its walk. The name is provisional (`usb_host_probe`).

1. Enumerate everything. It resets the controller and takes every connected root port, USB 2
   and USB 3, in turn. On each device it runs the crate's enumeration plan, with strings. When
   `find_hub` accepts a device, the probe reads its hub descriptor, powers its ports, reads their
   status, resets each connected port, and enumerates the device on it the same way, to any
   depth the specification allows. A port path names each device, root port first, then each hub
   port (`3.2.1`), the way Linux's sysfs names them.
2. Run every class module's find function on every configuration it reads: `find_hub`,
   `find_boot_keyboard`, `find_boot_mouse`, `find_mass_storage`, `find_human_interface_device` and
   `find_abstract_control_model`. It records each answer, including each refusal, for every
   device, so a refusal of a device that is not of that class is a fixture too.
3. One minimal live exchange per class, on each device a find function accepted:
   - Boot keyboard and boot mouse: configure, select the boot protocol, and read reports from the
     interrupt endpoint for a bounded window while the person at the bench types and moves the
     mouse. Each report goes through `BootReport::parse` and `changes`, or
     `boot_mouse::BootReport::parse`.
   - Mass storage: `GET_MAX_LUN`, then one bulk-only command, INQUIRY, through
     `CommandBlockWrapper` and `check_status`. The probe chooses INQUIRY over READ CAPACITY because it needs
     no medium ready, so a first command never meets a unit attention. A stall on `GET_MAX_LUN` is
     recorded and read as one logical unit, as the bulk-only transport allows a single-unit device
     to do.
   - Human interface device: fetch the report descriptor with `get_report_descriptor` and parse it
     whole through the item reader and the main-item parser.
   - CDC ACM: `GET_LINE_CODING`, then `SET_LINE_CODING` with the value it read, then
     `GET_LINE_CODING` again to see it held.
4. Log every raw byte and every result on the console, in lines a test can import (the format
   below).

What the probe never does, each enforced in its code and checked by a unit test in nife:

- It never writes to a storage medium. The only command block it builds is INQUIRY (operation
  code `0x12`). It sends no WRITE, no MODE SELECT, no START STOP UNIT and no other command; a
  failed status goes into the log and the device gets nothing further. The boot stick xenon starts
  from is a mass-storage device too, and the probe treats it the same way.
- It never sets a 1200 baud line coding, and it sends no `SET_CONTROL_LINE_STATE`. An Arduino
  Leonardo and the Pico SDK's USB serial both treat 1200 baud (on the Leonardo, with the data
  terminal ready line dropped) as the signal to reset into their boot loaders.
- It never prints a serial-number string. It reads `iSerialNumber` because the plan does, and
  logs only the string's index and its length. The string is unit-specific and stays off every
  tree.

Two driver pieces the probe needs:

- Hubs. A device behind a hub needs the slot context's route string and root port number. A
  low-speed or full-speed device behind a high-speed hub also needs the parent hub's slot and port,
  for the transaction translator. A hub needs its own slot context marked as a hub with its port
  count, its multiple translator flag and its think time (xHCI 1.2, section 6.2.2).
  `partsfoundry/extensible_host_controller_interface` and nife's driver have these, and the probe
  descends USB 2 hubs with them. A SuperSpeed hub needs `SET_HUB_DEPTH`, which the probe does not
  send, so it logs that hub's descriptor and does not descend it. The crate builds the request
  (partsfoundry/universal_serial_bus_host@263214dbad2a82daafbf9363e7623ea1f5de2e9e), and the probe
  sends it once nife pins a commit that has it.
- The address step. An xHCI host does not send `SET_ADDRESS` itself; the controller does,
  inside the Address Device command. The probe reads the first eight bytes with the slot in the
  default state (Address Device with Block Set Address Request set), then performs the plan's
  `SetBusAddress` step as Address Device without it. If the plan of #24 cannot be driven that way,
  that is a finding against #24, and it lands there before the probe uses the plan.

### The log format

One line per fact, each opening `usb-probe:` so a script can lift them out of a transcript. A
provisional sketch:

```text
usb-probe: device 3.2 speed full controller-port 3 slot 4
usb-probe: bytes 3.2 device 12 01 00 02 ...
usb-probe: bytes 3.2 configuration 09 02 3b 00 ...
usb-probe: bytes 3 hub 09 29 04 ...
usb-probe: bytes 3.2 report-descriptor interface 1 05 01 09 06 ...
usb-probe: string 3.2 serial-number index 3 length 24 withheld
usb-probe: result 3.2 find_boot_keyboard ok interface 0 endpoint 0x81 packet 8
usb-probe: result 3.2 find_mass_storage refused NoInterface
usb-probe: exchange 3.2 boot_keyboard report 02 00 04 00 00 00 00 00
usb-probe: exchange 3.4 mass_storage inquiry peripheral 0x00 vendor "..." product "..." revision "..."
usb-probe: exchange 3.4 mass_storage inquiry ended Passed
```

The format is a two-way door the building lane settles. The recorder of `hid-tools` (below) is the
nearest model.

### Captured descriptors become crate fixtures

Each device the session met becomes a directory under the crate's `tests/fixtures/`, named for
its vendor and product, never for the unit. It holds the raw device descriptor, each
configuration, each hub descriptor and each report descriptor as files of bytes. The probe's
results sit beside them as text. One integration test walks every directory, runs every parser and find function on the
bytes, and checks that each answer matches the recorded one. A future change that reads a real
device differently then fails CI, not the next bench session.

The session checks each fixture against Linux's reading of the same device, on the same machine
and the same port, from a Linux live image booted on xenon:

- Device and configuration bytes against `/sys/bus/usb/devices/<path>/descriptors`, which holds
  the device descriptor followed by every configuration. On x86_64 the host's byte order is the
  wire's, so the bytes compare directly.
- Hub descriptors against `lsusb -v`'s hub section, field by field.
- Report descriptors against `/sys/bus/hid/devices/<id>/report_descriptor`. Linux rewrites the
  report descriptor of a few quirky devices before it shows it; the fixture records a difference
  there with its reason, and never erases it.
- INQUIRY against the vendor, model and revision files of the SCSI device in sysfs.
- Line coding against what `stty` sets and reads on `/dev/ttyACM<n>`.

The fixture keeps the Linux bytes when they are the same, so CI repeats the comparison. The
session strips serial-number strings from every Linux capture before anyone commits it (`lsusb -v`
prints `iSerial` with the string), and the probe never prints them.

The cleaned transcripts land in nife's `bench/xenon-<date>/`, as the other bench sessions' do.

## The bench session

Machine: xenon only. It is the one bench machine whose USB controller sits behind an IOMMU
that nife drives (VT-d). radon's VisionFive 2 has no IOMMU, and the driver refuses to run there by
design ([notes/usb.md](../../notes/usb.md#bugs)); argon is not on the bench. xenon's Intel
controller reports 26 root ports, each physical USB 3 connector being a USB 3 port with a USB 2
twin. The probe records which is which from the Supported Protocol capabilities, as
`kernel/src/xhci_port_probe.rs` does.

Ports. Three arrangements, one boot each:

1. Root ports. The boot keyboard, the boot stick, the SuperSpeed device and the hub each on a
   root port of their own. The mouse, the flash drive, the non-boot HID device and the CDC ACM
   device behind the hub.
2. Swapped. The SuperSpeed device behind the hub, on its SuperSpeed side, and the flash drive
   and the mouse on root ports. Every device is then seen once directly and once through the hub,
   and the low-speed and full-speed devices behind a high-speed hub go through its transaction
   translator.
3. Linux. Arrangement 1 again, booted from the Linux live image instead of nife, for the
   comparison above.

What every xenon session needs, as [notes/xenon-bench-2026-10.md](../../notes/xenon-bench-2026-10.md)
lists: a monitor, its serial console, and a keyboard at power-on, since xenon halts at POST
without one. The boot keyboard below serves.

### What the architect brings

- **A boot keyboard and a boot mouse, low speed or full speed**, wired. Most wired keyboards and
  mice are one or the other. A wireless receiver that presents both is welcome as an extra, but
  it does not replace a plain mouse.
- **A USB flash drive** whose contents do not matter. The probe writes nothing to it.
- **An external powered hub.** A USB 3 hub is the better choice. It is two hubs in one, a USB 2
  hub with a transaction translator and a SuperSpeed hub, so it exercises both hub descriptor
  types (`0x29` and `0x2a`). A USB 2 hub covers less.
- **A human interface device that is not a boot device**, such as a gamepad, or a keyboard with
  media keys (those keys come from a second interface that is not a boot interface).
- **A true CDC ACM device.** Most USB serial adapters are not: FTDI, CP210x, PL2303 and most
  CH34x parts are vendor-class devices with their own protocols. The CH343 is not one of those: it
  presents a CDC ACM interface (2/2/1) with its data interface, so it serves. A Raspberry Pi Pico running MicroPython,
  or running any program built with the Pico SDK's USB serial, is CDC ACM; a Pico with nothing
  loaded comes up as its boot loader's mass-storage device instead. An Arduino Leonardo or Micro
  with any sketch loaded is CDC ACM.
- **A SuperSpeed device**, such as a USB 3 flash drive or a USB 3 disk, to exercise the exponent
  path of `control_packet_size_code`: a SuperSpeed device states `bMaxPacketSize0` as 9, meaning
  512 bytes. If the flash drive above is USB 3, it can be both.
- **A Linux live image** on a second stick, for arrangement 3.

### The 1060 hardware checks

Several hardware checks of milestone 1060 (`extensible_host_controller_interface`: the outside
review's findings land before its first release) show up in the same session. They are a device
on a USB 3 root port and its USB 2 twin, the port debounce, and a stall on endpoint 0 (a
single-unit flash drive that stalls `GET_MAX_LUN`). The transcript is
evidence for them where it shows them, and 1060 reads it. This milestone does not own them.

## The publish gate

The first publish of `universal_serial_bus_host` waits on this bench run. The tag does not.
Decided 2026-12-01 (UTC) by the maintainer, provisionally, as a two-way door: lifting a hold later
is compatible, adding one after a publish is not. It follows two rulings of 2026-11-19 (UTC).
One holds the first release of `designware_mobile_storage` for its board confirmation, in
milestone 1050 (`designware_mobile_storage`: the outside review's findings land before its first
release). The other holds `e1000e` for its cabled run, in milestone 1057 (`e1000e`: the outside
review's findings land before its first release). Milestone 1058 (`non_volatile_memory_express`:
the outside review's findings land before its first release) likewise waits on its board-run
items. [notes/first-publish.md](../../notes/first-publish.md) carries the condition, and
[the first-publish appendix of 1111](1111-usb-outside-review/first-publish.md) its state.

The run counts when, for one tagged version of the crate:

1. nife pins that tag, and the probe built from that pin ran on xenon, as
   [milestone 1035 (a crate names the version that ran on hardware)](1035-a-crate-names-the-version-that-ran-on-hardware.md)
   defines a run of a crate version.
2. Each class module's find function accepted at least one real device of its class, and each
   live exchange above completed on it. A failure gets a fix in the crate and a second run, or
   a line in the crate's README `BUGS` as a known limit, naming the device that showed it.
3. The crate has merged the fixtures and their test, with the Linux comparison done for every
   device.
4. The crate's README names the version that ran, as milestone 1035 requires.

A class with no device at the session keeps the gate open; it is not waived.

## nife's bench checklist

The session is one item on nife's bench checklist, [nifeos/nife#4298](https://github.com/nifeos/nife/issues/4298), the successor of the closed
nifeos/nife#3509. As there, no step blocks a merge: the probe, the fixtures and each pin merge
first, and the session confirms them on silicon afterwards.

## Prior art

- Linux's `lsusb -v` and the sysfs `descriptors` file are what a person reaches for first to
  read a device's descriptors, and the comparison above uses them directly.
- `hid-tools` and its `hid-recorder`, which the Linux kernel's HID selftests build on, record
  a device's report descriptor and its events as text lines and replay them in tests. The probe's
  log and the fixtures take that shape, and differ in recording the whole chapter 9 exchange
  rather than the HID layer alone.
- FreeBSD's `usbconfig dump_all_desc` prints the same descriptors on that system, and
  OpenBSD's `usbdevs -v` a summary of them. nife differs in capturing them from its own driver, so the fixture is what the
  crate itself received, not another stack's reading of it.

## Dependencies

- partsfoundry/universal_serial_bus_host#24 (enumeration as a plan) merged, and a pre-release tag
  of the crate.
- Hub support in `partsfoundry/extensible_host_controller_interface` and in nife's driver. USB 2
  hubs have it. A SuperSpeed hub waits on nife's pin and the probe, as above.
- Milestone 1035, for what a run of a version is.

## Follow-on

- **Done.** The xenon session, on 2026-12-09 (UTC), with the Linux comparison of every device that
  enumerated; [the bench-runs appendix](1209-the-usb-host-crate-runs-on-silicon/bench-runs.md) has what it showed, from [bench/xenon-2026-12-09](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/xenon-2026-12-09/README.md).
- **Done.** The crate's half of the gate, merged as
  [partsfoundry/universal_serial_bus_host@88c96aa](https://github.com/partsfoundry/universal_serial_bus_host/commit/88c96aa9aecf92ae7e16dcbd97e83e9dd900f182)
  (partsfoundry/universal_serial_bus_host#64): ten fixture directories under `tests/fixtures/`, each with
  the probe's bytes, what each find function answered and Linux's bytes; one integration test that
  repeats every answer; the README's hardware section naming `0.1.0-pre.3` and the controller class;
  and a `BUGS` line for the Ultra. `tests/fixtures/README.md` records every difference between the
  probe and Linux with its reason.
- **Outstanding.** The Ultra's `GET_MAX_LUN` timeout. The next run waits 1 s after
  `SET_CONFIGURATION` before `GET_MAX_LUN`, as Linux does. If the Ultra then answers, the `BUGS` line
  lifts and the crate's README says that a host waits; if it does not, the fault is in nife's
  control-IN path on this device. The gate does not wait for this run: condition 2 allows the
  `BUGS` line.
- **Outstanding.** The CH343 serial adapter (`1a86:55d3`) has no Linux reading, because it was not
  attached during the Linux boot. The gate counts condition 3 as met without it (the maintainer's
  provisional call of 2026-12-10, a two-way door). The next xenon session reads the adapter under
  Linux and adds its `linux-` files to the fixture directory.
- **Outstanding.** The SuperSpeed hub half named under Dependencies: nife's pin of a crate commit
  that has `set_hub_depth`, the probe sending it, and a crate that descends a SuperSpeed hub (the
  crate refuses a SuperSpeed hub descriptor today, so the drive behind that hub was not seen). It is
  not one of the gate's four conditions, so it does not hold the publish.

## Done when

- nife has merged the probe behind its feature, with the unit tests that hold its three
  never-rules.
- The session ran on xenon, its cleaned transcripts are in nife's `bench/`, and the checklist item
  links them.
- The crate has merged the fixtures, their Linux comparisons and their test.
- Each count condition of the publish gate holds, and the first-publish appendix of 1111 says so.

## Index row

The USB host crate has met one real device, a boot keyboard on xenon. A probe build of nife
enumerates every device on every port through hubs with the crate's plan, runs each class
module's find function and one read-only exchange per class, and logs every byte. The captures
become crate fixtures checked against Linux's reading of the same devices, with serial numbers
withheld. The first publish waits on this run; the tag does not.
