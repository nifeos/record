---
status: AMENDED
raised: 2026-09-24
decided: 2026-09-25
ratified_by: calef
---

# 218. Prove riscv64 with a Kani fork pinned to the upstream pull request

Ruled 2026-09-25 (UTC), under [§46 (thin primitives or whole subsystems)](0046-dependency-rule.md),
on the proposal milestone 589 (Kani can prove riscv64 from the hosts we already have) was promoted
from, and amended the ruling 2026-12-04 (UTC). *(Section and milestone numbers provisional until
the merge queue lands them. The title is provisional.)*

## The ruling

nife proves its kernel for `riscv64gc-unknown-linux-gnu` from an aarch64 or x86_64 host with a Kani
that can target it, and the same change goes upstream. The research behind it is milestone 589's
block: CBMC is host-independent and already knows riscv64, so what Kani lacks is a riscv64 *target*,
not a riscv64 *host*. Four places in Kani hard-code the host triple; the change unpins them.

- What is built: Kani from a pinned commit on the `riscv64-target` branch of
  [nifeos/kani](https://github.com/nifeos/kani), a public fork whose branch carries the upstream
  pull request, [model-checking/kani#4913](https://github.com/model-checking/kani/pull/4913)
  ("Add an unstable --target option and a riscv64 machine model"). The pin is one commit, named in
  one file in nife, and moves by pull request. nife selects the target with kani#4913's `--target`
  option, so returning to stock changes nothing about how nife invokes proofs.
- Where the fork lives: in nifeos, because its only user is nife's riscv64 `kernel` row. The
  partsfoundry crates prove with stock Kani on the host. The upstream pull request stays on its
  author's fork, calef/kani, and nifeos/kani's branch follows that branch. The precedent is
  partsfoundry/rsext4, which tracks its upstream's development branch and which nife pins by commit
  (nifeos/nife#4528).
- Its exit: [model-checking/kani#2402](https://github.com/model-checking/kani/issues/2402)
  ("Command-line flag to change model target or environment"), which kani#4913 answers. When kani#4913
  ships in a Kani release and the tree's stock Kani pin reaches it, nife goes back to stock Kani for
  riscv64 and deletes the pin and the fork build.
- Its cost: riscv64 proofs run on an unreleased Kani, ahead of the stock release every other row
  uses, so two Kani builds that differ by more than one target prove the `kernel` row. And
  one CI job, `prove the kernel on riscv64` (provisional), which builds the pinned Kani on the
  existing arm64 runner, cached on the pin.

## What was refused

From the proposal's options, each with its reason:

- Upstream only, and wait. Lost on time, not merit: [#2402](https://github.com/model-checking/kani/issues/2402) has been open since 2023-04-23,
  and kani#4913 has waited on review since 2026-10-05 with no Kani release planned, so riscv64 would
  stay unproved for an unknown time.
- A native riscv64 host (`radon` or the Scaleway RV1). It needs the same compiler change anyway,
  plus a CBMC built from source, Linux on a board whose job is running nife, and a self-hosted runner
  executing pull request code on calef's LAN.
- Compile asm-free riscv64 files as a proof-only module on the aarch64 host (the
  `riscv64-code-the-prover-can-already-compile` proposal's option 1, which milestone 432 (the RISC-V IOMMU driver has no counterpart to the SMMU's proofs) builds).
  Not chosen, because its reach is smaller: the target flag compiles every riscv64 line with the real `crate::arch`
  underneath. It is not wasted: its harnesses run natively under this job once both land.
- A patch file applied to each Kani release tag. A patch kept minimal drifts from kani#4913's
  interface, so deleting it would change how nife invokes proofs. A backport of kani#4913 onto a release
  tag needs its conflicts resolved by hand at every release: onto `kani-0.68.0`, 5 files conflict
  in 8 regions (measured 2026-12-04 UTC).

## What this does not change

It does not make `asm!`, fixed-address MMIO or the four riscv64 `.s` files provable; those stay
outside the prover on every host, and [`notes/kernel-proofs.md`](../../notes/kernel-proofs.md) says
how far the reach goes. It does not touch `design/fatal-risks.md`, which is an architect's file; its
sentence that riscv64 is unreachable becomes false when this lands, and milestone 589's follow-on
routes that correction.
