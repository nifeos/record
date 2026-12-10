# Bench runs

An appendix to [the milestone](../1209-the-usb-host-crate-runs-on-silicon.md). It holds what each
xenon session of the probe showed.

## xenon, 2026-12-09 (UTC)

Five boots of the probe on xenon, with `universal_serial_bus_host` pinned at `80d6c11a`, one of the
port probe and one of SystemRescue 13.03 as the Linux control: [bench/xenon-2026-12-09](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/xenon-2026-12-09/README.md).

- Every device on a root port or behind the USB 2 hub enumerated. The SuperSpeed hub enumerated and
  the drive behind it did not, since the crate does not descend a SuperSpeed hub.
- Mass storage: two drives answered `GET_MAX_LUN` and `INQUIRY`. SanDisk's Ultra (`0781:556c`)
  timed out on `GET_MAX_LUN` after 5 s in all five boots, as the boot stick and as a plain device.
  Linux sends the same setup packet 1.027 s after `SET_CONFIGURATION` and gets one byte in 119 µs.
- Boot keyboard and boot mouse: 32 reports each in one boot, the window's cap, the mouse with
  both signs of motion and a button.
- CDC ACM: a CH343 answered `SET_LINE_CODING`, and the line coding read back unchanged.
- A HID device that is not a boot device: a USB microphone's report descriptor, 24 items.
- Linux read the same HID report descriptors byte for byte. It also read a keyboard's second
  interface (115 bytes), which the probe does not read.
