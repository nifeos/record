# 1201: the maintainer's provisional calls

The appendix to [milestone 1201](../1201-shared-network-driver-pieces.md). Each call is two-way
while nothing is published, and the release review rechecks it. Each states its prior art and the
alternative it declined.

- A. No stack trait in version 0.1 (2026-12-01 UTC). Each driver keeps the inherent data-plane
  shape both already share, and the consumer adapts it, as nife does today. Redox's
  `NetworkAdapter` has the same copy-in, copy-out shape; FreeBSD's iflib owns ring bookkeeping
  instead, which the drivers do not want. `xarxa-driver` has made two breaking releases in just
  over four months (0.0.0 on 2026-07-27, then 0.1.0 on 2026-09-03 and 0.2.0 on 2026-12-03), which
  keeps it out. A feature for `embassy-net-driver` or
  `xarxa-driver` adds later without breaking anyone. The second adapter feature triggers 1129's
  feature-name rule, and third-party dependency approval stays the architect's.
- C and the first D, the bus trait and clause 45, are no longer provisional: G5b group 1 rules the
  trait's shape and the clause 45 window, and group 5b which clause 45 bits ship. The
  [doors appendix](doors.md#g5b-group-1-the-interface-shape) holds both.
- D, the decode's gigabit gate (2026-12-01 UTC, built). Registers 9 and 10 count only when the
  extended status register (15) reports 1000BASE-T ability, as OpenBSD's and FreeBSD's
  `ukphy_status` do through `MIIF_HAVE_GTCR`, which `mii_phy_add_media` sets from `MII_EXTSR`. On a
  10/100 PHY those registers do not exist, and a PHY that answers all ones for a missing register
  would decode as 1000 Mbit/s.
- D, the two status reads (2026-12-08 UTC, replacing the 2026-12-01 call to OR them). The link bit latches low, so a link that
  dropped since the last look reads 0 once. OpenBSD's and FreeBSD's `ukphy_status` OR two reads;
  NetBSD's reads twice and keeps the second, as `designware_ethernet_quality_of_service` does today.
  The two differ only when the link drops between the two reads, microseconds apart: the OR reports
  it up, the second read reports it down. The second read is the stricter answer, since it never
  reports a link that is down now, so the crate keeps it.
- F. `Duplex` is `#[non_exhaustive]` (2026-12-01 UTC). G2 rules its variants, `Half` and `Full`,
  with an unknown duplex as `None`, and leaves the attribute open. IEEE 802.3 defines only the two,
  yet dropping the attribute later breaks no caller and adding it would, so the stricter answer
  holds until the release review. `ieee802_3_miim` also holds duplex as an enum.
- `designware_ethernet_quality_of_service`'s `read_link` does not stay as a thin wrapper; callers
  use the PHY crate's (2026-12-01 UTC).
- `e1000e_ethernet` does not use the shared decode for diagnostics; the MAC's `STATUS` register stays
  its source (2026-12-01 UTC). OpenBSD's and FreeBSD's `em` read the same register.
- Flow control, the leader or follower role, and loopback stay out of the 0.1 report (2026-12-08 UTC).
  OpenBSD's `ukphy_status` reports all three as media options. Door E1's shape lets each join `Up`
  later as an accessor, with no break.
- `Link` is `#[non_exhaustive]`, so a later interface state such as testing or dormant can join it
  (2026-12-08 UTC). The decoded-struct rulings settle `Up`'s shape but not the enum's; the stricter
  answer holds until the release review.
