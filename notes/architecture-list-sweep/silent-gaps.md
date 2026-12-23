# The eleven silent gaps, as the sweep found them

*Name: provisional. After the main page's own heading.*

An appendix to [`notes/architecture-list-sweep.md`](../architecture-list-sweep.md), which states the
result.

Noted 2026-12-23 (UTC): the table and the paragraphs below are the sweep's snapshot of 2026-08-27,
kept as the inventory it is. Milestone 186 (derive the architecture list, and close what it does
not reach) disposed of each finding on 2026-09-23, and [the main
page](../architecture-list-sweep.md) carries the disposition table. The paragraphs below keep the
sweep's day and state how each item ended.

| # | Where | What enumerates | Missing | Evidence that the premise holds |
|---|---|---|---|---|
| 1 | `script/stack-depth-check` (its `arches` list), and its `TRAP_FRAME`, `DISPATCH`, `BODY` dicts | `arches="aarch64 riscv64"` plus three two-key dicts | x86_64 | `kernel/src/arch/x86_64/` has `exceptions.rs` and `trap.s`, so both a trap-frame size and a dispatch symbol exist to name. Its `BUGS` section carries six entries and none is this one. |
| 2 | `script/bootstrap` (its `rustup target add` line) | `rustup target add --toolchain "$channel" aarch64-unknown-none-softfloat riscv64imac-unknown-none-elf` | `x86_64-unknown-none` | The next paragraph in the same file checks for all three QEMU emulators and says "`cargo xtask test` now needs the full set". The bootstrap installs two of the three targets that sentence requires. |
| 3 | `script/drift` (its `rustup target add` lines, and its bare-metal build) | `rustup target add` list; and a bare-metal build that is aarch64 only | `x86_64-unknown-none` in the list; riscv64 and x86_64 in the build | The job's whole purpose is "does a toolchain still build us". A nightly that breaks only the x86_64 kernel is invisible to it. Note the second half independently: riscv64 is installed on line 34 and never built. |
| 4 | `script/toolchain-bump` (its `rustup target add` line) | `rustup target add --toolchain "$new"` list | `x86_64-unknown-none` | A bump installs two of three targets against the new pin, so the first x86_64 build after a bump is the one that discovers it. |
| 5 | `deny.toml`, the `targets` array | two bare-metal targets and three hosts | `x86_64-unknown-none` | `cargo-deny` resolves the dependency graph per target, so a crate reached only under `cfg(target_arch = "x86_64")` gets no advisory, license, or ban verdict. **This one had a scope note and the note went stale**, which is the worse variant: it said x86_64 bare metal "is declared in §19 but not started; it joins this list when it does", and it started. A reader who checked was told the gap was tracked. |
| 6 | `.github/workflows/ci.yml` (the `bench` job) | the bench job's two legs, `script/bench --check` and `script/bench --riscv64 --check` | an x86_64 leg | `cargo xtask bench --x86 --check` exists (`xtask/src/bench.rs`, `bench_x86`) and `bench/baseline-x86_64.txt` is committed. The tripwire is built, the baseline is recorded, and nothing pulls it. |
| 7 | `script/bench` (its header) | the header's `EXAMPLES`, which names only `bench/baseline-aarch64.txt` | `--riscv64` and `--x86` | CI runs `--riscv64` and the script's own documentation does not mention it exists. Two of three architectures are undiscoverable from the front door. |
| 8 | `notes/arch-audit.md`, "What was audited" | "Everything under `kernel/src/arch/`, read in full, both ISAs", and a two-column table | x86_64 | The note contains zero occurrences of "x86". `kernel/src/arch/x86_64/` is 18 files and 6,797 lines, which is **larger than the 6,200-line two-ISA tree that audit read in full**. The audit's own argument is that hand-written arch assembly is the least-verified code in the trusted computing base; a third of it is now unread. |
| 9 | `crates/virtio/src/lib.rs` `barrier`, `components/src/gpu_driver.rs` `barrier`, `components/src/keyboard_driver.rs` `barrier`, `components/src/virtual_io_net_transport.rs` `barrier` | two `#[cfg(target_arch)]` arms with no third arm and no fallback | x86_64 | All four compile for x86_64 (`initial_ramdisk_x86` builds `-p user` for the target; `script/lint` clippies `-p user -p user_mode_runtime --target x86_64-unknown-none --all-targets -- -D warnings` and passes). On x86_64 both arms compile out and the function body is empty, so it emits no compiler fence at all. TSO covers the machine half and nothing covers the compiler half. |
| 10 | `components/src/pgrep.rs`, its `#[panic_handler]` | the same two-arm shape, for a deliberate trap (`brk #0` / `ebreak`) | x86_64 | On x86_64 neither arm compiles, control reaches the spin loop, and a panic becomes a thread burning CPU forever instead of the kill the comment above it promises. `pgrep` is the **only** program in `user/` with a hand-written panic handler of this shape; every other one goes through `crates/user_mode_runtime`, whose arms cover all three ISAs. **Fixed on this branch**, since it is a live defect rather than a coverage gap. |
| 11 | `script/fastpath-footprint`, its `arches` and its `ROOTS` table | `arches="aarch64 riscv64"` plus a two-key `ROOTS` dict | x86_64 | The file has no occurrence of "x86" at all. The IPC fastpath is exactly the kind of thing §19 says must not fit on one ISA and silently not another. Not a one-word widening: it needs `bench/fastpath-x86_64.txt` and `kernel/src/arch/x86_64/fastpath_pad.rs`, neither of which exists, plus an x86_64 `ROOTS` row. |

## The one to read first, because it names its own trap

`script/lint`'s x86_64 user pass carries this sentence, written to justify its own existence:

> Without it, a lane could add an aarch64/riscv64 pair to a user program and never learn that x86
> fell through to nothing until `cargo xtask test --arch x86_64` failed to pack an archive.

Findings 9 and 10 are exactly that, and that gate does not catch them, because falling through to
nothing compiles clean. An empty function is not a warning. This is the strongest argument in the
sweep for the `compile_error!` arm that [design-options.md](design-options.md) proposes as option B:
the gate written to catch this class cannot, and the author knew what to look for.

## Two notes on severity, because overclaiming would waste the reader's time

Finding 9 was latent; finding 10 was live but rarely reached. The x86_64 QEMU runner attached no
virtio disk, NIC, GPU, or RNG (`helpers/qemu-runner-x86_64.sh` said so in its own header), so no
x86_64 boot reached a virtio ring when this was written. The exposure was that the code is
compiled, is shipped in the archive, and is wrong the day a device is attached, which is a day the
roadmap plans for. Finding 10 needed no device: any panic in `pgrep` on x86_64 hung the thread
then, until the sweep itself fixed it. Milestone 420 (x86_64 has one fixture of five and no NIC, GPU,
keyboard or RNG, so its skip count is a device list) built the x86_64 fixture set on 2026-10-19.

Findings 2 through 5 were mitigated by `rust-toolchain.toml`, which carries `targets =
["aarch64-unknown-none-softfloat", "riscv64imac-unknown-none-elf", "x86_64-unknown-none"]` and is
the reason CI's clippy job installs only aarch64 explicitly and still lints x86_64 successfully.
rustup reads that array. So the stale `rustup target add` lines were dead weight against the pinned
toolchain rather than a live breakage. They were still findings, for two reasons. `script/drift` and
`script/toolchain-bump` both added targets to a different toolchain than the pin, where the file's
array did not apply. And a list that was wrong and harmless that day was the exact shape of
`script/stack-frame-check` on 2026-08-24. Milestone 186 closed findings 2, 4 and 5, and milestone
312 (`script/drift`'s lists are derived) had already closed finding 3.

## The two that were another lane's while this ran, and how they ended differently

Both are the same shape as finding 1 and both were held by the lane on pull request #567 while this
sweep ran. That pull request landed 2026-08-27, and it settled one of them and not the other, which
is worth recording because the split is instructive.

`script/stack-frame-check` was then a recorded gap, and is the best example in the tree of the
conversion this note keeps asking for. The lane widened it to accept `--arch x86_64`, ran it, and
found a real offender the first time: `kernel::arch::x86_64::iommu::initialize` at 12,504 bytes
against a 4,096-byte ceiling, from an `Iommu { ctx: [Option<u64>; 256], .. }`, which is the same
"`[T; MAX]` local sized to a table maximum" shape that gate's own first `BUGS` entry describes. So
x86_64 was reachable but deliberately out of the default set, with a `BUGS` entry saying so, saying
what was found, and saying that whether to fix the offender or except it is not that gate's call.
`main` stayed green by naming the finding rather than by not looking. That was exactly the phase-3
outcome milestone 186 plans for, arrived at a day early. On 2026-11-05 (`4eed92d39f`) the gate took
x86_64 into its default set and (`277afb658d`) named the frames over its ceiling.

`script/fastpath-footprint` was assessed and left alone then, still `arches="aarch64 riscv64"` with
no x86 mention anywhere in the file. So it was no longer a claimed item; it was finding 11,
unclaimed, recorded in its own `BUGS` on this branch. It had two absent companions worth naming
for whoever took it: `bench/fastpath-x86_64.txt` and `kernel/src/arch/x86_64/fastpath_pad.rs` did
not exist, where both other architectures had both. The two tripwire file sets diverged:
`bench/baseline-<arch>.txt` was complete at three and `bench/fastpath-<arch>.txt` was at two.
Finding 11 closed before milestone 186 began: `arches` now lists three architectures and
`bench/fastpath-x86_64.txt` exists. Milestone 186 fixed the targets CI's job for it installed.
`kernel/src/arch/x86_64/fastpath_pad.rs` still does not exist.

The ten-versus-eleven count. The table above is the sweep as it was run, when
`script/stack-frame-check` was the prompting instance and `script/fastpath-footprint` was somebody
else's. Read forward from 2026-08-27 it was eleven silent gaps, one of which (`stack-frame-check`)
was converted to a recorded gap by another lane before this note landed. The table is not
renumbered, because an inventory records what the sweep found rather than what survived it. After
milestone 186 (derive the architecture list, and close what it does not reach), only finding 8
remains open, as milestone 187 (read the x86_64 arch tree through the lens the first arch audit
used).

`.github/workflows/ci.yml` then installed two bare-metal targets for each of the two jobs, under a
comment reading "Both bare-metal targets, because this gates both (§19 parity: a frame that fits on
one ISA and not the other is exactly the asymmetry that rule exists to catch)". That comment cited
§19 (architectural parity is a tenet) as the reason for enumerating two of three architectures.
Milestone 186 gave the footprint job its third target and reworded both comments. The stack-frame
job installed its third target on 2026-10-03 (`4b5dc1c990`), for the depth gate it also runs, and
its frame gate took in x86_64 on 2026-11-05 (`4eed92d39f`).
