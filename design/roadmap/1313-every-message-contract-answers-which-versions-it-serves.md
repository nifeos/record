---
status: NOT-STARTED
raised: 2026-12-09
promoted_from: every-message-contract-answers-which-versions-it-serves
milestone_dependencies: 956
decision_dependencies: 235
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1313. Every message contract answers which versions it serves

Raised 2026-12-09 (UTC) by the lane `lane/served-versions-query`, to carry out parts (i) and (ii) of the ruling on fork 3 of nifeos/nife#4625. The ruling of that day chose option C. Part (iii), the loader's check of every declared interface, is nifeos/nife#4625's own work. This block lands before the first release, because it reserves an operation in every message contract and moves what a program's `INTERFACES` note means.

Reuse: `InterfaceVersion` and its `is_served_by` rule in `moho_abi::interfaces_note`, each contract's `service_error` refusal of an unknown operation, and the pinned-number and falsification tests every `moho_abi` contract module already has. No new dependency.

Name: provisional. `served_versions`, `ServedVersions`, `NotServed`, `Operation::VERSION_QUERY` and `DeclaredInterface::with_minimum` are the lane's names, and the architect has ratified none of them.

## The goal

A client and a server of one contract iterate apart. Each owner builds and releases on a schedule of its own, and neither waits for the other.

An example. `top` 1.1 shows a field the process service added in 2.4. `top` works without that field on any 2.x, so it declares a minimum of 2.1, not the 2.4 it built against. At connect time it asks the service which versions it serves. A service at 2.6 serves it. A service that broke to 3.0 serves the set {3.0, 2.4} for one release, so `top` keeps running at 2.4 while its owner moves it to 3.0. A service at 3.0 alone refuses it, and the refusal names both sides.

## The two parts

**(i) Every message contract with a reply reserves operation 0 for the version query.** A one-way contract is exempt (ruled 2026-12-09): it has no reply to carry the answer, so `byte_sink` keeps `BYTES` at 0, and a program declares a sink's version where its parent starts it. The request is operation 0 with every other bit zero. The server answers in the word that carries a result. `moho_abi::served_versions::ServedVersions::word` packs it:

| bits | holds |
|---|---|
| 31:0 | the current version, never zero |
| 63:32 | the newest version of the previous generation, or zero |

Each half is an `InterfaceVersion` word. Each breaking part stays below `0x8000`, so bit 63 is clear and the answer never reads as a `service_error` refusal. A server serves its current version and the previous breaking generation for one release, never more. A server that predates the query refuses it as an unknown operation, and a client reads that refusal as a server too old to say. `ServedVersions::serving` takes the client's minimum and returns the served version of the same generation whose additions part is at least the minimum's, or `NotServed`, which names the minimum and the set.

**(ii) A program's `INTERFACES` note records the minimum version it needs.** It no longer records the version the program built against. The default stays the built-against version: a struct literal `DeclaredInterface { id, version: VERSION }` declares it, as every program does today. `DeclaredInterface::with_minimum(id, built, minimum)` lowers the minimum inside the build's generation, and a minimum of another generation or newer than the build is a compile error in a constant. The default stays the built-against version because a lower minimum is a claim that only the program's owner can check: the program must run without every addition after it. A tool that guessed a lower default would be wrong silently for any program that uses a late addition.

## The steps

1. `moho_abi` gains `served_versions` and `DeclaredInterface::with_minimum`, and every message contract with a reply reserves operation 0: `block` (to 2.0), `file_system` (to 3.0), `terminal`, `entropy` and `socket` (each to 2.0), and `universal_serial_bus_transfer` (to 1.1). Each module's own rule says whether a new operation is a break or an addition, and each version follows its rule. A zeroed request word now reads as the query, where each contract refused it before. The query changes nothing on the server, so that is safe. Proves: each contract's tests decode the query, refuse it with a stray bit, and pin the new version; the Kani harnesses and their falsification records pass. The work is nifeos/moho_abi#49.
2. nife pins that commit and each server that nife builds answers the query: the entropy services, the domain name resolver (whose contract reserves 0 the same way) and the clock and reset devices. `helpers/interface_declarations_check.py` accepts `with_minimum`. Proves: each server's tests send operation 0 and read back its `ServedVersions` word; the declarations check passes on a program that lowers a minimum.
3. The servers still in flight answer the query when they land. They are the block and file servers behind nifeos/nife#4563, the terminal behind nifeos/nife#4576, the network stack's socket server when it moves to `moho_abi::socket`, and the USB host server behind nifeos/nife#4607. Proves: each of those pull requests carries a test of operation 0.
4. A client asks before its first request. The runtime grows one helper that sends operation 0, reads the reply with `ServedVersions::from_word`, and refuses with `NotServed` when the set does not serve the declared minimum. Proves: a client test against a dual-serving server binds at the previous generation, and against a single-generation server of the next generation it refuses, naming both sides.

## Prior art

FreeBSD's kernel modules carry a version and a range. `MODULE_VERSION(name, version)` states the version a module provides. `MODULE_DEPEND(name, dependency, minimum, preferred, maximum)` states what a module needs. The kernel linker resolves a dependency only to a loaded module whose version lies in the range, and it picks the preferred version when the kernel holds it. The kernel can hold two versions of one module side by side. Where this design differs: a client states only a minimum, because the breaking part already bounds it from above. And the check happens per connection at run time, not once at link time, since an owner can replace a server while its clients run.

ELF symbol versioning, as glibc uses it, serves old and new behavior side by side. A library exports `memcpy@GLIBC_2.2.5` and the default `memcpy@@GLIBC_2.14`. A program linked before 2.14 keeps binding to the old one, and its `.gnu.version_r` section lists the version names it needs. The dynamic loader refuses to start a program whose library lacks one of them, naming the missing version. That list is already a set of minimums, one per symbol, and not the library version the program saw at build time. Where this design differs: glibc keeps an old symbol version forever, and nife keeps one previous generation for one release, so a server never carries more than two code paths. And glibc versions each symbol, where nife versions a whole contract, so a contract's version moves when any operation moves.

Mach's MIG generates a server dispatch routine that answers an unknown message id with `MIG_BAD_ID`. A client of a newer interface learns only that the server did not understand, after it sent the real request. MIG has no query: an interface breaks by moving to a new range of message ids. Where this design differs: the query is the one operation every server answers, so a client learns what a server serves before it sends anything it depends on. A server that predates the query still answers it with the same refusal MIG gives, so an old server is never mistaken for a new one.

## Open questions

- When a server serves two generations, how a client chooses one is each contract's business. The query carries no argument. The first contract that serves two generations defines its choice.
- Interfaces in `moho_abi` without an `INTERFACE_ID` and a reply, the shared pages among them, take no query: a page has no operation. A page's version stays single, as step 2 of milestone 1000 (message contracts carry bind-time version checks) says.

## Index row

Every message contract with a reply reserves operation 0 to answer which versions it serves: the current one, and for one release the generation before. A program's `INTERFACES` note records the minimum version it needs. A client and a server then iterate apart. Lands before the first release.
