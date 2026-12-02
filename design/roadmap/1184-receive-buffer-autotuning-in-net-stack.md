---
status: NOT-STARTED
raised: 2026-11-28
promoted_from: receive-buffer-autotuning-in-net-stack
milestone_dependencies: 1183
decision_dependencies: unwritten
machine_requirements: x86_64 PC with an Intel I219 and a wired gigabit peer
specific_machine: xenon (milestone 1183's wired rate, the one this must reach, comes from it)
needs_person: yes
---
# 1184. Receive-buffer autotuning in `net_stack`

*(The number is provisional. The branch that wrote this block is
`proposal/receive-buffer-autotuning`.)*

Ruled 2026-11-28 (UTC): calef promoted this proposal to a milestone, on nifeos/record#111. Its four
forks stay open until calef rules on each.

Raised by the lane for milestone 1183 (a receive window that does not cap TCP below the link
rate), after calef ruled on 2026-11-28 (UTC) that 1183 keeps a fixed window and that growing each
connection's buffer is separate work.

Name: provisional.

Reuse: smoltcp 0.14.0, which `net_stack` uses, and its TCP socket's receive ring. This lane knows
of no crate that adds growth to smoltcp, and it did not search crates.io for one.

## The problem

Each TCP socket in `net_stack` gets its whole receive buffer when it opens
(`open_tcp` and `arm_listener` in `components/src/socket_operations.rs`). A socket that never
receives a byte holds the same memory as one draining a gigabit link. With 1183's window of 65,535
bytes, sixteen sockets need about 1 MiB of buffers, so 1183 grows the heap from 96 pages to 352
(`HEAP_MAXIMUM` in `components/src/socket_server.rs`), and nothing reclaims it. The compile-time
bound in `components/src/socket_table.rs` multiplies the socket count by the window, so every
socket pays for a larger window at once, in sockets or in heap.

## Prior art

Read on 2026-11-28 (UTC), except where the line says otherwise. The two BSD entries were read in
source on 2026-12-02 (UTC).

- OpenBSD. `tcp_update_rcvspace` in `sys/netinet/tcp_usrreq.c` (revision 1.256) grows the buffer.
  `tcp_output` (`tcp_output.c` 1.159) stamps the time when it sends and no stamp is open, and the
  header-prediction path in `tcp_input` (`tcp_input.c` 1.474), which takes in-order data, adds each
  segment's bytes to a count. Once one smoothed round trip has passed since the stamp, it calls
  `tcp_update_rcvspace` and starts the count over. If more than 7/8 of the buffer's high-water mark
  arrived in that round trip, the buffer grows by `tcp_autorcvbuf_inc`, 16 KiB, up to `sb_max`,
  rounded up to a whole segment. Low on memory, it shrinks back to the initial `tcp_recvspace`. A
  size the program set itself turns the scaling off.
- FreeBSD. `net.inet.tcp.recvbuf_auto` enables "automatic receive buffer sizing as a connection
  progresses", and `net.inet.tcp.recvbuf_max` caps it
  ([tcp(4)](https://man.freebsd.org/cgi/man.cgi?query=tcp&sektion=4)). The code is
  `tcp_autorcvbuf` in `sys/netinet/tcp_input.c` (freebsd-src `f5f924ebd309`). It measures the
  same count over half a smoothed round trip, and when more than 3/8 of the buffer arrived it
  grows the buffer by half, up to `tcp_autorcvbuf_max` (8 MiB by default). It does not shrink;
  its comment says shrinking an idle buffer is not needed, since an idle buffer holds no memory.
- Windows. Its receive window autotuning "can negotiate a defined receive window size for every
  TCP communication", with `netsh interface tcp set global autotuninglevel=` choosing a level, and
  the page says the stack used a fixed 65,535-byte window before it
  ([network adapter tuning](https://learn.microsoft.com/en-us/windows-server/networking/technologies/network-subsystem/net-sub-performance-tuning-nics)).
  This lane did not verify which release introduced it.
- Semke, Mahdavi and Mathis, "Automatic TCP buffer tuning", ACM SIGCOMM 1998, pages 315 to 323,
  [doi:10.1145/285237.285292](https://doi.org/10.1145/285237.285292). Those details come from the
  DOI's metadata. This lane could not fetch the paper's text, so it has not verified whether the
  paper tunes the receive side, the send side or both (recalled, not read: mainly the send side).

## What smoltcp allows

smoltcp fixes a socket's receive ring at `tcp::Socket::new` and offers no call that replaces or
grows it. Its sequence state, its reassembly of out-of-order segments and its window shift all
index that ring, and all are private. So nothing outside smoltcp can swap a live socket's buffer.
Either way it means a change inside smoltcp.

Two rules bound any growth:

- The window scale is fixed at the handshake. RFC 7323 sends the option "only in a `<SYN>`
  segment", and smoltcp takes the shift from the buffer's size at open. A socket that starts small
  with shift 0 can never advertise more than 65,535 bytes.
- RFC 9293 says "a TCP receiver SHOULD NOT shrink the window". A buffer may give memory back only
  above the window it last advertised.

## The work

1. Add a call to smoltcp's TCP socket that moves its receive ring into a larger one, keeping the
   unread bytes, the out-of-order segments and the sequence state. Offer it to smoltcp upstream.
2. In `net_stack`, open every TCP socket with the small buffer fork 3 picks. Grow it on the signal
   fork 2 picks, up to the size fork 1 picks, while a shared budget has room.
3. Replace the compile-time bound of sockets times window with that budget. The budget refuses a
   growth the heap cannot pay, and the socket keeps the buffer it has.
4. Rerun 1183's wired xenon run, and a run with sixteen sockets open and one bulk transfer.

## Done when

- An idle TCP socket holds only the small buffer, which a host test of the socket table shows.
- A bulk connection on xenon's wired run, with the same peer, reaches 1183's measured rate.
- Sixteen open sockets and one bulk connection fit a heap of 96 pages, the size before 1183. The
  heap bounds the bytes in use, and no longer bounds socket count times window.

## The forks

Each has a recommendation, calef has ruled on none yet, and `decision_dependencies` says so.

### Fork 1: how far a buffer may grow

| option | wire-visible change | reaches |
|---|---|---|
| a. 65,535 bytes, 1183's window | none: every SYN still offers shift 0 | 1 Gbit/s up to a 524 us round trip |
| b. past 65,535, with a shift offered at every open whatever the starting size | every SYN offers a nonzero shift | longer or faster paths |

Recommended: a. It spends nothing on the wire, and 1183 found 65,535 enough for the link the tree
drives. Option b needs a second smoltcp change (a shift set apart from the size), and nothing
drives a longer path yet. It stays open for when one does. This is not about effort.

### Fork 2: what tells a socket to grow

| option | signal |
|---|---|
| a. bytes counted over one measured round trip pass most of the buffer, as OpenBSD's `tcp_update_rcvspace` measures | grows one step |
| b. the peer filled the advertised window in a single burst, with no timing | grows one step |
| c. any data arrived | grows straight to the most |

Recommended: a, with OpenBSD's step. What separates a from b is the measuring interval: a counts
bytes over one smoothed round trip, so it needs smoltcp's round-trip estimate, which is private, in
the same patch; b looks at the window alone. A peer cannot send past the window, so bytes keep
arriving that fast only while the client drains the buffer. From Fork 3's 8 KiB start, OpenBSD's
rule (7/8 full, then 16 KiB more) lets a client that reads nothing take one step at most, to 24 KiB,
so a slow client never holds a big buffer. FreeBSD's rule (3/8 full, then half again) lets the same
client take about five steps, to near 61 KiB, close to Fork 1a's 65,535-byte ceiling. FreeBSD's own
comment leaves a check that the program reads the buffer as a to-do. OpenBSD and FreeBSD both
measure the rate, so a has the most prior art. Option c spends the most memory on short transfers.

### Fork 3: the starting size, and whether a buffer shrinks

| option | idle cost | gives memory back |
|---|---|---|
| a. start at 8 KiB, never shrink, free at close | 8 KiB | at close |
| b. start at 8 KiB, shrink after an idle period, above the last advertised window only | 8 KiB | while open |
| c. start at 4 KiB | 4 KiB | at close |

Recommended: a. 8 KiB is the smallest size the tree has measured as more than one segment per round
trip (34 Mbit/s with added delay, in the `TCP_RECEIVE_BUF` comment). Shrinking adds a timer and
RFC 9293's rule for little gain while the budget refuses growth it cannot pay. Option c lets a peer
send barely two segments before the first growth.

### Fork 4: carrying the smoltcp change

| option | cost |
|---|---|
| a. a fork of smoltcp pinned by revision, with the change offered upstream | a patched dependency until upstream takes it |
| b. wait for upstream to add it | no date |

Recommended: a. Any route needs a smoltcp change, and a dependency change is calef's call
(§46 (thin primitives or whole subsystems)).

## Index row

Every TCP socket in `net_stack` holds a full receive window from the moment it opens, so memory, not
traffic, bounds how many sockets fit. This gives each socket a small buffer and grows it only for a
connection that uses it.
