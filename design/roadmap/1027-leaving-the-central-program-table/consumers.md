# Leaving the central program table: every consumer, and what it needs instead

[The proposal](../1027-leaving-the-central-program-table.md) holds the end state. This appendix lists
every place outside the table's own module that reads `Program`, `PROGRAM_COUNT`, `Program::ALL`,
`Program::from_id`, `Program::from_name`, `Program::verbs`, `Program::resolver_zone`, a wire id or
a named variant. The search was `grep` over every `.rs` file outside `target/`, for each of those
symbols and for `Program::<Variant>`. A file and a symbol stand in for line numbers (§277 (cite a
heading or a symbol)).

Noted 2026-12-23 (UTC): the search below was `grep` on 2026-11-03, and this audit did not run it
again. Milestone 1094 (`grant_plan`: what an outside maintainer would fix before it leaves) split
`grant_plan` into `program_table`, the planner and `grant_contract`, which is now `moho_abi::grant`.
§339 (a vouched manifest is granted within the spawner's holdings) replaced the grant-line model.
The corrections below name what moved; finding 6 of [the 2026-12-23 documentation
audit](../../audit-reports/2026-12-23-the-worklists-top-six.md) proposes re-deriving this map.

## What each consumer reads, grouped by what it needs

Five needs cover every consumer. The last column says which replacement serves it in the
[end state](end-state.md).

| need | consumers | replacement |
|---|---|---|
| A. a name to a manifest, for planning | `program_table::plan_stage` (`Program::from_name`, then `.manifest()`); `crates/swish/src/words.rs`'s `expansion`; `crates/swish/src/preview.rs` (`caps`), which narrows `e.manifest` by `program.narrowed_by_verb`; `components/src/swish/running.rs`'s `hold_pages` | the manifest the program's own note declares, or `program_table`'s row for a built-in, carried on the `Endowment` |
| B. the names that exist, for resolution and completion | `components/src/swish/prompt.rs` (command completion sweeps `Program::ALL`); `components/src/swish/capabilities.rs`'s `bare`; `crates/system_initializer/src/activation.rs`'s install check (`image`, the §229 (a bare name reaches an installed program) refusal); `crates/timetable/src/plan_text.rs`'s `saw` | the base list's names beside the live installed-programs table |
| C. a wire id to loaded bytes | `crates/system_initializer/src/boot_steps.rs`'s `Spawnable` (`[Option<Elf>; program_table::PROGRAM_COUNT]`, `absent`, `refused`); `spawn_loop.rs`'s request reader (`Program::from_id(spawn_protocol::program_id(w0))`) and `archive_name`; `system_tests/src/user/pipeline_service.rs`'s stand-in spawner | a name sent on the wire, looked up in the archive the progenitor already measured |
| D. a grant tied to one program | `spawn_loop.rs`'s `Wants::of` and the resolver zone (`Program::resolver_zone`); `Program::narrowed_by_verb` at the progenitor (`resolve`); the graphics wiring checks on `Program::GraphicalTerminal` in `running.rs` and `spawn_loop.rs` | the program's own note, with `Manifest::display` in place of the name check; installing or vouching grants the manifest within the spawner's holdings (§339 (a vouched manifest is granted within the spawner's holdings)); nothing keyed by name |
| E. a sweep for build and test checks | `xtask/src/archive.rs` (`check_declared_programs`, the `packaged_only` refusal, `the_declared_programs_agree_with_grant_plan_and_the_boot_list`); `xtask/src/swish_check/script/tests.rs` (every row has a script line); `system_tests/src/user/measured_boot_tests.rs` (every row measures); `crates/swish/src/preview/tests.rs` and `sentences/tests.rs`; `crates/program_table/src/program/tests.rs` (`every_compiled_in_manifest_round_trips`) | a sweep over the `[[bin]]` blocks that carry a note, or over a fixture's own constant |

## Notes on particular consumers

### The progenitor's array

`Spawnable::progs` is `[Option<static_elf::Elf<'static>>; program_table::PROGRAM_COUNT]`, filled by
`measure_spawnable` from `Program::from_id(id).and_then(archive_name)` and `measured(fs, table,
name)`. `archive_name` is `Some(p.name())` and nothing more. So the id indexes a cache of parsed
ELFs, and the archive name is the real key. The replacement needs a lookup by name in the measured
archive, plus the `absent` and `refused` answers it already gives. It does not need an id.

### The endowment's stand-in row

`Endowment` carries `manifest: Manifest` (`crates/grant_plan/src/command.rs`), and `plan_against`
takes that manifest. An image has no `Program` row, so callers that keep a row beside an endowment
use `program_table::IMAGE_ROW`, which is `Program::Uptime`. The doc comment on `IMAGE_ROW` in
`crates/program_table/src/image.rs` still calls it a foot gun: no code may decide anything about an
image from that row. The preview and `hold_pages` read `e.manifest`, which for an image is what
`image_manifest` returned for the file's bytes. Carrying the manifest removed need A's dependence
on the row, with no wire change.

### The verb table and the resolver zone

`Program::verbs` answers `Some(JIG_VERBS)` for `jig` and `None` for every other row.
`Program::resolver_zone` answers the root zone for `jig` and `None` for the rest.
`Program::narrowed_by_verb` wraps `narrow_by_verb` with the program's own table. It runs in the
shell (`hold_pages` and a second call in `running.rs`, and `pipeline.rs`), the preview, and the
progenitor's `resolve`. A note can already carry a verb table, as note type `VERBS`
(`moho_abi::capability_manifest_note::encode_verbs`). But `endowed_image` in
`crates/system_initializer/src/image_request.rs` refuses installed bytes that carry one. Its comment
gives the reason: endowing from the manifest alone would hand every line every verb's grants. So the
verb narrowing has a wire format and no installed-path reader. A zone for an installed program
comes from the note's zones (`moho_abi::capability_manifest_note::zones`), never from the table.

### The shell's words that name a row

`crates/swish/src/sentences.rs`'s outcome renderer matches `Program::LeastAuthorityDemo`,
`Program::MemoryGrantDepleter` and `Program::GraphicalTerminal` to print a sentence for a program
that answers in a register. The fallback is silence, and `every_program_that_answers_in_words_renders_its_answer`
fails for a words program with no arm. With no table, the renderer needs either a generic sentence
for an answer in a register or the sentence carried by the program. A generic "answered N" line is
the smallest change; the two demonstration sentences move to the fixtures' own transcripts.

### The note that copies a row

Ten programs build their note from a row today: `components/src/least_authority_demo.rs` carries
`Program::LeastAuthorityDemo.manifest()`, `jig/src/main.rs` carries `Program::Jig.manifest()` with
the fields its note cannot spell yet cleared, and eight programs in `fixtures/src/` start from a
row. Seven of those borrow `Program::Uptime.manifest()`, and `unreachable_network_witness.rs` its
own. Tests in `crates/program_asks`, `crates/system_initializer/src/activation.rs` and
`xtask/src/base_image/tests.rs` do the same. Each of those becomes a manifest constant in the
program's own source.

### The wire id outside the shell and the progenitor

`crates/timetable/src/plan_text.rs` keeps a plan as a bit mask `1 << p.id()` and compares an
archive's names against it in `saw`. The search found no place that writes that mask to disk or
sends it to another program. If none exists, the mask is a local set and can key on names. The
[unverified appendix](unverified.md) records that this was not traced to every reader.

## What no consumer needs

No consumer needs a closed enum for exhaustiveness except the two the table itself generates:
`Program::manifest`'s arms (`E0004` forces one per row) and `sentences.rs`'s match, which falls back
to a wildcard. No consumer needs the numeric order of ids. No consumer outside the shell and the
progenitor needs the wire id, apart from the timetable's local mask and the two test sweeps.
