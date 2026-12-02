---
status: BUILT
raised: 2026-11-28
built: 2026-11-29
promoted_from: a-receive-window-that-does-not-cap-tcp-below-the-link-rate
milestone_dependencies: 494
decision_dependencies: none
machine_requirements: x86_64 PC with an Intel I219 and a wired gigabit peer
specific_machine: xenon (the 532.621 Mbit/s baseline came from it, against this peer)
needs_person: yes
---
# 1183. A receive window that does not cap TCP below the link rate

*(The number is provisional. The branch that wrote this block is
`proposal/a-receive-window-at-link-rate`.)*

Ruled 2026-11-28 (UTC): calef promoted this proposal to a milestone, on nifeos/record#109. All three forks
(the size, the memory and the ring) are ruled below.

Raised by the lane that read xenon's wired run, nifeos/nife#4187.

Name: provisional.

Reuse: smoltcp 0.14.0, which `net_stack` already uses, implements RFC 7323 window scaling and
offers it on every connection it opens. It needs nothing from outside the tree, and nobody
has to write scaling code. The constants below are the whole change, with the ring sizes in
partsfoundry/e1000e_ethernet and partsfoundry/designware_ethernet_quality_of_service.

## The problem

xenon's I219 drained 100 MiB from a wired gigabit peer at 532.621 Mbit/s, and its receive window
is what stopped it. Neither end is slow. The peer sends within 6 us (p50) of an acknowledgment
reaching it. xenon's poll work is 3 us or less per frame at p50, and it acknowledges within 15 us.

The window is 16,384 bytes. The round trip at the peer is 243 us at p50. 16,384 bytes per 243 us
is about 539 Mbit/s, which is the rate measured. A gigabit link over that round trip needs about
30 KB in flight (34.6 KB at the p99 round trip of 277 us).

The evidence is `bench/xenon-2026-11-28/` at nifeos/nife@2ae0012b8b3be38f4e7c6dc47aaf826190c565ff
(#4187's head, not yet merged):

- [The README's section on the wired run](https://github.com/nifeos/nife/blob/2ae0012b8b3be38f4e7c6dc47aaf826190c565ff/bench/xenon-2026-11-28/README.md#the-wired-run)
  gives the image, the hashes and the reading above.
- [wired-run-peer-capture.txt](https://github.com/nifeos/nife/blob/2ae0012b8b3be38f4e7c6dc47aaf826190c565ff/bench/xenon-2026-11-28/wired-run-peer-capture.txt)
  reduces the peer's capture. In 10,955 of 11,451 pauses the peer had less than one 1460-byte
  segment of window left (324 bytes at p50). xenon's SYN offers 16,384 bytes with window scale 0.
- [wired-run.log](https://github.com/nifeos/nife/blob/2ae0012b8b3be38f4e7c6dc47aaf826190c565ff/bench/xenon-2026-11-28/wired-run.log)
  is the console, with `to reply` and the per-frame poll cost.

Window scale 0 means the option is present with a shift of zero, not absent. smoltcp sends
`window_scale: Some(remote_win_shift)` on an active open, and the shift is the receive buffer's
bit length less 16 (`Socket::new` and the SYN case of `Socket::dispatch` in smoltcp's
`src/socket/tcp.rs`). A 16 KiB buffer gives 0.

## Where the 16 KiB comes from

`TCP_RECEIVE_BUF` in `components/src/socket_table.rs` is `16 * 1024`. `open_tcp` and
`arm_listener` in `components/src/socket_operations.rs` give every TCP socket a buffer of that size.
Two compile-time bounds in `components/src/socket_table.rs` hold it there, and both are already
tight or close to it:

| bound | today | room |
|---|---|---|
| a full window fits a polled ring, less the slot held back: `(RECEIVE_ENTRIES - 1) * 1460` | 16 entries in both partsfoundry/e1000e_ethernet and partsfoundry/designware_ethernet_quality_of_service, so 21,900 bytes | 5,516 bytes |
| sixteen open TCP sockets fit three quarters of the heap: `SOCKETS * (TCP_RECEIVE_BUF + SOCK_BUF)` | 16 × 18,432 = 294,912 bytes, against 3/4 of `HEAP_MAXIMUM` (96 pages, `components/src/socket_server.rs`) = 294,912 bytes | none |

So no larger window compiles without moving the ring, the heap, or the socket count. The heap
pairs with the spawn service's `NET_SERVER_BUDGET_PAGES` (128 pages) in
`kernel/src/user/virtual_io_service.rs`, and that page says both move together.

## The work

1. Raise `TCP_RECEIVE_BUF` to 65,535 bytes, as fork 1 rules.
2. Raise `RECEIVE_ENTRIES` to 64 in partsfoundry/e1000e_ethernet and partsfoundry/designware_ethernet_quality_of_service, as
   fork 3 rules. Each lands in its own crate first, and nife bumps the pinned revision in
   `components/Cargo.toml` after.
3. Raise `HEAP_MAXIMUM` to 352 pages and `NET_SERVER_BUDGET_PAGES` to 384 together, as fork 2
   rules.
4. Rerun `cargo xtask network-bench` on QEMU's `e1000e`, then the wired run on xenon with the same
   peer and the same capture, and commit both beside the 2026-11-28 run.

## Done when

- A wired xenon run against the same peer and adapter drains 100 MiB above 532.6 Mbit/s.
- Its peer capture shows the window is not the bound: the advertised window over the measured
  round trip allows more than the measured rate (ruled 2026-11-29 UTC).
- The capture records the window and the window scale xenon's SYN offers.
- The ring and heap bounds in `components/src/socket_table.rs` still compile, with the new
  numbers.

## The result

nifeos/nife#4196 built it. xenon's wired run on 2026-11-29 (UTC) drained 100 MiB at
941.639 Mbit/s, against the 532.621 Mbit/s that the 16 KiB window allowed. That is 99.2% of the
949.3 Mbit/s TCP can carry on a gigabit line, where each 1460-byte segment costs 1538 bytes of wire
time. The link check read one gigabit, full duplex, with 0 CRC errors and 0 missed frames.

- xenon's SYN offers 65,535 bytes at window scale 0.
- That window over the peer's p50 round trip, 65,535 bytes per 490 us, allows about 1,070 Mbit/s,
  more than the line carries. So the line is the bound and the window is not.
- The peer still stops with less than one segment of room in 6,480 of 7,016 pauses. The window is
  larger than the line needs, so the extra bytes wait in a queue on the way to xenon. The round
  trip grows from 243 us to 490 us at p50 while that queue drains at line rate. xenon's own buffer
  stays nearly empty: its `room` averages 61,762 of 65,535 bytes.
- QEMU's `e1000e` rehearsal ends as expected, and its advertised window reaches 65,535 bytes.

The evidence is `bench/xenon-2026-11-28/` at nifeos/nife@5934880b0ff8653a8df8bb8662078147b4a7bf9d
(#4196's head):

- [The README's section on this run](https://github.com/nifeos/nife/blob/5934880b0ff8653a8df8bb8662078147b4a7bf9d/bench/xenon-2026-11-28/README.md#the-wired-run-with-a-65535-byte-window) gives
  the image, the hashes and the reading above.
- [wired-run-1183-peer-capture.txt](https://github.com/nifeos/nife/blob/5934880b0ff8653a8df8bb8662078147b4a7bf9d/bench/xenon-2026-11-28/wired-run-1183-peer-capture.txt) reduces the peer's
  capture.
- [wired-run-1183.log](https://github.com/nifeos/nife/blob/5934880b0ff8653a8df8bb8662078147b4a7bf9d/bench/xenon-2026-11-28/wired-run-1183.log) is the console.

## The forks

### Fork 1: the size (ruled)

Ruled 2026-11-28 (UTC): the window is a fixed 65,535 bytes, the largest window the unscaled field
carries (64 KiB less one byte). It covers 1 Gbit/s up to a 524 us round trip, twice the round trip
measured. The SYN still offers shift 0, so the wire shows only a larger window value. smoltcp would
turn scaling on at 65,536 bytes, one byte more, so the constant is 65,535 and not `64 * 1024`.
The ring needs 46 entries to hold it, which fork 3 sizes.

Growing each connection's buffer as it runs, as receive autotuning does, is separate work with its
own proposal, and this milestone does not wait on it.

### Fork 2: the memory (ruled)

Ruled 2026-11-28 (UTC): the heap grows. `HEAP_MAXIMUM` in `components/src/socket_server.rs` rises
to 352 pages and `NET_SERVER_BUDGET_PAGES` in `kernel/src/user/virtual_io_service.rs` to 384, about
1 MiB more than today. Every TCP socket keeps the full window, and `SOCKETS` stays 16.

Each connection costs 67,583 bytes, the window plus the 2 KiB send buffer, and sixteen cost
1,081,328 bytes, inside three quarters of 352 pages. Nothing reclaims `net_stack`'s regions, so the
stack holds the extra mebibyte for its life. Growing a buffer only for a connection that uses it is
the separate autotuning work.

### Fork 3: the ring (ruled)

Ruled 2026-11-28 (UTC): `RECEIVE_ENTRIES` rises to 64 in both partsfoundry/e1000e_ethernet and
partsfoundry/designware_ethernet_quality_of_service. The descriptors take 1 KiB, inside the one page they have today,
and each card's receive buffers take 128 KiB of DMA memory, up from 32 KiB. A full window needs 46
entries, so the bound in `components/src/socket_table.rs` holds by construction, and a power of
two keeps index arithmetic a mask. The change lands in each crate first, and nife's pin bump
follows.

## Follow-on

- **Milestone 1184.** Milestone 1184 (receive-buffer autotuning in `net_stack`) grows a
  connection's buffer only when the connection uses it, which forks 1 and 2 leave to it.

## Index row

xenon's wired TCP rate stops at 532.6 Mbit/s because the 16 KiB receive window cannot cover a
gigabit link's round trip. This sizes the window, the heap and the receive rings so the link rate,
not the window, is the bound.
