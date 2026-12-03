# Device details: an appendix to notes/progenitor-boot.md

*Name: provisional. For what two device starters must get right. calef names files.*

## The entropy refusal

With no virtio-rng, the progenitor builds the instruction service only when the boot information
page's seed-instruction fact names `boot_information_contract::seed_instruction::NATIVE`. A first
draw of all zeros (`moho_abi::entropy::readiness`) is a refusal: the progenitor deletes the request
endpoint and says `progenitor: no entropy service; nothing at the prompt can draw random bytes`.
There is no fallback to `RDRAND` or `RNDR`
(DRBG output, which `components/src/entropy.rs`'s header refuses) and no software generator. The
bytes served are the instruction's own, unmixed and not health-tested after the first draw: option
A of DECISIONS §137 (a hardware TRNG with no published health-test claim), which every other backend here takes. §137 is `DECIDED` (2026-10-28 UTC): continuous SP 800-90B health tests in the driver, falling back to another source on failure if one is present and refusing loudly otherwise. Those tests are not built yet.

On an `x86_64` boot from a file, `install_service::offer` has the kernel build an instruction
service of its own for the installer. The progenitor's is a second instance and reads its own
readiness report, so the installer cannot take the verdict from it.

## The screen handover

The order is the handover. `boot_screen_terminal` finds both programs first, so a build that lacks
one leaves the kernel painting rather than a blank screen. Then `crate::console::yield_screen`
clears the screen and stops the kernel's `print!` from painting it, under the console lock, and only
then is the driver spawned. There is no moment with two painters. Afterward the kernel's own lines
go to the UART alone.

A screen whose framebuffer is kernel memory is kept. `ramfb` on the two `virt` boards puts the
framebuffer in `kernel/src/screen.rs`'s own `.bss`, and mapping that range into a driver would hand a
userspace process a window onto kernel statics. The check is a range test made before the yield,
so a refusal leaves the kernel painting, and milestone 157 (real display output on the board)'s U-Boot aperture passes it unchanged.

A refusal after the yield (a screen too large to map, `display_service`'s `MAXIMUM_APERTURE_PAGES`)
leaves the screen blank, and the boot goes on over the UART. That is a bound no screen in the fleet
is near, so it has no second handover path. When the function returns, the driver and terminal are
running and the terminal has painted its blank grid.
