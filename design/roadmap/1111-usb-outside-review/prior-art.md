# Prior art

An appendix to [the milestone](../1111-usb-outside-review.md).

How the crate sits against what a user already knows. Downloads are from the crates.io API at the
time of the review (all-time / recent 90 days). The rows from `crab-usb` down come from a
reading of published source on 2026-12-01 (UTC). Their release dates and downloads are from the
crates.io API that day.

| implementation | scope | how it solves the same problems | what a user coming from it will miss here |
|---|---|---|---|
| OpenBSD `sys/dev/hid/hidkbd.c`, `sys/dev/usb/ukbd.c` | keyboards, boot and report protocol | `hidkbd_decode` ignores a report whose first key slot is `KEY_ERROR` (0x01), then emits modifier changes, then releases, then presses: the same order as `changes`; `ukbd` sends `SET_IDLE` 0 at attach | the translation table lives in `wskbd`, so the HID layer emits usages and not key codes |
| Linux `drivers/usb/core/config.c`, `drivers/hid/usbhid`, `drivers/hid/hid-input.c` (read for behavior only) | every device class | the configuration walk skips an endpoint descriptor shorter than 7 bytes with a notice, skips a descriptor for endpoint zero, skips a duplicate endpoint address, and repairs some `wMaxPacketSize` values; the keyboard is driven through the HID report descriptor, and `hid_keyboard[]` maps usages 0x00 to 0xff to `KEY_*` codes | report protocol, every usage page, LEDs, key repeat, quirks |
| U-Boot `common/usb_kbd.c` | boot keyboards only, polled | requires subclass 1 protocol 1 and the first interrupt IN endpoint; treats a slot value of 0 to 3 as no key; sends `SET_PROTOCOL` 0 and `SET_IDLE`; implements typematic repeat and the LED report in 730 lines | repeat and LEDs, which this crate's BUGS section leaves to the host |
| `usb` 0.3.0 (21.4k / 226) | constants only | holds the crates.io name; defines descriptor type and request constants with no parser | nothing: it is what a search for the name finds first |
| `usb-host` 0.1.3 (8.0k / 83), `usbh` 0.1.0 (1.5k / 7) | host-side traits and an experimental stack | trait shapes a host driver implements; both dormant (unverified beyond the release dates) | an implementation of either trait |
| `usb-device` 0.3.2, `usbd-hid` 0.10.2 (1.57M / 316k), `embassy-usb` | the device side | `usbd-hid` builds the boot keyboard report a device sends, the mirror of what this crate parses | nothing that applies: they are the other end of the cable |
| `keycode` 1.0.0 (224k / 65k) | key-code translation | maps between HID usages, evdev, Windows, macOS and web codes as data tables | a second numbering, if the consumer is not Linux-shaped |
| `crab-usb` 0.12.1 (released 2026-09-11; 35.5k / 19.2k), with its descriptor types in `usb-if` 0.8.0 (released 2026-08-20; 33.3k / 20.8k) | a full host stack: xHCI, EHCI and DWC2 controllers, enumeration and an async device type | needs an allocator; 234 matches for `unsafe` in its source; a descriptor it cannot read stops the walk with a log warning and no error | the controller drivers and the device model around the parser |
| `cotton-usb-host` 0.3.0 (released 2026-06-02; 3.5k / 288) | an embedded host stack | allocates in some paths; 63 matches for `unsafe`; skips a malformed descriptor silently | its controller driver and the enumeration around the parser |
| `embassy-usb-host` 0.1.0 (released 2026-05-03; 7.9k / 4.1k) | the host side for embassy's async drivers | no allocator; its descriptor parsing returns its I/O driver's error type, so it cannot run apart from that driver; its keyboard class does no press and release diffing | embassy's executors and drivers |
| `nusb` 0.2.9's `descriptors` module (released 2026-10-24; 2.50M / 1.19M) | user-space host access over the operating system's stack, std | a general descriptor iterator with typed views; `usb-if`'s descriptor types appear to copy it | std, and the operating system beneath it |
| `usb-stack` 0.3.0 (released 2026-11-20; 62 / 62) | a host-side boot keyboard report, among other things | its `Report::parse` appears to copy the reserved byte into `keys[0]` and drop the sixth key | nothing this crate lacks |

Where this crate differs: it parses only what a boot keyboard needs, in 1,100 lines, with no
allocation and no `unsafe`. It proves with Kani that the walk over device-chosen lengths is total
and accepts only an interrupt IN endpoint of at least eight bytes. No implementation above
carries a machine-checked proof of its descriptor walk. None offers a standalone parser with no
I/O and no allocator. None returns typed refusals with fuzzing and proofs behind them. What it costs: boot protocol only, one
keyboard per configuration, a usage table that stops at 0x8b, and a key vocabulary that is
Linux's (Decision 2).

Concrete example. OpenBSD's `hidkbd_decode` ignores a phantom report only when slot 0 holds 0x01;
U-Boot treats each slot independently and ignores values 0 to 3. This crate refuses the whole report
when any slot holds 1, 2 or 3 (`BootReport::parse`), which is stricter than both and is the right
reading of HID 1.11 Appendix B: a roll-over report describes no state at all.
