# The INTERFACES note, explained

*Name: provisional, minted 2026-11-01 (UTC) by lane/the-interfaces-note-explained.*

A one-page account, for a reader who has not followed milestone 956 (the linked interfaces carry
checkable versions), of what the `INTERFACES` note is and what the `interfaces_note` crate does. The
plan, the id table and the rulings are in
[the milestone's block](../design/roadmap/0956-the-linked-interfaces-carry-checkable-versions.md);
the byte layout is in the crate's module documentation. This page states what that code does.

## What it is for

A program links shared crates that define formats another, separately released part
reads at run time: the system call numbers (`moho_abi`), the clock page (`moho_abi::clock`), the
sink framing
(`moho_abi::byte_sink`), the entropy request (`moho_abi::entropy`) and so on. Once a package leaves
this repository, a program and the system
that runs it may come from different commits. The note is how a program says, inside its own
bytes, the minimum version of each such format it needs, so the other side can check.

## What a program writes

One line at module scope in the program's root, the macro `interfaces_note::carry_interfaces!`,
given a list of `interfaces_note::DeclaredInterface { id, version }` with each id read from the
interface
module's `INTERFACE_ID` and each version from that module's version constant. That version is the
minimum the program needs, and the built-against version is the default. A program that runs
without a later addition lowers it with `DeclaredInterface::with_minimum(id, built, minimum)`, which
refuses a minimum of another generation or one newer than the build. The macro places one
static, `CARRIED_INTERFACES_NOTE` (an `InterfacesNote`), in the section `.note.nife.manifest`, which
the link script
(`crates/user_mode_runtime/link.ld`) gathers into the output section `.note.nife` and its
`PT_NOTE` segment, beside any manifest note the program carries. A `const fn` computes the
note, so a list whose ids do not strictly ascend, or that holds more than 64 entries, is a compile
error.

The code is [`moho_abi::interfaces_note`](https://github.com/nifeos/moho_abi/blob/main/src/interfaces_note.rs). The bytes, all little-endian words:

| bytes | what |
|---|---|
| 0 to 3 | name size, 5 (`nife` and its NUL) |
| 4 to 7 | descriptor size, `8 + 12 * count` |
| 8 to 11 | note type, `INTERFACES` = 4 |
| 12 to 19 | `nife`, then NUL padding to 8 bytes |
| 20 to 23 | descriptor version, `INTERFACES_VERSION` = 2 |
| 24 to 27 | count |
| then | `count` records of 12 bytes: the id (`u64`), then the version (`u32`) |

The header is the one every nife manifest note has: owner `nife`, with a type per kind of note
(`MANIFEST` 1, `SUBTREE_GRANTS` 2, `VERBS` 3, `INTERFACES` 4). The encoder writes descriptor version
2; the reader also accepts version 1, which differs only in how
a record's version is compared (see below). `decode_interfaces` refuses any other descriptor
version, a count over 64, a length the count does not predict, and ids that do not strictly ascend,
so one list has exactly one encoding. Kani harnesses in the crate state that a decoded list
encodes back to its bytes, that an encoded list decodes back to itself, and the rule for when a
version is served.

## The id table

Every interface owns a number for good. The one table is the "Interface ids" section of the
milestone's block: `moho_abi` is 1, `machine_statistics_contract` 4, `capability_manifest_note` 7,
`current_cpu_contract` 10, and so on to `user_mode_runtime` at 20, `interfaces_note` at 21 and
`boot_information_contract` at 26. Several rows name a module of `moho_abi`, which absorbed the
contract crates it folded: `moho_abi::block_roster` is 5, `moho_abi::byte_sink` 6, `moho_abi::clock` 8,
`moho_abi::counter_frequency` 9, `moho_abi::entropy` 12, `moho_abi::environment` 13 and
`moho_abi::program_argument` 18. Two numbers stay retired: 2 (it named
`address_space_layout`) and 3 (it named `byte_glob`). An interface is the module that holds
`INTERFACE_ID`, so `file_system_contract` holds two, `block` at 14 and `file_system` at 15, and
`moho_abi` holds one at its root and one per folded module that holds an id. A new interface takes
the next unused
number by adding a row there, and a number is never reused.

## What a version bump means

A format change is a new version under the same id, never a new id. A version is one word of two
halves: the breaking part in bits 31 to 16 and the additions part in bits 15 to 0
(`InterfaceVersion` in `interfaces_note`). `moho_abi` and its `program_argument` module stand at 2.0.
The other `moho_abi` modules that hold an id stand at 1.0 (`0x0001_0000`).
`current_cpu_contract`, `socket_contract` and `user_mode_runtime` still carry the
plain number 1, which reads as 0.1.

A host serves a declared version when the breaking parts are equal and the declared additions part
is at most its own. A program built against an older additions part keeps running. A different
breaking part refuses. A descriptor version 1 note compares by equality instead.

Only the system call ABI gets compared at load. For every other interface, a bump changes the
recorded bytes and nothing refuses on it. A message contract's server answers operation 0 with the
versions it serves, its current one and for one release the generation before, as
[every message contract answers which versions it serves](../design/roadmap/proposals/every-message-contract-answers-which-versions-it-serves.md)
says. A check at bind time on top of that answer is
[the message contracts carry bind-time version checks](../design/roadmap/1000-message-contracts-carry-bind-time-version-checks.md).

## What the loader checks, and where

The kernel does not read this note; nothing under `kernel/` names it. The progenitor does, in
`crates/system_initializer/src/image_request.rs`, function `serves_declared_abi`. `endowed_image` in
the same file calls it after decoding the manifest note. It finds the note by owner `nife` and
type 4, and judges it against the kernel's version word (start word 3), not against the progenitor's
own copy of `moho_abi`.

- No note, or a note with no entry for id 1: nothing says which system calls the bytes expect. The
  reply is `spawn_protocol::SPAWN_INTERFACE_UNDECLARED`, which carries the kernel's version. The
  shell prints `refused: declares no interface; this kernel serves <served>`.
- A note that does not decode: the reply is `spawn_protocol::SPAWN_REFUSED_BY_MANIFEST`
  (`u64::MAX - 3`), and the shell prints `refused: the progenitor read those bytes' own manifest, and
  it does not allow this line`.
- A note that decodes: the progenitor calls `check_served(moho_abi::INTERFACE_ID, kernel_version)`.
  An entry the kernel does not serve gets `SPAWN_INTERFACE_NOT_SERVED`, whose reply words carry the
  declared and the served version. The shell prints `refused: built for interface <declared>, this
  kernel serves <served>`, each as `breaking.additions`.

The progenitor compares only the ABI entry.

This runs only on the image path, when the shell sends a program's bytes from a file
(`Wiring::image`). A program the progenitor starts from the archive built with the kernel is not
checked; the milestone's BUGS section records that.

## Why a leaf crate

`capability_manifest_note`, which holds the other note types, depends on `moho_abi` (whose
`grant` module holds the manifest type) and on `domain_name_resolution_contract`. Carrying the list
through it would link `domain_name_resolution_contract` into every program. The check would then make
the program declare that interface and `moho_abi::grant`, though it uses neither; `disk_surveyor` and
`disk_partitioner` declare neither today.
`interfaces_note` depends on nothing. It repeats the owner string `nife` rather than import it, and a test in
`capability_manifest_note` (`the_interfaces_note_shares_the_manifest_notes_header`) holds the two
headers equal.

## What keeps a list honest

`script/lint` runs `helpers/interface_declarations_check.py` and its selftest. The check reads each
program of `process-tools`, `core-tools` and `disk-tools`, and each other program a spawn can
receive as bytes, and works out the crates it links from
its source and `cargo metadata`. It fails when a list misses an interface the program links or
names one it does not. For a crate such as `moho_abi`, which holds an interface at its root and one
per folded module, a program declares the root and each module that its own source, or the source
of another crate it links, names. It fails when an entry reads its version from a module other than its
id's, when an `INTERFACE_ID` disagrees with the table, and when the check finds a linked crate in
none of its tables. It reads source text, not the linked bytes.

The note lists itself. `interfaces_note` is an interface like the others, id 21 at
`INTERFACES_VERSION` 2, and every program links it to carry the note, so the check makes every
list end with that record. The check's table of formats still owed an id is empty.

## Which programs carry it

All fifteen programs of the first cut: `date`, `disk_partitioner`, `disk_surveyor`, `free`,
`pgrep`, `pmap`, `printenv`, `ps`, `rm`, `slabtop`, `top`, `uptime`, `uuid`, `vmstat` and `wc`.
They are the `programs` of `packages/process-tools.package.toml`, `packages/core-tools.package.toml`
and `packages/disk-tools.package.toml`, and each source is `components/src/<program>.rs`. The
fixtures that run as bytes,
`jig`, the standard-library exercisers and `least_authority_demo` carry the note too, and are not
part of the cut.

## A worked example: `uptime`

`components/src/uptime.rs` declares nine interfaces:

- `moho_abi` (1) at 2.0.
- `moho_abi::byte_sink` (6) and `moho_abi::clock` (8) at 1.0.
- `moho_abi::counter_frequency` (9) and `moho_abi::entropy` (12) at 1.0.
- `current_cpu_contract` (10), `socket_contract` (19) and `user_mode_runtime` (20) at the plain
  number 1.
- `interfaces_note` (21) at 2.

It carries no manifest note of its own, so this is the only note in its `.note.nife` section: 136
bytes, the 20-byte header and owner, then a descriptor of `8 + 9 * 12` = 116 bytes. The section
begins

```text
05000000 74000000 04000000 6e696665 00000000   name size 5, descriptor 0x74, type 4, "nife"
02000000 09000000                              descriptor version 2, count 9
01000000 00000000 00000200                     id 1 (moho_abi), version 0x00020000
06000000 00000000 00000100                     id 6 (byte_sink), version 0x00010000
```

and the seven records after run 8, 9, 10, 12, 19 (`0x13`), 20 (`0x14`) and 21 (`0x15`), with the
versions above.
Sent to the progenitor as a file, those bytes pass while the kernel serves breaking part 2 of
`moho_abi` at an additions part of 0 or more. A kernel serving any other breaking part makes the
progenitor answer
`SPAWN_INTERFACE_NOT_SERVED`.

## Not verified here

- The Kani harnesses were not run for this page; the `interfaces_note` repository's proofs workflow runs them.
- The `uptime` bytes above come from the source, not from a dump: no program built from the
  current source was at hand. The source is nife at `nifeos/nife@572ccbe`, with
  `moho_abi` and `interfaces_note` at the revisions that commit pins.
- This page reads the refusal from the code and its host tests (`image_request.rs`'s tests
  module); it did not observe one on a booted system.
