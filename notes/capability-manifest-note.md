# The manifest note: what no note can spell, and the verb table

*Name: provisional, minted 2026-10-24 (UTC) by comments/929-crates-15.*

`moho_abi::capability_manifest_note`, in `nifeos/moho_abi`, is the wire format of the note a
program carries to say what authority it asks for. The descriptor layouts are in the module's
documentation; this page holds the reasons behind what the layout leaves out, and the verb table's
design. How a manifest is
granted is in [component-manifest.md](component-manifest.md).

## What no note can spell

`encode` panics on the manifests the layout has no spelling for, and in a constant that panic is a
compile error rather than a note nobody can read. Two are a subtree option that is not one of the declared letters
or is declared without a directory grant, and a memory range whose minimum exceeds its maximum. The
rest are these fields of `moho_abi::grant::Manifest`: `reboot`, `sync`, `installer`, `catalog`,
`index_store`, `activation_directory` and `console_input`. No installed image may ask for those, and `jig` is endowed from
the table.

`reboot` and `sync` have no byte on purpose (milestone 805 (`reboot` at the prompt), DECISIONS §251
(restarting the machine is a kernel object the progenitor hands out)). A note is how installed bytes
ask for authority, and `program_table::image_can_carry` refuses both to every image. A byte for either
would spell a request no reader may grant. Leaving it out keeps the layout's last zero byte for
version 2 and keeps the wire format unamended. The one program that declares them is endowed from
`grant_plan`'s table, which carries no note.

## The verb table, note type 3

`VERBS` (milestone 809, its option V2) carries a list of (verb, grants) pairs,
`moho_abi::grant::VerbGrant`'s bytes. Each entry names one word a line may give after the program's name,
and which of the manifest's progenitor-endowed authorities that line is granted
(`moho_abi::grant::narrow_by_verb`). A word not in the table is granted none of them. It is its own note
rather than a field of `MANIFEST`, because a manifest is one fixed-length value every reader copies,
and a table of words is not. Most programs carry none.

The image's own `jig` is endowed from `grant_plan`'s table, which carries the same list, so nothing
in the image carries this note yet. It is written, with its decoder, so a distribution can declare
one for a program it packages (basalt, at milestone 810 (`ripgrep` is packaged in basalt and
installed with `jig`)). Until a reader honors it, the progenitor refuses installed bytes that carry
it, rather than endow them with every verb's grants at once.

The descriptor is a version word, a count word, and exactly that many records, each the word
zero-padded to `moho_abi::grant::MAXIMUM_VERB_BYTES` bytes, then the grants' bits little-endian, then two zero
bytes. Its length varies, as ruled on #1903 (2026-10-10 UTC). One table still has one
encoding, because the records are sorted ascending by their words' bytes and each verb appears once.

## The interface list, note type 4

`INTERFACES` (milestone 956 (the linked interfaces carry checkable versions), step 2) declares the
interface versions a program links against. It is a note of its own, as the verb table is (ruled
2026-10-31 (UTC)). Its type lives in the leaf crate `crates/interfaces_note`, so a package that
declares what it links does not link the planner. It shares this crate's note header, and a test
here holds the two equal. It is not a descriptor version, so versions 1 to 3 of `MANIFEST`
stay as they are. A program with no list declares nothing.

The descriptor is a version word, a count word and that many records. Each record holds an
interface id (`INTERFACE_ID`, a `u64` that one interface crate owns) and a version `u32`. The ids
ascend and none repeats, so one list has one encoding. A program carries the list with
`carry_interfaces!`, which reads each version from its crate's constant. When the
progenitor spawns the program, it compares the system call ABI entry with the kernel's `VERSION`: the
breaking parts are equal, and the kernel's additions part is at least as large.
