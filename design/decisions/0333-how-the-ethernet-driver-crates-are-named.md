---
status: PROPOSED
raised: 2026-12-01
---

# 333. How the Ethernet driver crates are named

*The merge queue mints this section's number; 333 holds the place until then.*

Read on 2026-12-01 (UTC): nife `main` at 882e59624, the record at 2fd333661, partsfoundry/e1000e at
825c82306 and partsfoundry/crate-workflows at 9b12c087c. The sources, the register comparisons and
the name checks are in [`evidence.md`](0333-how-the-ethernet-driver-crates-are-named/evidence.md).

## The question

partsfoundry holds two Ethernet driver crates, `designware_ethernet` and `e1000e`. Five more are in
planning, milestones 1196 to 1200 (below), with the pieces they share in milestone 1201. The two
names that exist follow no stated rule: one names a product line and says what kind of device it
is, and the other is Linux's driver name alone.

A crate name becomes permanent when the crate first reaches crates.io, and no crate here has
reached it. So this is the last point at which the convention, and the one existing name it would
change, cost only a rename. After publication each name is a one-way door, which makes this an
architect's call.

Three facts constrain the answer. A crate drives a register-compatible family, not one part:
`e1000e` claims the 82574L and nine Sunrise Point I219 parts (`src/supported_devices.rs`). Vendors
merge and sell product lines, while the family names they gave the hardware stay with it. And the
convention has to fit every known case, the existing two included, with none as an exception.

Which convention should the partsfoundry Ethernet driver crates follow?

## The recommendation: option A

A. The hardware owner's name for the register-compatible family, followed by `_ethernet`. The
owner is the party that defines the registers (Intel, Realtek, Synopsys, the virtio technical
committee), and its name for the family is the one it uses in its own driver or specification. The
crate leaves out the vendor's company name.

| hardware | crate under A | owner's source for the family name | today |
|---|---|---|---|
| Synopsys Ethernet QoS controller (dwmac 4.x and 5.x) | `designware_ethernet` | DesignWare, Synopsys's product line | unchanged |
| Intel 82571 to 82583, I217, I218, I219 | `e1000e_ethernet` | Intel's `e1000e` Linux driver | rename of `e1000e` |
| Intel 82575, 82576, 82580, I350, I354, I210, I211 | `igb_ethernet` | Intel's `igb` Linux driver | new |
| Intel I225, I226 | `igc_ethernet` | Intel's `igc` Linux driver | new |
| Realtek RTL8111 and RTL8168 | `r8168_ethernet` | Realtek's `r8168` Linux driver | new |
| Realtek RTL8125 | `r8125_ethernet` | Realtek's `r8125` Linux driver | new |
| virtio network device | `virtual_io_ethernet` | the virtio 1.3 specification's network device | new |

Why A wins:

- It names what the crate drives. Each family name covers the parts one register map serves, so
  a crate that grows to a new part of its family keeps its name. QEMU's `igb` model presents an
  82576, and the I210 milestone (1199) tests against it. `igb_ethernet` covers both; a name
  taken from the I210 would mislabel the part the tests run on.
- It outlives acquisitions. The owners' own names stay with the hardware: Intel's `e1000e` has
  carried parts from the 82571 to the I219. Linux shows the cost of the other way: its DesignWare
  driver is `stmmac`, named for STMicroelectronics, one licensee of Synopsys's IP among many. A
  company name in the crate would be wrong the day the line is sold.
- The suffix says what it is. `igb` and `r8168` are opaque to a reader. `_ethernet` says the
  crate drives an Ethernet controller, the way `designware_ethernet` already does, since DesignWare
  also names USB, MMC, I2C and PCIe blocks.
- It fits every case. All seven names follow the same rule, and every one is free on crates.io
  and in the partsfoundry organization (below).
- It matches the tree. The transport rule in [crates.md](../naming/crates.md#suffixes) already
  refuses a vendor prefix for the same reason: vendors rebrand while family names stay.

`virtual_io_ethernet` spells `virtio` out as the [naming rules](../naming.md) require, with `io`
kept whole inside the expansion. The specification calls the device a network device whose link is
a virtual Ethernet link, so `_ethernet` holds for it as for the others.

### The RTL8111 and the RTL8125 are two families

The RTL8125 moves the registers a driver touches
first. Its interrupt mask and status are 32-bit registers at 0x38 and 0x3C; on the RTL8168, 0x38 is
the transmit poll register and the interrupt registers are 16 bits at 0x3C and 0x3E. Transmit poll
moves to 0x90, and the receive descriptor grows from 16 bytes to 32. Realtek ships two drivers,
`r8168` and `r8125`; OpenBSD, NetBSD and FreeBSD each pair `re(4)` with a separate `rge(4)`. Linux
`r8169` drives both, but through twenty `rtl_is_8125` branches inside one driver that spans every
Realtek generation from the RTL8169 to the RTL8127, so it shows a vendor's driver and not one
family. Under A the two crates are `r8168_ethernet` and `r8125_ethernet`. The register family of
the RTL8125 also holds the RTL8126 and RTL8127, which every `rge(4)` drives and which Linux treats
as 8125-class, while Realtek ships each as its own driver. A takes the owner's name of the family's
first driver, as Intel's `e1000e` covered the I219 long after the 82571, so `r8125_ethernet` may
grow to those parts without a new name.

### The I225 and I226 are their own family

Their register map is close to `igb`'s: of 151 register
names the two Linux drivers share, 144 sit at the same offset. The other seven are ones a driver
cannot avoid: the interrupt cause, mask, set and auto-mask registers move from 0xC0 to 0x1500, and
the non-volatile memory access registers move to 0x12014. The receive and transmit queues use only
the 0xC000 and 0xE000 banks that `igb` reaches for queues 4 and up. Intel created `igc` as a
separate driver (Linux, October 2018), and FreeBSD, OpenBSD and NetBSD each have an `igc(4)` apart
from `em(4)` and `wm(4)`. So `igc_ethernet` is a crate of its own.

## The other conventions, and why each loses

### B. The part number

`82574_ethernet`, `i219_ethernet`. It names one part of a family, so the
name is wrong as soon as the crate claims a second: `e1000e` already claims ten. A Rust crate name
cannot begin with a digit, so every Intel part from the 82571 to the 82583 fails outright.

### C. The Linux or BSD driver name alone

`e1000e`, `igb`, `igc`, `re`, `rge`. The words say
nothing to a reader who has not used those drivers. An unrelated crate already holds `igc` on
crates.io, so the I225 crate would need an exception on the first new name. And the systems
disagree: one Intel family is `igb` on Linux, `em` with an `igb` alias on FreeBSD, `em` on OpenBSD
and `wm` on NetBSD, so "the driver name" does not pick one word.

### D. Company plus part

`intel_i210`, `realtek_rtl8125`. Acquisitions break it: the company in
the name stops being the one that sells the part. It also inherits B's one-part problem. A crate on
crates.io already takes this form (`realtek-rtl8125`).

### E. The family name alone, qualified only when ambiguous

`e1000e`, `igb`, `igc_ethernet`, `r8168`, `designware_ethernet`. This is the tree's transport rule carried over to the driver crates,
and it would keep `e1000e` as it stands. It loses on two counts. Another crate holds `igc`, so the
rule needs a qualified name for one family no more ambiguous than the others: the exception the
convention must not have. And a reader cannot tell from `igb` or `r8168` that the crate is an
Ethernet driver, and saying so is the job a name does before anyone reads the code.

### F. Company plus speed class

`realtek_gigabit_ethernet`, `realtek_multi_gigabit_ethernet`, `intel_multi_gigabit_ethernet`: the
provisional names in milestones 1197, 1198 and 1200. Speed does not mark a family. Intel's `e1000e`
and `igb` families are both gigabit, so `intel_gigabit_ethernet` cannot say which one it drives,
and milestone 1199 offers it only if one crate takes both. The RTL8125's register family runs from
2.5 to 10 gigabits. And the company in the name carries D's acquisition problem.

## Door 2: the rename of `e1000e`

This door opens only if the architect chooses A.

### 2A, recommended: rename `e1000e` to `e1000e_ethernet` before its first publication

The crate has never reached crates.io; it carries five pre-release tags, `v0.1.0-pre.1` to `v0.1.0-pre.5`. No
partsfoundry repository depends on it, and basalt names it nowhere. The steps, each landing in its
own repository first:

1. partsfoundry/e1000e: the package name in `Cargo.toml`, the `use e1000e` paths in the doctests,
   examples, fuzz crate and tests, and the README and changelog.
2. The repository rename to partsfoundry/e1000e_ethernet. GitHub redirects the old URL for the web
   and for git, so nife's pin keeps resolving until it moves.
3. Tags: the five existing tags stay where they are and name the old package. The next pre-release
   tag is the first under the new name.
4. partsfoundry/crate-workflows: the `e1000e` key in `settings/repository-settings.json`, which
   holds the repository's description.
5. nife: the two pins in `kernel/Cargo.toml` and `components/Cargo.toml`, moved to the new URL and
   revision, and about fifteen lines of `e1000e::` paths in eight files. QEMU's `-device e1000e`,
   the `e1000e_transport` module and the Linux driver keep their names.
6. basalt's pin of nife, bumped in its own pull request citing the nife commit.

### 2B. Keep `e1000e` as a recorded exception

It saves the steps above and breaks the condition
that the convention fit every case. A crate list where one Ethernet driver lacks the suffix tells a
reader the rule is optional.

### 2C. Rename at the crate's release review instead of now

The review reopens names that a later rule overtook anyway. It costs the same steps later, with more nife call sites by then, and
leaves the crate list inconsistent while the five new crates are written.

## The seven questions

1. What else did this weigh? Options B to F above, each with its reason, and 2B and 2C for the
   rename.
2. What does the tree already do? `designware_ethernet` follows A already, and `e1000e` follows
   C, the driver name alone. The transport rule names `e1000e_transport`, `virtual_io_net_transport` and
   `designware_ethernet_transport`. It refuses a vendor prefix and qualifies only an ambiguous
   family, which is E. `jh7110_entropy` names a part, and `designware_mobile_storage` a product line.
3. Prior art outside the tree, read from source: Linux, FreeBSD, OpenBSD, NetBSD and Redox name
   their drivers with short family or chip words (`e1000e`, `em`, `wm`, `rge`, `rtl8168d`, `vio`). Only
   Linux's `stmmac` carries a company, a licensee's, and the systems disagree with one another. crates.io has no convention:
   `virtio-drivers`, `ixgbe-driver`, `e1000-driver`, `eth-igb`, `eth-intel`, `realtek-rtl8125` and
   `rtl8139-rs` mix all four forms. The tables are in the appendix.
4. Is the premise true? Yes, with the two corrections above: the Realtek parts are two families,
   and the owner's driver split (Realtek's `r8126`, `r8127`) can be finer than the register family.
5. What does each option cost? A costs the six steps of door 2. B and D cost no rename but fail
   on names that a crate cannot carry or that stop being true. C costs nothing now and a forced exception at
   `igc`. E keeps `e1000e` and makes one exception at
   `igc`. F costs no rename and names no family.
6. How reversible is it? Fully until a crate is published, and not at all after. Nobody outside
   has acted on `e1000e`: no publication, no dependent outside nife, no stars or forks.
7. Would we still choose A if all options cost the same? Yes. Under equal cost A is the only
   option that names the family, says what the crate is and fits every case. Door 2's cost is the
   one argument for E, and it concerns effort.

## Name checks

The crates.io API answered on 2026-12-01 (UTC) for both the underscore and hyphen spellings, since
crates.io treats them as one name. All seven names under A are free: `designware_ethernet`,
`e1000e_ethernet`, `igb_ethernet`, `igc_ethernet`, `r8168_ethernet`, `r8125_ethernet` and
`virtual_io_ethernet`. Of the bare words, `e1000e`, `igb`, `r8168`, `r8125` and `r8169` are free;
another crate holds `igc`. The partsfoundry organization has `designware_ethernet` and `e1000e` and none of the
six new names.

## What waits on this

Each of the five driver milestones holds a crate-name door with a provisional name. Under A they
resolve as follows:

- [milestone 1196 (a virtio-net driver crate that lays out its own queues)](../roadmap/1196-a-virtio-net-driver-crate-that-lays-out-its-own-queues.md),
  D1: `virtual_io_ethernet`, which the block lists as an alternative to its provisional
  `virtual_io_network`. The specification's own word is network device, so `virtual_io_network` is
  the one candidate with a case against `_ethernet`; A keeps the suffix the same for all seven.
- [milestone 1197 (a driver crate for the Realtek RTL8111 gigabit family)](../roadmap/1197-a-driver-crate-for-the-realtek-rtl8111-gigabit-family.md),
  D2: `r8168_ethernet`.
- [milestone 1198 (a driver crate for the Realtek RTL8125 2.5-gigabit family)](../roadmap/1198-a-driver-crate-for-the-realtek-rtl8125-2-5-gigabit-family.md),
  D3: `r8125_ethernet`, which fits either answer to its D2 (the RTL8126 and RTL8127).
- [milestone 1199 (a driver crate for the Intel I210)](../roadmap/1199-a-driver-crate-for-the-intel-i210.md),
  D4: `igb_ethernet`, which fits its D3 (claim the 82576 too).
- [milestone 1200 (a driver crate for the Intel I225 and I226)](../roadmap/1200-a-driver-crate-for-the-intel-i225-and-i226.md),
  D2: `igc_ethernet`.

The register findings above also bear on the one-crate-or-two doors (1197 and 1198 D1, 1199 and
1200 D1): each pair is two families, so A gives two names. [Milestone 1201 (the shared
network-driver pieces)](../roadmap/1201-shared-network-driver-pieces.md) names a PHY crate and a link
crate, which drive no controller, so this convention leaves them alone. The rename of `e1000e`
waits on door 2.
