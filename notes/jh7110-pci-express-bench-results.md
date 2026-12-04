# The JH7110's M.2 root port at the bench: results from radon

*Name: provisional, minted 2026-12-03 (UTC) by lane/radon-bench-2026-12-03.*

These are the results of [the runbook](jh7110-pci-express-bench.md), by its check numbers. They are for
milestone 163 (the JH7110's PCIe root complex).

## 2026-12-03 (UTC)

nifeos/nife's `bench/radon-2026-12-03/README.md` holds the log, the builds and the diagnostic diff.
The kernel is `c033dbd61c` plus that diff, which adds register reads and prints. Boot 3 was warm,
boots 4 to 8 cold, on one board with one drive. All six print the same bring-up values.

**The boots edit the tree.** This firmware's tree names `plda,pci-xpressrich3-axi` with `status
"disabled"`, so a stock boot prints `port One stays off`. The U-Boot script adds one mainline-shaped
node, with Linux v6.12's values, to a copy of the tree in RAM.

| # | result |
|---|---|
| 1 | FAIL with the firmware's tree; PASS with the added node (PERST# pin 28) |
| 2 | PASS: 0 rejected steps; SYS `(already up)`, STG 3 clocks and 6 of 6 resets |
| 3 | PASS |
| 4 | PASS: `link up after 1 read(s), status 0x00000130` |
| 5 | PASS: `1556:1111` |
| 6 | FAIL: `15b7:5009` class `010802` at `01:00.0`, and the same device at `01:01.0` to `01:1f.0` |
| 7 | PASS: 500107862016 bytes, `agrees` |
| 8 | PASS: `landing` `d9946f5cdaa3c7b9..` both times in five boots; 169.5 to 172.4 MB/s |
| 9 | PASS for checks 2 to 5, 7 and 8 over the cold boots; check 6 fails each time |

The boots show:

- Unsupported requests: the walk read every device number on bus 1 and nothing trapped. It saw no
  absent device, because of the next item.
- Aliased devices: this bridge answers each of the 32 device numbers with the same drive. The list
  has 33 functions, and the drive is one of them.
- DMA coherence: both landing reads agree and the namespace size agrees, so the data reaches the CPU.
- The translation window: inbound word `0x600` reads `0x3b` before the kernel's write and `0x7b`
  after it. That kernel ORs its size field `0x25` into a field that holds `0x1d`, so the result is
  `0x3d`, which by PolarFire's encoding is 2^62 bytes and not 2^38. What the hardware does with
  it is unknown. nife#4434 replaces the field, and 2026-12-04 below reads `0x4b`.

They do not show:

- That the bytes are the drive's. Nobody compared them with another machine's reading.
- The window's size, or that the hardware needs the write. Every boot made the write.
- A link's behavior over time. Zero misses in five cold boots excludes only a miss rate above about
  45 percent, at 95 percent. Each boot's link was up at its first read, so a 10-read budget would
  have passed too.
- Writes, interrupts, port 0, another drive or another board.

## 2026-12-04 (UTC): the window's size and one device per link

nifeos/nife's `bench/radon-2026-12-04/4434-README.md` holds the log and the build: three cold boots
of one image, with the tree edited in U-Boot as above. The image is a bench commit, never pushed,
that merges nife#4434's change into `main` and pins partsfoundry/pci_configuration_space#11 at
`828275cfbe`, its head then. nife#4434 merged as nifeos/nife@1d53e3de10. #11 merged as `8f9385772b`,
whose `src/` differs from `828275cfbe` only in doc comments, and nife#4540 pins it, merged as
nifeos/nife@94fb8c082e.

| # | result |
|---|---|
| 2 | PASS: 0 rejected steps; SYS `(already up)`, STG 3 clocks and 6 of 6 resets |
| 4 | PASS: `link up after 1 read(s), status 0x00000130` |
| 5 | PASS: `1556:1111`, `bridge to buses 01..=01` |
| 6 | PASS: `01:00.0 15b7:5009` class `010802` alone, `2 function(s) over 2 bus(es)` |
| 7 | PASS: 500107862016 bytes, `agrees` |
| 8 | PASS: `landing` `d9946f5cdaa3c7b9..` both times on each boot; `READ-AT-RATE`, 167.3 to 168.4 MB/s |

The boots show:

- The translation window: inbound word `0x600` reads `0x3b` before the kernel's write and `0x4b`
  after it, a size field of `0x25`, 2^38 bytes, where the OR gave `0x7b`. The DMA buffer is at
  `0x420f9000`, above the first 1 GiB that `0x3b`'s field (2^30) covers, and the landing reads
  agree, so the new size took effect.
- Aliased devices: the root port is type 4 with Alternative Routing-ID Interpretation forwarding
  off, and the walk reads device 0 alone on bus 1. Where the walk of 2026-12-03 found 33 functions,
  this one finds 2. On xenon the same pin lists the same 17 functions as before
  (`bench/xenon-2026-12-04/README.md`), since each of its two root ports has device 0 alone below it.

They do not show:

- That the bytes are the drive's. The digests repeat across boots, and nobody has compared them
  with an independent reading of the drive.
- The bus addresses above 2^38, or whether any of them alias onto memory.
- A stock boot. Each boot edited the tree in U-Boot.
- A rare failure. Zero misses in three cold boots excludes only a miss rate above about 63 percent,
  at 95 percent.
