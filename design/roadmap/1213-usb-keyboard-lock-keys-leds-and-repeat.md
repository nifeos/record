---
status: NOT-STARTED
raised: 2026-12-02
milestone_dependencies: none
decision_dependencies: unwritten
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

- **Caps Lock, seen.** On 2026-12-02 (UTC) calef typed at xenon on a USB keyboard, `c0f4:08f5`, and
  Caps Lock did not work. The image was nife's `lane/1060-xhci-bench-probe` at
  `d179b8d9f0f36b7a62486cb414dc702c4fe13303`.
- **LEDs and key repeat, not tested there.** That they are missing is known from the records and the
  source: `partsfoundry/universal_serial_bus_host`'s README `BUGS`, the `BUGS` of nife's
  `components/src/usb_keyboard_driver.rs`, and [notes/usb.md](../../notes/usb.md).

## The gap

Read at nife `0f35dc88e` and at the crate commit it pins,
partsfoundry/universal_serial_bus_host@5ee8dd30a2643d1b91211d933d162006a6d36f9b.

- **Caps Lock is decoded, then dropped.** The crate's `evdev_code` turns usage 0x39 into evdev 58.
  The keymap's `MAXIMUM_CODE` is 57, so 58 has no row, and `Keyboard` holds shift and control state
  but no lock state. The virtio keyboard's driver uses the same keymap, so it has the same gap.
- **The driver never sends a SET_REPORT.** No crate module builds the request: that is P2-7 of
  milestone 1148 (`universal_serial_bus_host`, the release review), which is open. `transfer` in the
  driver can run a host-to-device data stage, but nothing fills the buffer for one.
- **A key pressed while the driver waits for a command is lost.** The driver's `wait_for` drops
  every event but a port change. Today those waits fall at attach and at recovery. An LED update
  waits in the middle of typing, so every Caps Lock press would open the window. A dropped report
  also leaves its buffer off the ring.
- **Nothing generates repeats.** The driver calls `set_idle_forever`, so a held key sends nothing
  more. It blocks on its interrupt alone. It holds the interrupt, the attach endpoint and the report
  endpoint, and no timer.

The virtio keyboard's repeats come from the device, and `Keyboard::event` takes evdev value 2 as a
press.

## Scope

### partsfoundry/universal_serial_bus_host

- The SET_REPORT request and the keyboard's output report, under milestone 1148's P2-7, which keeps
  the interface and the names. It lands there first, then nife's pin moves.
- The README's `BUGS` bullets on lock state and repeat, restated to say what the crate leaves to its
  caller.

### nife

- `crates/video_terminal`: Caps Lock in `Keyboard`. It inverts shift for letters alone, leaves
  control chords as they are, and toggles on a press but not on a repeat. This needs neither of the
  other two parts and fixes the virtio keyboard too, so it can land first.
- `components/src/usb_keyboard_driver.rs`: send the lamp state on each change and once after an
  attach. Keep the reports that arrive during that transfer. A keyboard that stalls or ignores the
  request keeps typing, as with the two requests the driver already tolerates.
- The same driver: repeat the last key pressed, and stop when it is released, when another key is
  pressed, or when the keyboard leaves. Modifiers and lock keys do not repeat. A repeat that
  outlives its key types into a shell, so a missed release must not leave one running.
- `kernel/src/user/usb_keyboard_service.rs`: whatever grant the repeat ruling below settles. Its
  `Spawn` literal is the driver's confinement claim, so a widened grant shows there and in
  notes/usb.md.
- `script/swish-check`: the gate steps below.

nife#4304 (a keyboard behind hubs) and nife#4297 (the 1060 bench probe) both rewrite the driver. The
driver work builds on whichever has landed.

### Out of scope

- Num Lock and Scroll Lock. The keymap has no keypad and the console has no scroll lock, so there is
  nothing for either to act on. Their lamps stay off.
- Report-protocol keyboards, and a second keyboard. Only one is driven today; more belong to
  milestone 618 (USB keyboards behind the console).
- Repeat for the virtio keyboard, whose device already repeats.

## Done when

1. Host tests cover the keymap: Caps Lock with and without shift, on letters, digits, punctuation
   and control chords, and across a held Caps Lock.
2. The crate's request and report are tested and proved as its other requests are.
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
    - lamp and case agreeing after the keyboard is pulled and plugged back in.

QEMU cannot show that a lamp lit, that a real keyboard accepts the request, that a low-speed
keyboard loses no key during the transfer (it models no low-speed device), or that the repeat rate
feels right. Step 4 is the only evidence for those.

The bench run records the keyboard's vendor and product numbers and the nife commit in the bench
log, and notes/usb.md's table says which keyboards were tried.

## Open decisions

Both are for an architect. Neither is settled by raising this block.

### What times a repeat

- **Recommended: the driver, with a `Timer` and a notification.** The delay and rate are then the
  same on every keyboard. HID 1.11's Appendix F.4 has the host time repeats, and OpenBSD's `wskbd`
  times them from a host timer too. It widens what the driver holds, and the driver must wait on its
  interrupt and a deadline together, which milestone 1181 (the `e1000e` driver waits on a receive
  interrupt) does for a network card.
- **A nonzero SET_IDLE.** The device resends a held report and the driver counts resends. Nothing is
  granted. But a keyboard may stall SET_IDLE, which the driver tolerates, and then nothing repeats
  on that keyboard.

The grant can be withdrawn later, so this is not a one-way door. It is here because it changes the
driver's stated authority.

### What the crate publishes

One-way once the crate is on crates.io. Lock state and repeat timing could sit in
`universal_serial_bus_host` or in nife. Recommended: the crate builds the request and the report,
and nife keeps both states, because the virtio keyboard needs the same Caps Lock and a timer is the
caller's. The names are the architect's either way.

## Index row

A USB keyboard's Caps Lock, lamps and key repeat. Caps Lock was seen not to work on xenon on
2026-12-02 (UTC); the keymap drops the key, no module builds SET_REPORT, and the driver has no timer.
Two open decisions: what times a repeat, and what the crate publishes.
