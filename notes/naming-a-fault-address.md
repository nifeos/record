# Naming a fault address from a shipped image

*Name: provisional, minted 2026-12-01 (UTC) by maintainer/strip-shipped-symbols.*

A shipped nife program or release kernel carries no symbol table and no debug information
(`read_stripped` in nife's `xtask`, `llvm-objcopy --strip-all`). A fault prints raw addresses, and
nothing on the machine can name them. Name one against a rebuild of the commit the image came from:
the build is reproducible (nife's `script/build-is-reproducible`), so the rebuild's unstripped ELF
is the one the shipped bytes came from.

1. Check out the nife commit that built the image (for a basalt image, the commit its manifest
   pins). Build what shipped the same way: `cargo xtask base-image <arch> --release`, or
   `cargo xtask uefi-image --release` for the tree's own x86_64 image.
2. Confirm the rebuild matches. The stripped copy, `target/stripped/<tag>-<program>`, has the same
   SHA-256 as the shipped program.
3. Name the address against the unstripped ELF, `target/<triple>/release/<program>` (the kernel's
   is `kernel`). Programs and kernels link at fixed addresses, so the address needs no adjustment.
   The pinned toolchain's `llvm-tools` component has `llvm-objdump`, which prints the instruction
   under the name of the function that holds it:

   ```sh
   llvm-objdump -d --no-show-raw-insn -C --start-address=<pc> --stop-address=<pc+4> <elf>
   ```
