---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: the-e1000e-interrupt-wait-that-stalls-for-tens-of-milliseconds
milestone_dependencies: 1181
decision_dependencies: none
machine_requirements: an I219 or 82574L behind an IOMMU, cabled to a gigabit peer
specific_machine: xenon (the only machine that has shown the stall)
needs_person: yes
---
# 1289. The `e1000e` interrupt wait that stalls for tens of milliseconds

Raised 2026-11-29 (UTC) by lane `lane/1181-e1000e-receives-by-interrupt`, while reading xenon's runs for milestone 1181 (the `e1000e` driver waits on a receive interrupt instead of polling).

Reuse: milestone 1181's receive trace in `cargo xtask network-bench`, its peer loop and its log format. They already time every wait and count the frames each wake takes. No outside crate applies, since the question is about nife's own wake path on one NIC.

Name: provisional. The lane mints no name.

## The gap

Both of xenon's interrupt runs hold one wait far longer than any other. The logs and their readings are in nifeos/nife's `bench/xenon-2026-11-28/README.md`.

| run | window | longest wait | rate |
|---|---|---|---|
| "The interrupt run" | 16 KiB | 34.0 ms | 344.978 Mbit/s |
| "The interrupt run with a 65,535-byte window" | 65,535 bytes | 46.1 ms | 885.961 Mbit/s |
| the two polled wired runs, for comparison | 16 KiB and 65,535 bytes | 302 us at most (`gap`) | 532.621 and 941.639 Mbit/s |

What the 65,535-byte run shows about its long wait:

- It is the `max` of `interrupt`, `gap`, `to frame` and `ack->data` alike, so one wait accounts for all four.
- When it ended, the ring held about a full window: `per poll` peaks at 43 frames, and 65,535 bytes is about 45 segments. The frames had arrived and sat unread.
- Without that wait the transfer would take about 0.900 s, about 932 Mbit/s. That is arithmetic on one wait, not a measurement.

The trace times each wait from its start to the wake. It does not record what ended the wait or when the NIC raised its message. Reading the code finds no lost wakeup: the kernel counts a signal with no waiter blocked, nothing masks MSI on x86_64, and `net_stack` reads ICR after each wake. So the cause is open.

## The work

1. Measure first. For each wait in the transfer, record enough to say what ended it:
   - when the NIC's MSI reached the kernel's handler, and how many messages arrived during the wait;
   - when the handler made the waiter runnable, which core's queue took it, and when it ran;
   - the ICR value read after the wake, and the receive ring's head and tail at that moment;
   - from a capture on the peer, whether the peer sent through the wait or paused.

   Then show which of those spans holds the tens of milliseconds, on xenon, in both windows.
2. Decide the fix with that data in hand. This proposal names none. If the span is in nife's scheduler or interrupt path, the fix is there. If it is the NIC or the peer, the record is the measurement, and the bench readings say so.
3. If a fix lands, a xenon run whose longest wait is within the polled runs' range is its evidence, beside the measurement.

## Index row

xenon's `e1000e` interrupt runs each hold one receive wait of 34 to 46 ms, with the ring full when it ends, against at most 302 us polled. This measures what ends that wait before anyone chooses a fix.
