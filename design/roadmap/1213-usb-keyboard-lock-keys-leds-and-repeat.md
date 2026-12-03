---
status: PARTIAL
raised: 2026-12-02
milestone_dependencies: none
decision_dependencies: none
machine_requirements: an x86_64 PC with an xHCI controller behind an IOMMU, a monitor, its serial console, and a USB boot keyboard with a Caps Lock lamp
specific_machine: xenon (the one machine where nife's xHCI driver has typed, and where the gap was seen)
needs_person: yes
---
# 1213. USB keyboard Caps Lock, LEDs and key repeat

*(The number, title and slug are provisional. The branch that wrote this block is
`milestone/1213-usb-keyboard-lock-keys-leds-and-repeat`.)*

Ruled 2026-12-02 (UTC): raise it.

Reuse: `boot_keyboard` and `human_interface_device` in `partsfoundry/universal_serial_bus_host`, the
keymap in nife's `crates/video_terminal`, and the `Timer` and notification objects of milestone 106
(a wait that ends on either the interrupt or the deadline). Prior art read: OpenBSD's
`sys/dev/usb/ukbd.c` and `sys/dev/wscons/wskbd.c` at `cc04e42f8f`, FreeBSD's
`sys/dev/usb/input/ukbd.c` at `82417258d8`, and QEMU v11.1.2's `hw/usb/dev-hid.c`.

## Goal

A person at a USB keyboard presses Caps Lock and types capitals, sees the keyboard's lamp agree, and
holds a key down to repeat it. The driver stays confined, and unplugging and replugging the keyboard
leaves the lamp and the typed case in agreement.

## Evidence

- Caps Lock: on 2026-12-02 (UTC) calef typed at xenon on a USB keyboard, `c0f4:08f5`, and
  Caps Lock did not work. The image was nife's `lane/1060-xhci-bench-probe` at
  `d179b8d9f0f36b7a62486cb414dc702c4fe13303`.
- LEDs and key repeat: nobody tested these there. The records and the source show they are missing: `partsfoundry/universal_serial_bus_host`'s README `BUGS`, the `BUGS` of nife's
  `components/src/usb_keyboard_driver/main.rs`, and [notes/usb.md](../../notes/usb.md).

## What is built

- The crate builds the SET_REPORT request and the lights report
  (partsfoundry/universal_serial_bus_host#41), and its README's `BUGS` says lock state and repeat
  are the caller's. nife pins a commit that holds both.
- The keymap has Caps Lock, for the USB keyboard and the virtio keyboard alike, and
  `script/swish-check`'s USB keyboard boots type with it, at `nifeos/nife@8228189670`
  (nifeos/nife#4411).
- The driver sends the lamp state and repeats a held key, at `nifeos/nife@63128c464b`
  (nifeos/nife#4487). It holds a `Timer` and a `Notification` for the repeat.

## The gap

Done-when 4. Nobody has tried the lamp or the repeat on a real keyboard: no bench session has
run `nifeos/nife@63128c464b` or later.

The virtio keyboard's repeats come from the device, and `Keyboard::event` takes evdev value 2 as a
press.

## Scope

### nife

- `components/src/usb_keyboard_driver/`: send the lamp state on each change and once after an
  attach. Type the reports that arrive during that transfer. A keyboard that stalls or ignores the
  request keeps typing, so the driver does not wait for it.
- The same driver: repeat the last key pressed, and stop when that key goes up, another key goes
  down, or the keyboard leaves. Modifiers and lock keys do not repeat. A repeat that
  outlives its key types into a shell, so a missed release must not leave one running.
- `kernel/src/user/usb_keyboard_service.rs`: the timer and notification the repeat ruling below grants. Its
  `Spawn` literal is the driver's confinement claim, so a widened grant shows there and in
  notes/usb.md.
- `script/swish-check`: the gate steps below.

### Out of scope

- Num Lock and Scroll Lock. The keymap has no keypad and the console has no scroll lock, so there is
  nothing for either to act on. Their lamps stay off.
- Report-protocol keyboards, and a second keyboard. The driver drives one; more belong to
  milestone 618 (USB keyboards behind the console).
- Repeat for the virtio keyboard, whose device already repeats.

## Done when

1. Host tests cover the keymap: Caps Lock with and without shift, on letters, digits, punctuation
   and control chords, and across a held Caps Lock.
2. The crate's tests and Kani harnesses cover the request and the report as they cover its others.
3. Under QEMU, `script/swish-check`'s USB keyboard boot passes on aarch64, riscv64 and x86_64 with
   these steps added:
    - Caps Lock turns typed letters to capitals, and a second press turns them back.
    - A key held by the monitor's `sendkey` with a hold time produces more than one byte, and
      produces none after the release.
    - Keys sent right after Caps Lock all arrive.
    - The emulated keyboard's LED state follows. QEMU's `usb-kbd` passes a SET_REPORT to its VNC
      server, which sends a client the LED state; no boot of ours has exercised that path. If it
      does not serve, the gate proves only that the request was answered, and says so.
4. On xenon, with the keyboard named above, a person sees:
    - Caps Lock change the case and the lamp together, through several presses;
    - a held key repeat at a usable delay and rate, and stop at once on release;
    - no key lost when typing fast across a Caps Lock press;
    - lamp and case agreeing after they pull the keyboard and plug it back in.

QEMU cannot show that a lamp lit, that a real keyboard accepts the request, that a low-speed
keyboard loses no key during the transfer (it models no low-speed device), or that the repeat rate
feels right. Step 4 is the only evidence for those.

The bench run records the keyboard's vendor and product numbers and the nife commit in the bench
log, and notes/usb.md's table is updated to name the keyboards tried.

## Follow-on

- **Done.** Done-when 1; 2 in partsfoundry/universal_serial_bus_host#41; and 3 in
  `nifeos/nife@63128c464b` (nifeos/nife#4487), whose merge queue run 47216434718 passed
  `script/swish-check` on the three architectures.
  For the LED state in 3, the QEMU CI builds has no VNC. The gate reads the capture QEMU's `usb-kbd`
  keeps of its transfers (`pcap`), and proves only that the keyboard answered the request.
- **Outstanding.** Done-when 4, on xenon, with an image built from `nifeos/nife@63128c464b` or later.
  Beyond its steps: hold Caps Lock for three seconds, and the case and the lamp change once. Type 200
  known characters quickly across several Caps Lock presses, and all arrive once each.
- **Outstanding.** notes/usb.md's account of the driver's two grants, in nifeos/record#404.

## Decisions

### What times a repeat

Open to an architect. The maintainer rules it provisionally: the driver, with a `Timer` and a
notification. A later change can withdraw the grant, so this is a two-way door.

- The delay and rate are then the same on every keyboard. HID 1.11's Appendix F.4 has the host time
  repeats, and OpenBSD's `wskbd` times them from a host timer too.
- It widens what the driver holds, and so its stated authority. The driver must wait on its
  interrupt and a deadline together, which `net_stack` already does through milestone 106's objects.
- Refused: a nonzero SET_IDLE. The device resends a held report and the driver counts resends, so
  the driver gains no grant. But a keyboard may stall SET_IDLE, which the driver tolerates, and then
  nothing repeats on that keyboard.

### What the crate publishes

Ruled 2026-12-02 (UTC), option A: `universal_serial_bus_host` builds only the SET_REPORT request and
the lights report. Lock state and repeat timing are the caller's, so nife keeps both. The virtio
keyboard needs the same Caps Lock, and a timer is the caller's. A ruling of 2026-12-03
(UTC) ratifies the crate's names for the request and the report.

## Index row

A USB keyboard's Caps Lock, lamps and key repeat. The keymap has Caps Lock, and the
driver sends the lamp state and times a repeat, provisionally. QEMU shows the request accepted and
the key repeating. No one has tried the lamp or the repeat on xenon. The crate builds the request and
the report, and nife keeps lock state and repeat timing.
