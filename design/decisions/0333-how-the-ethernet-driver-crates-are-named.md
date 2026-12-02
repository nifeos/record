---
status: DECIDED
raised: 2026-12-01
decided: 2026-12-01
ratified_by: calef
---

# 333. How the Ethernet driver crates are named

*The merge queue mints this section's number; 333 holds the place until then.*

Read on 2026-12-01 (UTC): nife `main` at 882e59624, the record at 2fd333661, partsfoundry/e1000e_ethernet at
825c82306, partsfoundry/designware_ethernet_quality_of_service at 1495f95a8 and partsfoundry/crate-workflows at
9b12c087c. The sources, the register comparisons and the name checks are in
[`evidence.md`](0333-how-the-ethernet-driver-crates-are-named/evidence.md).

The architect ruled all three doors A on 2026-12-01 (UTC). Door 1 makes A the rule in force for
every Ethernet driver crate. Doors 2 and 3 rename the two existing crates now, before their first
publication: `e1000e` becomes `e1000e_ethernet`, and `designware_ethernet` becomes
`designware_ethernet_quality_of_service`.

## The question

partsfoundry holds two Ethernet driver crates, `designware_ethernet` and `e1000e`. Five more are in
planning, milestones 1196 to 1200 (listed at the end), with the pieces they share in milestone 1201.
The two names that exist follow no stated rule. One names a product line that covers four Synopsys
register maps, though the crate drives one of them; the other is Linux's driver name alone.

A crate name becomes permanent when the crate first reaches crates.io, and no crate here has
reached it. So this is the last point at which the convention, and the existing names it would
change, cost only a rename. After publication each name is a one-way door, which makes this an
architect's call.

The convention has to meet three conditions. A crate drives a family of parts, not one part:
`e1000e` claims the 82574L and nine I219 parts, eight on Sunrise Point and one on Lewisburg
(`src/supported_devices.rs`). Vendors merge and sell product lines, while the names they gave the
hardware stay with it. And the convention has to fit every known case, the existing two included,
with none as an exception.

Which convention should the partsfoundry Ethernet driver crates follow?

## Door 1, the convention: A, ruled on 2026-12-01 (UTC)

A. The owner's identifier for the family, followed by the owner's word for the kind of device
where the identifier does not already carry it, spelled out under the tree's acronym rules. The
owner is the party that defines the registers: Intel, Realtek, Synopsys, the virtio technical
committee. The family is the set of parts the owner serves with one driver or one specification
section, and its identifier is the word the owner writes for that driver or section. The crate
leaves out the company.

| hardware | crate under A | the owner's identifier and kind word | today |
|---|---|---|---|
| Synopsys Ethernet QoS controller, cores 4.x and 5.x | `designware_ethernet_quality_of_service` | `dwc_ether_qos`, DesignWare Cores Ethernet QoS | rename of `designware_ethernet` |
| Intel 80003ES2LAN, 82563 to 82583, I217, I218, I219 | `e1000e_ethernet` | Intel's `e1000e` driver; Ethernet controller | rename of `e1000e` |
| Intel 82575, 82576, 82580, I350, I354, I210, I211 | `igb_ethernet` | Intel's `igb` driver | new |
| Intel I225, I226 | `igc_ethernet` | Intel's `igc` driver | new |
| Realtek RTL8111 and RTL8168 | `r8168_ethernet` | Realtek's `r8168` driver; Ethernet controller | new |
| Realtek RTL8125 | `r8125_ethernet` | Realtek's `r8125` driver | new |
| virtio network device | `virtual_io_network` | the virtio 1.3 specification, section 5.1, Network Device | new |

Under the same rule, a later crate for Synopsys's gigabit core (3.x, Linux's `dwmac1000`) is
`designware_ethernet_gmac`, after `dwc_ether_mac10_100_1000_universal`, which Synopsys sells as the
Ethernet GMAC. One for its 10-gigabit core is `designware_ethernet_xgmac`, after `dwc_ether_xgmac`.
GMAC is an earned acronym in the tree; XGMAC still needs the acronym test of §154 (the acronym test
is whether the phrase is spoken). Realtek's RTL8126 and RTL8127 would be `r8126_ethernet` and
`r8127_ethernet`, after Realtek's own drivers.

Why A wins:

- It names what the crate drives. The owner's identifier covers the parts one driver serves, so a
  crate that grows to another part of the family keeps its name. QEMU's `igb` model presents an
  82576, and the I210 milestone (1199) tests against it; `igb_ethernet` covers both, where a name
  taken from the I210 would mislabel the part the tests run on.
- It outlives acquisitions. Intel's `e1000e` has carried parts from the 80003ES2LAN to the I219.
  Linux shows the cost of the other way: its DesignWare driver is `stmmac`, named for
  STMicroelectronics, one licensee of Synopsys's cores among many.
- The kind word says what it is. `igb` and `r8168` are opaque to a reader, and the suffix tells
  one the crate drives an Ethernet controller. Taking that word from the owner keeps the rule
  mechanical: the virtio specification says network device, so its crate says `network`.
- It fits every known case with no exception, and every name is free on crates.io and in the
  partsfoundry organization (below).

It departs from the tree in one way. The transport rule in [crates.md](../naming/crates.md#suffixes)
refuses a vendor prefix for A's reason, but it qualifies a family only when the bare name is
ambiguous, which is option E. A qualifies every name.

### Where A needs judgment

No case needs an exception under A, but three need a reading of the evidence.

- The owner's identifier takes three forms: a driver name for Intel and Realtek, a product
  identifier for Synopsys, a specification section for virtio. The rule takes whatever the owner
  writes, so it does not pick a form.
- Synopsys's current product pages drop the word DesignWare from their visible text, while its
  product identifiers (`dwc_`), its device tree compatibles and every BSD driver keep it. A follows
  the identifier, as `designware_mobile_storage` already does. Without it the name would be
  `ethernet_quality_of_service`, which names a feature of every switch, not a register map.
- The owner's split can be finer or coarser than the register map. OpenBSD's `em(4)` drives
  `e1000e` and `igb` parts in one driver, and OpenBSD's `rge(4)` drives the RTL8125, RTL8126 and
  RTL8127 in one. A follows the owner, which keeps a published name from depending on a judgment
  about how far registers may differ.

### The RTL8111 and the RTL8125 are two families

Realtek ships them as two drivers, `r8168` and `r8125`, and the registers agree. The RTL8125's
interrupt mask and status are 32-bit registers at 0x38 and 0x3C; on the RTL8168, 0x38 is the
transmit poll register and the interrupt registers are 16 bits at 0x3C and 0x3E. Transmit poll
moves to 0x90, and the receive descriptor grows from 16 bytes to 32. OpenBSD, NetBSD and FreeBSD
each pair `re(4)` with a separate `rge(4)`. Linux `r8169` drives both, through twenty `rtl_is_8125`
branches in one driver that spans every generation from the RTL8169 to the RTL8127.

The RTL8126 and RTL8127 sit outside `r8125_ethernet`. Realtek ships each as its own driver. The
RTL8126 keeps the RTL8125's descriptors in `rge(4)`, but the RTL8127 does not: OpenBSD sets
`RGE_FLAG_DESCV2` for it alone, with 16-byte transmit and receive descriptors in place of 32-byte
ones. A crate that claims either part, as 1198's D2 allows, would cross the owner's line, so A
asks 1198 to claim the RTL8125 alone and leave the others to crates of their own names.

### The I225 and I226 are their own family

Intel created `igc` as a separate driver (Linux, October 2018), and FreeBSD, OpenBSD and NetBSD
each have an `igc(4)` apart from `em(4)` and `wm(4)`. The registers agree. Of 141 register names
that both Linux headers define as a plain hexadecimal constant, 134 share an offset. The seven
that move are the ones a driver cannot avoid: the interrupt cause, set, mask and auto-mask
registers move from 0xC0 to 0x1500, and the non-volatile memory access registers to 0x12014.

## The conventions weighed and not chosen

### B. The part number

`82574_ethernet`, `i219_ethernet`. It names one part of a family, so the name is wrong as soon as
the crate claims a second: `e1000e` already claims ten. A Rust crate name cannot begin with a
digit, so every Intel part from the 82563 to the 82583 fails outright.

### C. The Linux or BSD driver name alone

`e1000e`, `igb`, `igc`, `re`, `rge`. The words say nothing to a reader who has not used those
drivers. An unrelated crate already holds `igc` on crates.io. And the systems disagree: one Intel
family is `igb` on Linux, `em` with an `igb` alias on FreeBSD, `em` on OpenBSD and `wm` on NetBSD.

### D. Company plus part

`intel_i210`, `realtek_rtl8125`. The company in the name stops being the one that sells the part
after an acquisition, and the name inherits B's one-part problem.

### E. The family name alone, qualified only when ambiguous

`e1000e`, `igb`, `r8168`, `r8125`, `virtual_io_net`, `designware_ethernet_quality_of_service`. This
is the tree's transport rule carried over to the crates, and nife's three transports already
follow it. It costs less than A: `e1000e` keeps its name, and only `designware_ethernet` changes,
since E would also have to qualify a name that covers four register maps. It loses on two counts.
Another crate holds `igc`, so the I225 crate needs `igc_ethernet` for a reason that is not
ambiguity, which is an exception. And a reader cannot tell from `igb` or `r8168` that the crate is
an Ethernet driver, which a name should say before anyone reads the code.

### F. Company plus speed class

`realtek_gigabit_ethernet`, `realtek_multi_gigabit_ethernet`, `intel_multi_gigabit_ethernet`: the
provisional names in milestones 1197, 1198 and 1200. Speed does not mark a family. Intel's `e1000e`
and `igb` families are both gigabit, so `intel_gigabit_ethernet` cannot say which one it drives.
The company in the name carries D's acquisition problem.

### G. A uniform `_network` suffix

`e1000e_network`, `igb_network`, `r8125_network`, `virtual_io_network`: one fixed word after every
family identifier. The architect weighed it and did not choose it, for two reasons. The owners'
word is Ethernet for every hardware family here; only the virtio specification says network
device, and A already takes that word for the one crate it names. And a fixed suffix would stop
saying what the hardware is once a Wi-Fi or CAN driver exists, since each of those is a network
device too.

## Door 2, the rename of `e1000e`: 2A, ruled on 2026-12-01 (UTC)

### 2A. Rename `e1000e` to `e1000e_ethernet` now, before its first publication

The crate carries five pre-release tags and no publication. No other partsfoundry repository
depends on it, and basalt names it nowhere. Each step lands in its own repository first:

1. partsfoundry/e1000e_ethernet: the package name, the paths in its doctests, examples, fuzz crate and
   tests, the README and the changelog.
2. The repository rename to partsfoundry/e1000e_ethernet. GitHub redirects the old URL for the web
   and for git, so nife's pins keep resolving until they move.
3. Tags: the five existing tags stay and name the old package; the next pre-release is the first
   under the new name.
4. partsfoundry/crate-workflows: the `e1000e` key in `settings/repository-settings.json`.
5. nife: the three pins in `kernel`, `components` and `system_tests`, and 14 lines of `e1000e::`
   paths in eight files.
6. basalt's pin of nife, bumped in its own pull request citing the nife commit.

### 2B. Keep `e1000e` as a recorded exception

It saves the steps above and breaks the condition that the convention fit every case.

### 2C. Rename at the crate's release review

The review reopens names that a later rule overtook anyway. It costs the same steps later, with more
nife call sites, and leaves the crate list inconsistent while the five new crates are written.

## Door 3, the rename of `designware_ethernet`: 3A, ruled on 2026-12-01 (UTC)

### 3A. Rename to `designware_ethernet_quality_of_service` now, before first publication

The crate carries two pre-release tags and no publication, and no other partsfoundry repository
depends on it. The steps match door 2: the package, the repository with its redirect, the tags,
then nife's three pins in `components`, `crates/driver_process_contract` and
`crates/machine_discovery` and about 23 lines in eight files, some of which name nife modules of
the same name. crate-workflows holds no settings key for it. basalt's pin follows.

### 3B. Keep `designware_ethernet` as a recorded exception

It saves the steps and leaves a name that would cover a future GMAC or XGMAC crate as well as this
one. That ambiguity outlasts publication.

### 3C. Rename at the crate's release review

As 2C, at a later and larger cost.

## The seven questions

1. What else did this weigh? Options B to G above, each with its reason, and 2B, 2C, 3B and 3C
   for the renames.
2. What does the tree already do? Neither crate follows A today. `e1000e` follows C, and
   `designware_ethernet` names a product line. The transport rule and nife's three transports follow
   E. `designware_mobile_storage` writes Synopsys's `dwc` as `designware`, as A does.
3. Prior art outside the tree, read from source: Linux, FreeBSD, OpenBSD, NetBSD and Redox name
   their drivers with short family or chip words (`e1000e`, `em`, `wm`, `rge`, `rtl8168d`, `vio`).
   Only Linux's `stmmac` carries a company, a licensee's. crates.io has no convention: the
   appendix lists seven comparable crates in four forms.
4. Is the premise true? Mostly. The Realtek parts are two families, the I225 is its own, and the
   RTL8126 and RTL8127 fall outside the RTL8125's crate. The premise that `designware_ethernet`
   already fits did not survive: it names a product line, not a family.
5. What does each option cost? A costs doors 2 and 3. E costs door 3 alone and one exception at
   `igc`. C costs nothing now and the same exception. B, D and F cost no rename but give names
   that a crate cannot carry, or that stop being true.
6. How reversible is it? Fully until a crate is published, and not at all after. Nobody outside
   has acted on either name: no publication, no dependent outside nife, no stars or forks.
7. Would we still choose A if all options cost the same? Yes. Under equal cost A alone names the
   family, says what the crate is and fits every case; E's advantage is its lower cost.

## Questions an architect would ask

Do the transports follow? No. nife's `e1000e_transport`, `virtual_io_net_transport` and
`designware_ethernet_transport` are modules inside nife, never published, so their names stay
two-way doors under the transport rule of crates.md. This decision binds the published crate names
only. A sweep that aligns the transports with the crates is the maintainer's call afterwards.

How does a reader find `igb_ethernet` by part number? Each crate names its parts in the first
sentence of its README and crate documentation. Its main part numbers take two of its five
crates.io keywords (`i210`, `rtl8111`). They also become `#[doc(alias)]` entries on the item that
lists the supported devices, since rustdoc refuses an alias on a crate root. This goes with
A and is a two-way door.

What are the GMAC and XGMAC crates called? `designware_ethernet_gmac` and
`designware_ethernet_xgmac`, given above, both free.

## Name checks

The crates.io API answered on 2026-12-01 (UTC) for both the underscore and hyphen spellings, since
crates.io treats them as one name. Every name under A is free: the seven in the table and
`designware_ethernet_gmac`, `designware_ethernet_xgmac`, `r8126_ethernet` and `r8127_ethernet`. Of
the bare words, `e1000e`, `igb`, `r8168`, `r8125` and `r8169` are free; another crate holds `igc`.
The partsfoundry organization has `designware_ethernet` and `e1000e` and none of the new names.

## What waits on this

Each of the five driver milestones holds a crate-name door with a provisional name. Under A, as ruled, they
resolve as follows:

- [milestone 1196 (a virtio-net driver crate that lays out its own queues)](../roadmap/1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md),
  D1: `virtual_io_network`, its provisional name.
- [milestone 1197 (a driver crate for the Realtek RTL8111 gigabit family)](../roadmap/1197-a-driver-crate-for-the-realtek-rtl8111-gigabit-family.md),
  D2: `r8168_ethernet`.
- [milestone 1198 (a driver crate for the Realtek RTL8125 2.5-gigabit family)](../roadmap/1198-a-driver-crate-for-the-realtek-rtl8125-2-5-gigabit-family.md),
  D3: `r8125_ethernet`, with its D2 answered as the RTL8125 alone.
- [milestone 1199 (a driver crate for the Intel I210)](../roadmap/1199-a-driver-crate-for-the-intel-i210.md),
  D4: `igb_ethernet`, which fits its D3 (claim the 82576 too).
- [milestone 1200 (a driver crate for the Intel I225 and I226)](../roadmap/1200-a-driver-crate-for-the-intel-i225-and-i226.md),
  D2: `igc_ethernet`.

The one-crate-or-two doors (1197 and 1198 D1, 1199 and 1200 D1) each pair two owner families, so A
gives two names. [Milestone 1201 (the shared network-driver pieces)](../roadmap/1201-shared-network-driver-pieces.md)
names a PHY crate and a link crate, which drive no controller, so this convention leaves them
alone. The renames follow doors 2 and 3.
