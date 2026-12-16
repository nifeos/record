---
status: BUILT
raised: 2026-11-17
built: 2026-12-14
delivered_by: nifeos/nife#4850
promoted_from: attested-falsifications-replay-where-they-compile
milestone_dependencies: 304, 323
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1264. Attested falsifications replay where they compile

Raised 2026-11-17 (UTC) by lane `audit/2026-11-17-the-verifier`, as finding 3 of the security audit
[the verifier](../audit-reports/2026-11-17-the-verifier.md).

Reuse: `vendor/crate-workflows/helpers/falsify.py`, which replays one package's Kani records on the
host, in the `kani` job of `.github/workflows/falsifications.yml`, in `sweep-x86_64` for the kernel,
and in `falsify-kernel-riscv64` of `.github/workflows/verify.yml`; the patched Kani that
`script/verify-riscv64` builds and caches.

Built 2026-12-14 (UTC) by nifeos/nife#4850, merge commit
`4db52a78e3591a4ba352f2fe127a30cb7304fe0c`, step 2c of nifeos/record#609 under fork F5, ruled D on
2026-12-13. The engine replays all 272 Kani records in 34 packages, and the count of attested
records is zero.

## The problem

A Kani harness compiles for the host, and the sweeps ran on arm64, so every architecture-specific
harness recorded `attested`. Four of the nine such records carried a patch, and the weekly x86_64
job replayed them. Five carried none, and no job showed that their proofs could still fail:

- the three riscv64 MMU harnesses in `kernel/src/arch/riscv64/mmu/proofs.rs`, which only the patched
  Kani proves;
- `every_cpacr_edit_changes_exactly_the_field_it_names` in `kernel/src/arch/aarch64/fp.rs`;
- `no_vector_belongs_to_two_bands` in `kernel/src/arch/x86_64/interrupt_controller.rs`.

A Kani bump, or a change to `patches/kani-0.67.0-riscv64-target.patch`, could blind any of these
five and nothing would notice.

Writing the patches is not enough alone. `--sweep-attested` took every attested record that had a
patch, whatever its architecture, so an aarch64 or riscv64 patch would turn the x86_64 job red.
nifeos/nife#4850 removed that flag and put the host in the patch: one `Architecture:` line in the
prose head, and a record whose hosts exclude the running host takes the verdict `hostless` rather
than a failure.

## The work

1. Each of the five records carries its patch at the conventional path, the edit its prose
   describes, and names it in backticks.
2. A patch's `Architecture:` line names the hosts that replay it, and the engine calls the record
   `hostless` anywhere else. `--architecture riscv64` with the patched `cargo-kani` replays the
   riscv64 records on a foreign host.
3. `falsifications.yml` runs the engine in `kani` on arm64 and in `sweep-x86_64` for the kernel;
   `verify.yml` runs it in `falsify-kernel-riscv64` for the riscv64 records.

## Follow-on

- **Done.** The nine records, and the Kani replay as a whole, by nifeos/nife#4850. The `BUGS` entry
  this block named, on attested arch records, has nothing left to say, since the engine's `hostless`
  verdict covers it.

## Index row

Every attested architecture-specific falsification carries a patch, and a weekly job replays it
where it compiles.
