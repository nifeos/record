# Ethernet driver crate names: the evidence

The sources behind [§333 (how the Ethernet driver crates are
named)](../0333-how-the-ethernet-driver-crates-are-named.md), read on 2026-12-01 (UTC) from each
project's head. The main page is complete without it.

## What each owner calls its families

| owner | source | driver or name | parts it covers |
|---|---|---|---|
| Intel | support article 000005480, *Linux Base Driver for Intel Gigabit Ethernet Network Connections* | `e1000e` | PRO/1000 PCI Express 80003ES2LAN, 82563, 82566, 82567, 82571 to 82574, 82577 to 82579, 82583; I217, I218, I219 |
| Intel | the same article, and github.com/intel/ethernet-linux-igb (`src/e1000_hw.h`) | `igb` | 82575, 82576, 82580, I350, I354, I210, I211, DH89xxCC |
| Intel | Linux `drivers/net/ethernet/intel/igc`, maintained by Intel's wired LAN team (`MAINTAINERS`, INTEL ETHERNET DRIVERS) | `igc` | I225 (LM, V, I, IT, K, LMVP), I226 (K, LMVP and the rest of `igc_main.c`'s table), I220-V |
| Realtek | realtek.com, *PCIe FE / GbE / 2.5GbE / 5G / 10G Family Controller Software* | `r8168` | RTL8111B to RTL8111L and RTL8111K, RTL8168B to RTL8168H, RTL8111DP, EP and FP, RTL8118A, RTL8119i, RTL8116AF |
| Realtek | the same page | `r8125` | RTL8125, RTL8125B(G), RTL8125D, RTL8125K, RTL8125BP, RTL8125CP |
| Realtek | the same page | `r8126`, `r8127`, `r8101` | RTL8126; RTL8127; the RTL8101E to RTL8107E Fast Ethernet parts |
| Synopsys | synopsys.com, the Ethernet Quality-of-Service Controller IP page and its 2013 technical bulletin | Ethernet QoS; product identifier `dwc_ether_qos` | the controller `designware_ethernet` drives (cores 4.x and 5.x) |
| Synopsys | synopsys.com, the Ethernet GMAC IP page | Ethernet GMAC; datasheet `dwc_ether_mac10_100_1000_universal` | the 10/100/1000 core (3.x) |
| Synopsys | synopsys.com, the Ethernet XGMAC IP page | Ethernet XGMAC; datasheet `dwc_ether_xgmac` | the 1 to 10 gigabit core |
| OASIS virtio technical committee | *Virtual I/O Device (VIRTIO) Version 1.3*, section 5.1 | Network Device, device ID 1 | a virtual network interface controller with a virtual Ethernet link |

Intel's out-of-tree driver index (intel.github.io/ethernet-linux) lists `igb` but not `e1000e` or
`igc`. Intel publishes `e1000e` through its download center and `igc` only in Linux. Synopsys's
current product pages drop the word DesignWare from their visible text; it survives in the `dwc_`
product identifiers and the site's paths, and every BSD still uses it.

## Synopsys's Ethernet register maps

Linux `drivers/net/ethernet/stmicro/stmmac/hwif.c` selects one of five sets of operations by core:
`dwmac100`, `dwmac1000` (the 3.x GMAC), `dwmac4` with `dwmac410` and `dwmac510` (the 4.x and 5.x
QoS cores), `dwxgmac210` (XGMAC) and `dwxlgmac2` (XLGMAC, the Enterprise Ethernet MAC). Each 4.x and
5.x entry uses `dwmac4_desc_ops`; the XGMAC and XLGMAC entries use `dwxgmac210_desc_ops`.
`designware_ethernet` claims the 4.x and 5.x cores only.

## RTL8168 against RTL8125

From OpenBSD `sys/dev/ic/rtl81x9reg.h` (`re`) and `sys/dev/pci/if_rgereg.h` (`rge`), checked against
Linux `drivers/net/ethernet/realtek/r8169_main.c`.

| register | RTL8168 | RTL8125 |
|---|---|---|
| command | 0x37 | 0x37 |
| transmit and receive configuration | 0x40, 0x44 | 0x40, 0x44 |
| interrupt mask | 0x3C, 16 bits | 0x38, 32 bits |
| interrupt status | 0x3E, 16 bits | 0x3C, 32 bits |
| transmit poll | 0x38 | 0x90 |
| receive descriptor | 16 bytes | 32 bytes, with a receive-side scaling word |

Linux `r8169` keeps one driver for both and tests `rtl_is_8125` (every chip from
`RTL_GIGA_MAC_VER_61` on, so the RTL8126 and RTL8127 too) at twenty sites, starting with which
interrupt registers to touch. The BSDs split the families: `re(4)` on OpenBSD, FreeBSD and NetBSD
covers the RTL8139C+, RTL8169 and RTL8168 parts, and `rge(4)` covers the RTL8125, RTL8126 and
RTL8127 (OpenBSD 6.6, NetBSD 10.0, FreeBSD 15.2).

Inside OpenBSD's `rge`, the RTL8127 (hardware revision 0x6c900000) alone sets `RGE_FLAG_DESCV2`,
which selects `struct rge_tx_desc_v2` and `struct rge_rx_desc_v2`, 16 bytes each, in place of the
32-byte descriptors the RTL8125, RTL8125B, RTL8125D and RTL8126 use. Queue 0's ring base registers
do not move.

Licenses, checked in the source headers: Linux `r8169` is GPL-2.0-only. OpenBSD and FreeBSD `re`
carry Bill Paul's four-clause BSD license with the advertising clause. OpenBSD and FreeBSD `rge` are
ISC. Redox's `rtl8168d` is MIT under the `redox-os/base` license, 463 lines (`main.rs` 119,
`device.rs` 344), and claims PCI IDs 10ec:8168 and 10ec:8169 only.

## I225 against igb

Linux `igc/igc_regs.h` against `igb/e1000_regs.h`, counting each line of the form `#define
IGC_NAME 0xHEX` or `#define E1000_NAME 0xHEX` after stripping comments, and leaving out macros
with arguments: 253 names in `igb`, 205 in `igc`, 141 in both, and 134 of those at the same offset.
The seven that move:

| register | `igb` | `igc` |
|---|---|---|
| interrupt cause read (ICR) | 0x000C0 | 0x01500 |
| interrupt cause set (ICS) | 0x000C8 | 0x01504 |
| interrupt mask set (IMS) | 0x000D0 | 0x01508 |
| interrupt mask clear (IMC) | 0x000D8 | 0x0150C |
| interrupt acknowledge auto-mask (IAM) | 0x000E0 | 0x01510 |
| EEPROM read (EERD) | 0x00014 | 0x12014 |
| EEPROM write (EEWR) | 0x0102C | 0x12018 |

Receive descriptor base for queue n: `igb` uses 0x02800 + 0x100n below queue 4 and 0x0C000 + 0x40n
from queue 4; `igc` uses 0x0C000 + 0x40n for every queue.

Intel's merge of `igc` into Linux (October 2018) gives the reason for a new driver: the I225 behaves
more like the `igb` parts than the `e1000e` ones, and `igb` serves only 1 GbE server parts.
FreeBSD 13.1, OpenBSD 7.1 and NetBSD 10.0 each added `igc(4)` beside their existing Intel driver.

QEMU's `igb` model (`hw/net/igb.c`) presents an 82576, device `E1000_DEV_ID_82576`.

## How other systems name these drivers

| hardware | Linux | FreeBSD | OpenBSD | NetBSD | Redox |
|---|---|---|---|---|---|
| e1000e parts | `e1000e` | `em` | `em` | `wm` | `e1000d` (the older e1000) |
| igb parts | `igb` | `em`, attached as `igb` | `em` | `wm` | none |
| I225, I226 | `igc` | `igc` | `igc` | `igc` | none |
| RTL8111, RTL8168 | `r8169` | `re` | `re` | `re` | `rtl8168d` |
| RTL8125 | `r8169` | `rge` | `rge` | `rge` | none |
| DesignWare QoS | `stmmac` (`dwmac-*` glue) | none read | `dwqe` | `eqos` | none |
| virtio network | `virtio_net` | `vtnet` | `vio` | `vioif` | `virtio-netd` |

Only Linux's `stmmac` carries a company, and it is a licensee's, not the owner's. The rest take a
short family or chip word, and the systems do not agree on which.

## Comparable crates on crates.io

| crate | covers | form |
|---|---|---|
| `virtio-drivers` | every virtio device, the network device among them | specification name |
| `ixgbe-driver` | Intel 82599 and later 10 GbE | Linux driver name plus a suffix |
| `e1000-driver` | Intel 82540EP/EM | Linux driver name plus a suffix |
| `eth-igb`, `eth-intel` | Intel igb parts; Intel e1000 | a prefix plus driver or company |
| `realtek-rtl8125` | Realtek RTL8125 | company plus part |
| `rtl8139-rs` | Realtek RTL8139 | part plus a suffix |
| `dwmac-my` | DesignWare MAC on one board | the Linux glue name |

## Name availability

crates.io API, User-Agent `crate-demand-check`, both spellings of each name.

| name | crates.io | partsfoundry repository |
|---|---|---|
| `designware_ethernet` | free | exists (this crate) |
| `e1000e_ethernet` | free | none |
| `igb_ethernet` | free | none |
| `igc_ethernet` | free | none |
| `r8168_ethernet` | free | none |
| `r8125_ethernet` | free | none |
| `virtual_io_ethernet` | free | none |
| `e1000e`, `igb`, `r8168`, `r8125`, `r8169` | free | `e1000e` exists |
| `igc` | taken: an IGC flight recorder file parser, 0.3.0 | none |
| `virtual_io_network` | free | none |
| `designware_ethernet_quality_of_service` | free | none |
| `designware_ethernet_gmac`, `designware_ethernet_xgmac` | free | none |
| `r8126_ethernet`, `r8127_ethernet` | free | none |
| `ethernet_quality_of_service` | free | none |
