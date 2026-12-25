# Proving `kernel/src` for riscv64 with a patched Kani

*Name: provisional, minted 2026-09-25 by milestone 589 (Kani can prove riscv64 from the hosts we
already have). The native riscv64 route, beside the aarch64-host one.*

An appendix to [`notes/kernel-proofs.md`](../kernel-proofs.md).

Stock Kani compiles for the machine it runs on. `kernel/src/arch/mod.rs` picks its subtree by
`target_arch`, so until 2026-09-25 no job anywhere compiled a line of `arch/riscv64/`. No riscv64 host
is needed to fix that. CBMC checks a goto program and does not care where it runs, and it has known
riscv64's machine model for years. What Kani lacked was a riscv64 target.

DECISIONS §218 (Kani for riscv64) is the ruling. nife builds Kani from one commit of calef/kani's
`riscv64-target` branch, which carries model-checking/kani#4913, "Add an unstable --target option
and a riscv64 machine model". nife's `.kani-riscv64` names the commit. `script/verify-riscv64`
builds it with `cargo build-dev --lib-target riscv64gc-unknown-linux-gnu` and proves with
`--target riscv64gc-unknown-linux-gnu -Z unstable-options`. The `prove the kernel on riscv64` job
in `.github/workflows/verify.yml` runs it on the arm64 runner, cached under the pinned commit and
the script's hash.

## The pin

- `helpers/kani-pin-check.sh`, in `script/lint`, fails unless the stock `kani-<.kani-version>`
  tag is an ancestor of the pin, so a stock Kani bump goes red until this row catches up. A pin
  knowingly behind stock passes only with one line in `.kani-riscv64`,
  `# Behind stock since <YYYY-MM-DD> (UTC): <why>.`, and the check refuses that line once the pin
  holds the tag again. It reads the history from a fetch of commits only (`--filter=tree:0`)
  that it keeps in a bare repository, and touches no network once both commits are there.
- `script/kani-riscv64-bump` merges model-checking/kani's `main` into calef/kani's `riscv64-target`,
  the head of kani#4913, and moves the pin to the new head. When the merge conflicts, or the branch
  no longer holds the pinned commit, it exits 1, pushes nothing and leaves the pin alone. The
  `kani riscv64 bump` workflow that runs it stays off until calef/kani grants it write access,
  milestone 1230 (nife's patched riscv64 Kani is kept current); until then a person runs the
  script with push rights to calef/kani.
- A change to `.kani-riscv64` or `script/verify-riscv64` runs the proofs on its own pull request,
  so a pin pull request builds and proves the new commit before it merges.

When kani#4913 ships in a Kani release that `.kani-version` reaches, nife deletes `.kani-riscv64`,
`script/verify-riscv64` builds stock Kani with the same flags, and the check and the bump go.

## EXAMPLES

The kernel row for riscv64, from an aarch64 or x86_64 machine, macOS or Linux:

```console
$ script/verify-riscv64
==> Kani at calef/kani@84ee0c3769... already built at ~/.cache/nife-kani-riscv64/kani (cache hit)
==> kani: kernel (...)
Complete - 14 successfully verified harnesses, 0 failures, 14 total.
==> all 14 linked harnesses carry the riscv64 machine model Kani wrote
==> the kernel proved for riscv64gc-unknown-linux-gnu
```

The first run fetches calef/kani at the pin and builds it into `~/.cache/nife-kani-riscv64/kani`,
with CBMC and kissat from the stock release bundle of the version the commit's `Cargo.toml` states.
It refuses a bundle whose CBMC or kissat differs from the commit's `kani-dependencies`. Measured on
2026-12-05 (UTC) on a macOS arm64 host: 93 s cold and 404 MB on disk, 8 s warm. Later runs reuse the
build until the pin moves. The build touches nothing in `~/.kani` or `~/.cargo/bin`.

One harness: arguments after the script name go to `cargo kani`.

```console
$ script/verify-riscv64 --harness the_run_end_is_exact_and_refuses_exactly_what_does_not_fit
```

By hand, with CBMC first on PATH:

```console
$ K=~/.cache/nife-kani-riscv64/kani
$ PATH="$K/cbmc/bin:$PATH" "$K/src/scripts/cargo-kani" -p kernel \
      --target riscv64gc-unknown-linux-gnu -Z unstable-options --ignore-global-asm
```

Call `cargo-kani` by path, never as `cargo kani`. Cargo looks in `~/.cargo/bin` before PATH for a
subcommand, so a stock install there would win and prove the host's `arch/` instead. The script
guards against the same mistake twice: it hands `script/verify` the built launcher through
`VERIFY_CARGO_KANI`, which also stops that script installing stock Kani. After the run it requires
goto output from this run under `target/kani/riscv64gc-unknown-linux-gnu/`, and checks that every
linked harness carries the riscv64 machine model Kani wrote.

## What riscv64 support does not reach

The target moves the `cfg` boundary, kernel-proofs.md's stub-list item 3. The other two boundaries
hold on riscv64 exactly as elsewhere. Counts are from the milestone 589 (Kani can prove riscv64 from the hosts we already have) proposal, at base `334804c8e`.

- `asm!`: 56 inline sites in 9 of `arch/riscv64/`'s 13 files. A harness that reaches one fails with
  `TerminatorKind::InlineAsm is not currently supported by Kani`, loudly. Most sites are one-instruction
  wrappers (`csrr`, `sfence.vma`, an SBI `ecall`) that `kani::stub` could replace with a model. [stubbing-an-instruction.md](stubbing-an-instruction.md)
  says how, and what a stub assumes.
- Fixed-address MMIO: 22 volatile sites (`iommu.rs` 13, `mmu.rs` 6, `exceptions.rs` 2,
  `semihosting.rs` 1). Kani reads each as a dereference of an invalid pointer.
  model-checking/kani#1304 is still open, waiting on CBMC's MMIO regions.
- The four `.s` files: boot, context switch, trap entry and FP save, 790 lines. No Kani on any host
  reads them, and `--ignore-global-asm` drops them.

So the reach without stubs is the asm-free, MMIO-light logic. That means `context.rs`,
`interrupt_controller.rs`, the
logic of `iommu.rs`, and pure functions inside asm-bearing files, such as composing `satp`.

## BUGS

- Fourteen harnesses run here, all passing on 2026-12-05 (UTC): the two portable `system_call.rs`
  ones, four in `sched/region_reaping.rs` and two in `sched/rendezvous.rs`, three in
  `arch/riscv64/iommu.rs`, and three in `arch/riscv64/mmu.rs` that stub their `csrr`/`csrw`
  wrappers. The `mmu.rs` three run nowhere else.
- The pin passes only while calef/kani's branch merges each stock release. If the branch falls
  behind a stock bump, the version check holds the bump until a person moves the pin or writes the
  exception line.
- `script/falsifications --sweep` runs stock Kani for the host. It cannot replay a riscv64-only
  harness, so such a record can only be `attested` until that script learns to use this Kani.
