# Done when, on a host, in CI and on hardware

An appendix to [the milestone](../1060-extensible-host-controller-interface-outside-review.md).

- P0-1 has closed: `Cargo.toml` describes what the crate holds, carries `xhci` and `usb` among its
  keywords, and has no comment that points outside the repository.
- The weekly `mutation` verdict passes on `main`, with `src/verification.rs` excluded and each
  equivalent mutant exempted with the constant that proves it equivalent (P1-1).
- The README has a section a stranger can follow to build, test, prove and falsify, the Kani
  install line copies as one line, and `docs/stranger-test.md` carries a date with no open finding
  against the README (P1-2).
- `context::endpoint` takes an `EndpointType`, keeps the mask, and its harness and patch prove the
  mask (P1-3).
- `EventRing`, `ProducerRing` and the README state the read order, the write order and the fences
  a driver needs (P1-4).
- `EventRing::new` and `ProducerRing::new` refuse sizes outside the bounds read from the
  specification text, through `MINIMUM_SEGMENT_ENTRIES` and `MAXIMUM_SEGMENT_ENTRIES`, and the
  harnesses and the fuzz range cover only the accepted sizes (P1-5).
- Every code the crate hands back has a public name, `completion::name` exists, and `cargo doc`
  shows them (P1-8).
- `#![forbid(unsafe_code)]` is in force and the fuzz caller publishes crash inputs (P1-9).
- The callers pin a template release that carries the mutation stack, `check / mutation-diff` is a
  required check that reports, and `mutation.yml` has one green full run on `main` (P1-10).
- `Capabilities::port_status_and_control` returns `Option<u64>`, and the fuzz target asserts
  `None` for port 0 and past `maximum_ports` (P1-11).
- `PortDebounce::sample` and `TransferRequestBlock::setup` use the two enums, `ProducerRing` has
  `try_enqueue` and `complete`, and `cargo run --example fake_controller` prints each TRB it
  consumes (P1-12, P1-13).
- The documentation of `Event::Transfer` says the pointer is a TRB address only while the driver
  issues no Event Data TRBs, and the variant has no `event_data` field (P1-14).
- P1-6 and P1-7 have closed, and each P1 item closed by a pull request in the crate's repository,
  recorded in this block's Follow-on. The release review has ratified or renamed every provisional name of P1-3, P1-8, P1-12
  and P1-13.
- `cargo test`, `cargo kani`, `cargo mutants` (none missed, none unexempted) and the three fuzz
  targets pass at the commit any tag lands on, and every new harness arrives with its patch.
- Each P2 item has closed or become an entry in the README's `BUGS`, with its door and size.
- Nothing goes to crates.io, and nobody places a tag without a separate go of the architect.

## What needs hardware

The review ran none of these. Each needs a machine with an xHCI controller and a person at it, and
closes with a dated bench record or a README `BUGS` line naming it as unrun.

- The legacy support handoff on a controller whose firmware holds the BIOS semaphore: the semaphore
  clears, the system management interrupt enables clear, the events acknowledge, and the controller
  runs afterward.
- The port debounce on silicon: ports reappear after the controller reset within the stable
  interval, the driver believes a plugged device after its last bounce, and the timeout fires on
  nothing.
- A device on a USB 3 root port, speed id 4 or 5, and the pairing of that port with its USB 2 twin
  (P2-6).
- A controller with 64-byte contexts (`HCCPARAMS1.CSZ` set) and a nonzero scratchpad count,
  neither of which QEMU's controller presents.
- An event ring wrap on silicon, with the busy bit cleared on each dequeue pointer write (P2-4).
- A command ring wrap, so real hardware follows the link TRB and the toggled cycle.
- A stall on endpoint 0, and the Reset Endpoint and Set TR Dequeue Pointer recovery.
- A controller whose Supported Protocol capability defines speed ids other than the defaults.

## What the 2026-12-02 (UTC) run on xenon showed

One boot of the probe image on xenon's Intel 200-series PCH controller; the bench record is
[bench/xenon-2026-12-02](https://github.com/nifeos/nife/blob/5f37e63c60ca7ed1426a1651cc71d50346ac3b49/bench/xenon-2026-12-02/README.md)
at nifeos/nife@5f37e63c60.

- Legacy support handoff: not presented. `USBLEGSUP` read `0x00002201`, so the firmware held nothing.
- Debounce: boot and nine hot plugs each settled after 100 ms with no bounce and no timeout. No
  device bounced.
- USB 3 port: speed id 4 on ports 19 and 21, one drive by the operator's word; the driver attached
  only the last connect, which read `154b:1006`. Port 21 pairs with port 7, inferred from a device that
  appeared on port 7 after the drive left. Port 19's twin is unknown, and no device reported speed id 5.
- Scratchpads: 34 of 34 and `HCH=0` while running. 64-byte contexts: not presented, `CSZ` is 0.
- Event ring: laps 1 to 7, the busy bit written and read back clear. The read does not prove it was set.
- Command ring: 511 of 511 No Op commands, 2 laps, PASS.
- Endpoint 0: ten stalls recovered, eight on the keyboard, one each on the boot stick and the drive.
- Speed ids: the USB 3 table holds ids 1, 2 and 3 at 1248, 2496 and 4992 Mb/s, the first rows of the
  SSIC example in xHCI 1.2 Table 7-12. The drive reported id 4, which that table does not define.
  Section 7.2 allows no implied ids when a count is nonzero, so this is the controller departing
  from the specification, not a misread field. The run saw one drive at one speed.

Observed beside the checks: on that boot's image, Caps Lock did not work, by the operator's report
([milestone 1213 (USB keyboard Caps Lock, LEDs and key repeat)](../1213-usb-keyboard-lock-keys-leds-and-repeat.md)),
and the 4K screen showed 10 rows of text.

## What the 2026-12-09 (UTC) run on xenon showed

One boot of the port probe image on the same controller, with the driver at
`extensible_host_controller_interface` pin `9a5245d5`; the bench record is
[bench/xenon-2026-12-09](https://github.com/nifeos/nife/blob/a90523e431959a3c302a3848e933080c13af2fb3/bench/xenon-2026-12-09/README.md).

- USB 3 ports and their USB 2 twins: the front jack 17 and 1; the rear jacks 19 and 4, 20 and 5,
  21 and 7, 22 and 3. Port 21's pairing agrees with the 2026-12-02 inference.
- Speed ids: 4 on every SuperSpeed connect, on ports 17, 19, 20, 21 and 22. None reported 5.
- Debounce: boot and ten hot plugs each settled after 100 ms with no bounce in 4 samples. Several
  half-inserted wiggles by hand showed as one connect; no bounce was provoked.
- Endpoint 0: 13 stalls, each recovered by Reset Endpoint and a device descriptor read.
- Legacy support handoff and 64-byte contexts: not presented, as on 2026-12-02.
