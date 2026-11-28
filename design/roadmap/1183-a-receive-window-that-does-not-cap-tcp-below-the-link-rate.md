---
status: NOT-STARTED
raised: 2026-11-28
promoted_from: a-receive-window-that-does-not-cap-tcp-below-the-link-rate
milestone_dependencies: 494
decision_dependencies: unwritten
machine_requirements: x86_64 PC with an Intel I219 and a wired gigabit peer
specific_machine: xenon (the 532.621 Mbit/s baseline came from it, against this peer)
needs_person: yes
---
# 1183. A receive window that does not cap TCP below the link rate

*(The number is provisional. The branch that wrote this block is
`proposal/a-receive-window-at-link-rate`.)*

Ruled 2026-11-28 (UTC): calef promoted this proposal to a milestone, on nifeos/record#109. The
three forks below stay open until he rules on each.

Raised by the lane that read xenon's wired run, nifeos/nife#4187.

Name: provisional.

Reuse: smoltcp 0.14.0, which `net_stack` already uses, implements RFC 7323 window scaling and
offers it on every connection it opens. It needs nothing from outside the tree, and nobody
has to write scaling code. The constants below are the whole change, with the ring sizes in
partsfoundry/e1000e and partsfoundry/designware_ethernet.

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
| a full window fits a polled ring, less the slot held back: `(RECEIVE_ENTRIES - 1) * 1460` | 16 entries in both partsfoundry/e1000e and partsfoundry/designware_ethernet, so 21,900 bytes | 5,516 bytes |
| sixteen open TCP sockets fit three quarters of the heap: `SOCKETS * (TCP_RECEIVE_BUF + SOCK_BUF)` | 16 × 18,432 = 294,912 bytes, against 3/4 of `HEAP_MAXIMUM` (96 pages, `components/src/socket_server.rs`) = 294,912 bytes | none |

So no larger window compiles without moving the ring, the heap, or the socket count. The heap
pairs with the spawn service's `NET_SERVER_BUDGET_PAGES` (128 pages) in
`kernel/src/user/virtual_io_service.rs`, and that page says both move together.

## The work

1. Raise `TCP_RECEIVE_BUF` to the size fork 1 picks.
2. Raise `RECEIVE_ENTRIES` in partsfoundry/e1000e and partsfoundry/designware_ethernet so the ring
   bound holds, as fork 3 picks. Each lands in its own crate first, and nife bumps the pinned
   revision in `components/Cargo.toml` after.
3. Raise `HEAP_MAXIMUM` and `NET_SERVER_BUDGET_PAGES` together so the heap bound holds, as fork 2
   picks.
4. Rerun `cargo xtask network-bench` on QEMU's `e1000e`, then the wired run on xenon with the same
   peer and the same capture, and commit both beside the 2026-11-28 run.

## Done when

- A wired xenon run against the same peer and adapter drains 100 MiB above 532.6 Mbit/s.
- Its peer capture shows the window is not the bound. Pauses with less than one segment of room
  are a minority of all pauses, where today they are 10,955 of 11,451. Or the rate is above what
  the advertised window allows over the measured round trip.
- The capture records the window and the window scale xenon's SYN offers.
- The ring and heap bounds in `components/src/socket_table.rs` still compile, with the new
  numbers.

## The forks

Each has a recommendation. calef has ruled on none of them yet, and
`decision_dependencies` says so.

### Fork 1: how big, and whether to scale

Window scaling costs no new code. smoltcp turns it on by itself once the buffer reaches 65,536
bytes. So the real question is the size, and whether the wire shows a nonzero shift.

| option | covers 1 Gbit/s up to a round trip of | wire-visible change | ring entries needed |
|---|---|---|---|
| A. 32 KiB, unscaled | 262 us, above the p90 (255 us) and below the p99 (277 us) | a larger window value only | 24 |
| B. 65,535 bytes, the largest unscaled window | 524 us | a larger window value only; the SYN still offers shift 0 | 46 |
| C. 128 KiB or more, scaled | 1 ms or more | the SYN offers shift 1 or more, and the peer must accept it | 91 or more |
| D. grow each connection's buffer as it runs, as Linux's receive autotuning does (recalled, not read) | depends | as C | as C |

Recommended: B. It covers this link with twice the round trip measured, and nothing new appears
on the wire. A leaves no margin over the p99 round trip, so a rerun could still be window-bound.
C pays at least twice the memory and ring of B for links the tree does not drive yet. A routed path or
the Wi-Fi run's 1.4 ms pauses would want it, but nothing drives those now. D refuses itself here:
smoltcp's `SocketBuffer` does not resize in place, so it is machinery for a case nobody has. I
would choose B if every option cost the same work, so this is not about effort.

### Fork 2: the memory, per connection

Every TCP socket pays its whole receive buffer from the heap when it opens, whether it moves data
or not. The heap bound assumes all sixteen sockets are TCP at once.

| option | per connection | heap for 16 sockets (B's size) | budget |
|---|---|---|---|
| a. grow the heap to hold sixteen full windows | 67,583 bytes (B plus the 2 KiB send buffer) | 1,081,328 bytes, so `HEAP_MAXIMUM` of 352 pages | `NET_SERVER_BUDGET_PAGES` of 384, about 1 MiB more than today, never reclaimed |
| b. keep the heap and allow only some sockets the large window | 67,583 bytes for those, 18,432 for the rest | as today | as today |
| c. lower `SOCKETS` | 67,583 bytes | 96 pages holds 4 such sockets | as today |

Recommended: a. One extra mebibyte is small on a PC or on radon, and it keeps one buffer
size and one bound. Option b adds a second kind of TCP socket and a rule for who gets which, so
it has more places to be wrong. Option c turns a client's fifth connection into a refusal. The
cost of a is that nothing reclaims `net_stack`'s regions, so the stack holds the mebibyte for its
life.

### Fork 3: the ring that must hold a window

The bound says a full window fits the polled receive ring, so a burst is never dropped for want of
a slot. B needs 46 entries.

| option | descriptors | receive buffers per NIC |
|---|---|---|
| i. 64 entries in both crates | 1 KiB, inside the one page they have today | 128 KiB of DMA memory, up from 32 KiB |
| ii. 48 entries | 768 bytes | 96 KiB |
| iii. keep 16 and drop the bound, since the poll drains frames about four times faster than the wire delivers them | 256 bytes | 32 KiB |

Recommended: i. A power of two keeps index arithmetic a mask, and the descriptor page has the
room. Option iii trades a bound that holds by construction for one bench run's drain rate, which
milestone 1181 (the `e1000e` driver waits on a receive interrupt instead of polling) is about to
change. This change lands in two crates outside nife, so their maintainers act on it first.

## Index row

xenon's wired TCP rate stops at 532.6 Mbit/s because the 16 KiB receive window cannot cover a
gigabit link's round trip. This sizes the window, the heap and the receive rings so the link rate,
not the window, is the bound.
