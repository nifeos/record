# Prior art

An appendix to [the milestone](../1121-moho-rename-plan.md).

The lane read each entry on 2026-11-21 at the source named, and the `uname` entries on 2026-12-02.

| system | what it renamed or kept | how | source |
|---|---|---|---|
| Rust's WASI target | the triple `wasm32-wasi` became `wasm32-wasip1` | the new name arrived in 1.78, warnings for the old one in 1.81, and the old target stopped shipping in 1.84, so users had two releases with both | the Rust blog's post on its WASI targets, 2024-04-09 |
| Hermit, in rustc | the `hermitkernel` targets left rustc | rust-lang/rust#95299, merged for 1.61: "RustyHermit now maintains custom json targets, which are distributed with the kernel" | the pull request |
| Hermit, on crates.io | the build crate `hermit-sys` became `hermit` | a new crate; `hermit-sys` keeps its last version (0.6.0, 57,659 downloads) and `hermit` is at 0.6 | the crates.io API; the `hermit` README in `hermit-os/hermit-rs` |
| Hermit, in `std` | the ABI crate `hermit-abi` is a dependency of `std` | `library/std/Cargo.toml` takes `hermit-abi` 0.5.3 from crates.io with `rustc-dep-of-std` under `cfg(target_os = "hermit")`, so an upstream `std` port needs its ABI crate published | the pinned nightly-2026-11-20's `rust-src` |
| Hermit, in getrandom | the backend calls `sys_read_entropy` and `sys_secure_rand32` and `64` as `extern "C"` symbols | no crate dependency | getrandom 0.3.4's `src/backends/hermit.rs` |
| Hermit, in LLVM | the OS is `HermitCore` in LLVM and `hermit` in rustc | the two names need not match | LLVM's `Triple.h` on main |
| Redox | the crates.io package is `redox_syscall`, and its library name is `syscall` | `[lib] name = "syscall"` in the manifest of 0.9.5 | the published crate |
| Fuchsia | the short aliases `x86_64-fuchsia` and `aarch64-fuchsia` left rustc for `*-unknown-fuchsia` | rust-lang/rust#130657, merged 2024-09-23 and listed as a compatibility note | the pull request and tracking issue #130661, through a web search |
| macOS | the kernel is XNU, the `uname` system name is `Darwin`, and `target_os` is `macos` | two names, and neither is XNU | `config/version.c.template` and `libkern/libkern/version.h.template` in XNU |

Where nife differs. Each of these renames had users, so each kept the old name for a while: a
warning window, a frozen old crate or an alias. nife has none, and the tree rules out an alias of an
old nife spelling before the first release. So steps 3 to 5 rename in place. The one window with
two names is basalt's, between steps 1 and 6, because two repositories pin each other.
Redox's split between the package and the library name is the shape nife refused: `moho_abi` is
the code name and the package name alike.

An example from the plan: after step 3, `kernel/src/system_call.rs` writes
`moho_abi::SYSTEM_CALL_INVOKE` where it writes `abi::SYSTEM_CALL_INVOKE` today.

## What `uname` says elsewhere

| system | system name | release and version | source |
|---|---|---|---|
| OpenBSD | `OpenBSD` | the release is the kernel's `osrelease`; the version is the kernel configuration and its build number | `lib/libc/gen/uname.c` and `sys/conf/newvers.sh` |
| NetBSD, FreeBSD | their own names | the version is the kernel's whole banner: the system, the release, the build | each one's `uname` source and `newvers.sh` |
| the Hurd | `GNU` | the release is the version most servers give; the version is `name-version` for the kernel, then the Hurd | `proc/host.c` in the Hurd; `sysdeps/mach/hurd/uname.c` in glibc |
| Darwin | `Darwin` | the version reads `Darwin Kernel Version`, the build date, and the XNU build directory | XNU's `config/version.c.template`; `gen/uname.c` in Apple's Libc |
| Fuchsia | `Fuchsia` | both empty | `sdk/lib/fdio/uname.cc` |

- POSIX calls the system name the "name of this implementation of the operating system", and the
  release and version its levels, and leaves the format of each to the implementation. A reader who
  takes "implementation" strictly expects the kernel there. The Hurd and Fuchsia do not.
- Each system above that gives a release asks the running kernel or a server for it. Moho's is the
  program's own number, since the version gate already promises that the kernel serves it.
- CMake takes its platform from `uname -s` and the platform's version from `uname -r`.
- Debian GNU/kFreeBSD put its kernel in the system name, `GNU/kFreeBSD`. It is the counter-example.
- `config.guess` matches machine, system, release and version together. Its version patterns are for
  old systems on old machines, except one: a version that starts with `FTX` matches any system and
  any machine, so no kernel's name may start that way.
- Python's `platform` module branches on the system name.
- Zircon's `zx_system_get_version_string` gives any program the kernel's version, and cannot fail.
- FreeBSD lets a program in capability mode read the system name and the release, and marks its
  version text only readable, so that mode withholds it and `uname` fails there.
- FreeBSD's `uname` takes the release from `UNAME_r` in the environment if that exists, and a jail
  may have its own release, so a release need not be the running kernel's.
