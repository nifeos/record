---
status: DECIDED
raised: 2026-12-29
decided: 2026-12-29
ratified_by: calef
---

# 345. macOS is supported only as the bench host

*(The section number is provisional until the merge queue lands it.)*

Ruled 2026-12-29 (UTC). The rule below governs nife and nifeos/agent_workflow.

## The rule in force

1. nifeos/agent_workflow and the agent fleet target Linux only. No fleet, orchestrator, agent
   session, launchd timer or container runs on the Mac.
2. A lane removes the two macOS CI jobs in nifeos/agent_workflow's `.github/workflows/lint.yml`,
   `opencode-junior-macos` and `orchestrator-macos`. The macOS branches and the
   `rework-report-macos` rehearsal scenario are not supported behavior. Dropping them needs no
   further ruling.
3. Nife keeps macOS only for benchmark runs on the bench host. The kept surface is the bench
   instruments and the code they need on macOS:
   - `script/bench`
   - `xtask/src/bench.rs`, the `--real` and `--smp` paths and `NIFE_ACCEL=hvf`
   - `helpers/qemu-runner-aarch64.sh`, the HVF machine, GIC choice and probe
   - `helpers/heavy-slot.sh` and `helpers/heavy_slot.py`, the slot preamble `script/bench` sources,
     including `ps` on macOS where there is no `/proc`
   - `bench/host/macos_fs.rs` and the host benchmark programs built and run natively on macOS:
     `bench/host/ctx_switch.rs`, `bench/host/ipc_rtt.rs`, `bench/host/mmap.rs`,
     `bench/host/null_system_call.rs`, `bench/host/pipe_throughput.rs` and `bench/host/spawn.rs`
   - the Darwin branch of `script/ci-qemu`, the pinned QEMU build on macOS: Homebrew dependencies,
     the named Homebrew Python, `--disable-cocoa --disable-pvg`
   - the Darwin branch of `script/bootstrap`, the Rust toolchain and targets on macOS

   The bench host builds `bench/host/linux_all.rs` and boots it under QEMU-HVF for the host
   comparison. That file has no Darwin branch.
4. Everything else in nife is Linux only. A Darwin branch outside that surface is not support, and
   a lane may remove it without a ruling. Other HVF paths stay outside the bench surface:
   `script/test --hvf`, the `script/ci-build` HVF leg, `xtask test --hvf` and
   `xtask job-mix --hvf`.
5. The bench host stays a native Mac, run by hand or driven over ssh from a Linux host. Bench does
   not run in a container or a Linux VM on the Mac, because HVF and APFS over the Mac's NVMe are
   not available there. No CI job runs on macOS. A bench run itself tests the bench path, not CI.

## Why

The fleet's guarantees need Linux primitives. The memory limit in `script/heavy` needs a systemd
user manager and exits 69 without one. `script/sandbox` needs rootless podman, user namespaces and
seccomp. `opencode_junior` relies on a subreaper and on process ancestry on Linux. The orchestrator
timer is systemd only. The native macOS host was therefore a degraded runtime, and two macOS CI
jobs protected it.

The bench needs hardware and filesystem paths that a Linux container or VM on the Mac does not
provide. `--real` needs Apple's Hypervisor.framework. `bench/host/macos_fs.rs` needs native APFS
over the Mac's NVMe. Neither exists inside a Linux container or a Linux VM on the Mac. That is why
the Mac stays as a bench host, and why the bench surface is the one macOS support that remains.

## What waits on this

Removal of the macOS CI jobs, branches and rehearsal scenario in nifeos/agent_workflow waits on
this ruling, and so does any cleanup of non-bench Darwin branches in nife. Nothing blocks this
record decision itself.
