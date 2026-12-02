---
status: NOT-STARTED
raised: 2026-11-29
milestone_dependencies: 1187, 1129
decision_dependencies: none
machine_requirements: an x86_64 PC with a Sunrise Point I219 and a wired peer, for the segmentation errata
specific_machine: xenon (its I219-LM is a Sunrise Point part, on which neither BSD driver segments by default)
needs_person: no
---
# 1186. The `e1000e` driver offloads checksums and TCP segmentation

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1185-1190-e1000e-feature-milestones`.)*

Raised 2026-11-29 (UTC). Checksum offload and segmentation offload are one block because they are
one change in the hardware: the same transmit context descriptor sets up both. It says where
the IP and TCP headers sit and what to fill in. Receive checksum is the status bits of the
receive descriptor and comes along.

Why a stranger would want it: the device computes the IP, TCP and UDP checksums, which a software
stack otherwise computes over every byte. With segmentation the stack hands one large TCP payload
and the device cuts it into frames.

Reuse: `transmit_descriptor_command_word` and the receive status constants. A search of the
roadmap for `offload`, `checksum`, `TSO` and `segmentation` found no `e1000e` milestone.

## Prior art

- FreeBSD (`freebsd/freebsd-src` main at `f5f924ebd309`), `sys/dev/e1000/em_txrx.c`:
  `em_transmit_checksum_setup` and `em_tso_setup` write the context descriptor
  (`e1000_context_desc`). Its comment says the 82574L remembers only the last context (datasheet
  section 7.2.6), so a driver writes a new one whenever the offsets change. `if_em.c` turns
  segmentation off on every em(4) part over ring stalls nobody has debugged, and on Sunrise Point
  for an errata that downclocks DMA (i218 and i219 Specification Update 1.5.4.5).
- OpenBSD (`openbsd/src@67bfa48`), `sys/dev/pci/if_em.c`: on the 82574L and every PCH part,
  `em_transmit_checksum_setup` writes the legacy context descriptor (`struct em_context_desc`) for
  TCP and UDP over IPv4, and writes a new one only when the protocol changes. `em_receive_checksum`
  ignores a descriptor with IXSM set, then checks IPCS against IPE and TCPCS against TCPE. It offers
  segmentation only on the 82575 through the I210, so never on the 82574L or a PCH part.
- So neither BSD driver segments on xenon's part by default; FreeBSD leaves the capability for an
  administrator to turn on. This milestone ports from OpenBSD
  and FreeBSD.

## The interface it changes

Receive: a new method returning the length and the checksum verdict beside `receive`, an addition.
Transmit: a new method taking the offsets, an addition. One promise changes meaning:
`can_transmit` answers whether one descriptor is free, and an offloaded frame takes a context
descriptor and one or more data descriptors. Recommended: before 0.1.0, word `can_transmit` as room
for one frame of `transmit`, which is true today and keeps offload two-way. That wording narrows a
public promise at the release, so it is a one-way door and goes to the architect with 1145's.

## Dependencies

- Segmentation: a payload of up to 64 KiB does not fit 16 transmit buffers of 2048 bytes, so it
  waits on milestone 1187 (larger buffers) or on 1057's P2-6 (the ring size). Checksum offload does
  not wait.
- Milestone 1129 (the combine review)'s DMA-region decision, and Kani proofs of the multi-descriptor
  transmit.

Effort: M for checksums, L for segmentation.

## Done when

Under QEMU's e1000e and on xenon, frames sent with transmit checksum offload carry checksums a
peer accepts, and the crate reports a frame received with a bad TCP checksum as bad. On xenon a bench
run measures segmentation against software segmentation at 1000 Mbit/s. If the errata shows, the
crate refuses segmentation on Sunrise Point parts and says so in BUGS.

## Index row

The `e1000e` driver computes every checksum in software and cuts every TCP frame itself. Checksum
and segmentation offload share the transmit context descriptor; segmentation waits on larger
buffers, and neither BSD driver segments on Sunrise Point by default, which a bench run on xenon
checks.
