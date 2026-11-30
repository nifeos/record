---
status: NOT-STARTED
raised: 2026-11-30
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1193. Every shipped artifact builds the same bytes twice

*(The number, title and slug are provisional. The branch that wrote this block is
`roadmap/1192-1193-stall-report-and-reproducible-build`.)*

Raised 2026-11-30 (UTC), decided the same day: raise it. Decided 2026-11-30 (UTC) as well: widen
`script/build-is-reproducible` to everything shipped, then make it a required check.

`script/build-is-reproducible` reads the aarch64 release kernel only. nifeos/nife#4250
(`lane/ci-merge-group-gating`) measured the widened check before adding it and left it out, because
most of what ships is not reproducible. The measurement: two `git archive` extractions of one commit
at two paths on one macOS host, each building the three release kernels,
`cargo xtask uefi-image --release` and `cargo xtask base-packages` for each architecture, then a
byte comparison.

| artifact | reproducible? | why |
|---|---|---|
| aarch64 release kernel | yes | |
| riscv64 release kernel | yes | |
| x86_64 release kernel | no | its `.rodata` embeds the programs' loader digests, which differ |
| release `BOOTX64.EFI`, x86_64 initial ramdisk | no | they carry the kernel and the programs |
| programs: 105 of 309 binaries | no | causes 1 and 2 below |
| packages (`target/packages/*.nifepkg`, `catalog`) | no | every package checked differs, carrying those programs |

Why a stranger would want it: a digest that a recipe or a kernel vouches for is only worth anything
if someone else can rebuild the artifact and get it.

## The causes found

1. **Absolute build paths in code.** `jig`, `mdr`, `redoxfs_server` and `mkfs` (13 binaries across
   architectures) differ in `.text` and `.rodata`. They are their own workspaces, so the `crates/`
   they depend on by path (`approval_file`, `memory_region_heap`, `user_mode_runtime` and others)
   compile with absolute paths, and panic locations embed the build directory.
2. **ThinLTO symbol suffixes.** The other programs that differ have identical `.text`, `.rodata` and
   `.data`; only `.symtab` and `.strtab` differ, in the `.llvm.<hash>` suffix LLVM gives promoted
   local symbols. The shipped "stripped" binaries keep their symbol table, so the difference ships.
3. **Home-directory paths.** The binaries embed `~/.cargo/git/checkouts/...` and
   `~/.rustup/toolchains/...`. They matched in the measurement because both legs ran on one host,
   and would differ between machines.

Reuse: milestone 917 (basalt's packages build reproducibly) met causes 1 and 3 in basalt's build and
fixed them with cargo `trim-paths` and relative inputs (nifeos/basalt#29); the same remedies apply
here. Debian's and Arch's reproducible-builds practice, which `--remap-path-prefix` comes from.
`diffoscope` for reading a difference, as 917 found, rather than as a dependency.

## Done when

The widened `script/build-is-reproducible` (every release kernel, `BOOTX64.EFI`, each initial
ramdisk, every program and every package with its catalog) passes, and its CI job is a required
check.

## BUGS

- Both legs of the check run on one host, so cause 3 does not fail it. A fix for cause 3 is proven
  only by a build on a second machine.

## Index row

Only the aarch64 and riscv64 release kernels are known to rebuild identically; the x86_64 kernel,
`BOOTX64.EFI`, 105 of 309 programs and every package do not. Removing three causes (absolute paths in
separate workspaces, LLVM symbol suffixes in an unstripped symbol table, home-directory paths) lets
the check cover everything shipped and become required.
