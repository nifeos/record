# radon's audio path, read 2026-12-09

The hardware behind [§337 (the audio-out contract)](../0337-the-audio-out-contract.md). The main page
is complete without it. Nothing here was measured on the board. Each fact says whether a source was
read (READ) or recalled and unconfirmed (RECALLED). Linux's files are GPL, so they are cited for
facts only, as the prior-art rule asks, and no code follows them. No BSD, U-Boot, Zephyr or seL4
driver for these blocks turned up in a code search, which is a search result and not proof of
absence.

## The jack is the PWMDAC and nothing else

- READ, mainline Linux `jh7110-common.dtsi`: a `simple-audio-card` joins the pulse-width-modulation
  digital-to-analog converter (PWMDAC) to a dummy codec. GPIO33 carries the left output
  (`GPOUT_SYS_PWMDAC_LEFT`, function 28) and GPIO34 the right (`GPOUT_SYS_PWMDAC_RIGHT`, 29).
- READ, the VisionFive 2 schematic V1.2A, the "MIPI_TX/RX&AUDIO" page: nets `DAC_PWML_GPIO33` and
  `DAC_PWMR_GPIO34` go to the headphone jack as `HP_L` and `HP_R`. Each channel has a passive
  resistor-capacitor filter and electrostatic-discharge diodes, with no active part. The topology
  was read from extracted text, so check it against the page image before a driver depends on it.
- READ, the VisionFive 2 datasheet v1.53, "Audio Jack": a 4-ring 3.5 mm jack, analog output.
  The datasheet gives no circuit.
- No codec or amplifier chip matched in the schematic text. So milestone 1172's "unverified: that
  those two pins drive the jack" is now read, from the schematic.

## The PWMDAC block

- READ, `jh7110.dtsi`: base `0x100b0000`, 4 KiB, disabled until a board enables it. The board file
  enables it.
- READ, mainline `jh7110_pwmdac.c`: two registers. `0x00` is the sample write port. One packed
  32-bit word is a stereo frame and a 16-bit write is a mono frame. Which half is left is not
  stated. `0x04` is control. Bit 0 enables, bit 1 picks 8 or 10 bits, bits 3:2 set the duty-cycle
  position, bits 12:4 hold a divider minus one, bit 13 is data change, bit 14 inverts the top bit
  (signed to unsigned), and bits 17:15 hold a left shift.
- READ: the sample rate is the core clock divided by 256 and by the control register's divider. For
  48 kHz that clock is 12.288 MHz. Mainline supports signed 16-bit little-endian, one or two
  channels, up to 48 kHz.
- READ: no `interrupts` property in the device tree and no interrupt code in the driver. An
  underrun cannot reach the processor.
- READ, a third-party hobby kernel, license unconfirmed: it polls `0x08` bit 1 as "FIFO full" and
  says the FIFO is two entries deep. Neither mainline nor StarFive's vendor driver reads `0x08`, so
  no primary source confirms it. It is a bench question.
- READ: DMA handshake number 22, `tx`.

## Clocks, resets and pins

- READ, mainline `starfive,jh7110-crg.h` and `clk-starfive-jh71x0.c`: the system clock generator
  holds `PWMDAC_APB` (clock 157, offset `0x274`, a gate under `apb0`) and `PWMDAC_CORE` (158,
  offset `0x278`, a gate and divider of 1 to 256 under `audio_root`). Bit 31 enables and bits 23:0
  divide. The offset is four times the clock number.
- READ: reset `PWMDAC_APB` is system reset 96, assert register `0x304` bit 0, status register
  `0x314`. A deassert waits on the status bit and hangs if the clock is gated, so the clock comes
  first.
- READ: PLL2 feeds `audio_root`, and the only PLL2 preset in mainline is 1188 MHz. Divided by 8 it
  is 148.5 MHz, and a divide by 12 reaches 12.375 MHz, 0.7 percent above 12.288 MHz. The audio rate
  would be 48.34 kHz, a pitch error of about 12 cents. That is inside milestone 1172's 1 percent
  frequency bound, and outside OpenBSD's 0.5 percent rule of thumb. Exact 12.288 MHz needs PLL2
  reprogrammed, whose other consumers are unmapped. (Derived here, not measured.)
- READ, `jh7110-pinfunc.h` and `pinctrl-starfive-jh7110.c`: the system pin mux is at `0x13040000`.
  The output-select word for a pad is at `0x40 + 4 * (pin / 4)`, one byte per pad, and the
  output-enable word is at `4 * (pin / 4)`. GPIO33 and 34 share the word at `0x60`, bytes 1 and 2.
  Write 28 and 29 there and 0 to the enables. The byte lanes are derived from that formula. Pad
  settings in mainline: bias off, drive strength 2, input off.

## The DMA engine

- READ, `jh7110.dtsi`: `dma-controller@16050000`, `starfive,jh7110-axi-dma`, interrupt 73, four
  channels, 16-beat bursts, blocks up to 65,536 items. It needs two clocks and two resets in the
  storage clock group.
- READ, `dw-axi-dmac.h`: common registers at `0x10` (configuration), `0x18` (channel enable) and
  `0x30` (interrupt status); each channel has source, destination, block-size, control,
  configuration and linked-list-pointer registers. The linked-list item holds source, destination,
  block size, the next pointer, and two control words. The channel bank stride and the common-register
  base are unread. The peripheral handshake goes in the destination-peripheral field of
  configuration word 2 (bits 16:11, per the header, with the source field at 9:4). The databook, or
  StarFive's technical reference manual, is the document that settles them.
- READ: the JH7110 device tree names no IOMMU. The engine writes physical addresses, so whoever
  fills its descriptors can reach all of memory. Under `notes/dma.md`, a driver's own writes to a
  register page that names DMA addresses, with no IOMMU, are confined by that driver's code and
  nothing else.
- Whether the CPU could feed the PWMDAC by hand: the register is memory-mapped, so it can be
  written, but with no interrupt and a possible two-entry FIFO the writer must keep a 20.8
  microsecond pace. Unknown, and a bench question; the contract does not depend on it.

## I2S, TDM and the header

- READ, `jh7110.dtsi`: transmitters at `0x120b0000` (DMA 47) and `0x120c0000` (DMA 48), a receiver
  at `0x100e0000`, a time-division-multiplexed (TDM) block at `0x10090000` (DMA 20 receive, 21
  transmit).
- READ, `jh7110-pinfunc.h`: I2S and TDM signals can be routed to general-purpose pins through the
  pin mux. Which header pins, and whether the pads tolerate it, is unread. StarFive's 40-pin header
  guide lists no I2S function.
- The header carries logic-level signals. An analog output needs an external converter board.

## The driver's list

1. Enable the APB and core clocks, then deassert reset 96 and wait for its status bit.
2. Choose the audio clock: leave PLL2 and accept 48.34 kHz, or reprogram PLL2.
3. Route GPIO33 and GPIO34 to functions 28 and 29, outputs enabled.
4. Program the control register and write the sample port.
5. For gapless sound, program the DMA engine: its two clocks and resets, one looping chain of
   descriptors over the ring, handshake 22, the block-complete interrupt (73).
6. Report the actual rate to the contract's client.

## What only the board can answer

1. Does the sample port take writes at processor speed, how deep is the FIFO, and what does an
   overrun or underrun sound like?
2. Is `0x08` a status register, and is bit 1 "full"?
3. Which half of the packed word is left, and in what byte order?
4. What do the data-change and shift fields do, and what idle value is silence?
5. Is there a click when the enable bit flips?
6. Is the carrier filtered enough at the jack, measured with an analyzer?
7. What PLL2 rate does the boot firmware leave, and can it move without disturbing the other
   consumers?
8. Does the engine need the extra handshake-select register that mainline's header defines?
9. Is the jack's ring order as the schematic suggests, with no microphone path?

## Sources

All fetched 2026-12-09. The mainline paths are `arch/riscv/boot/dts/starfive/`, `sound/soc/starfive/`,
`drivers/clk/starfive/`, `drivers/pinctrl/starfive/` and `drivers/dma/dw-axi-dmac/` in the Linux
tree (commit not pinned), and the VisionFive 2 V1.2A schematic and the datasheet v1.53 from
StarFive's documentation site. The research pass read these and I re-read none of them, so the
unconfirmed items above stay unconfirmed.
