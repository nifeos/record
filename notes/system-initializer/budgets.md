# The system initializer's page budgets

An appendix of [the system initializer note](../system-initializer.md). Every budget below is a
constant in `crates/system_initializer/src/layout.rs` or `children.rs`, and each was counted or
measured rather than chosen. A spawner states the budget it hands, even where the kernel's test
wiring states the same number. No crate could carry a number that both the kernel and a user-mode
spawner read.

## Stacks

`CHILD_STACK_PAGES` is twelve. Eight faulted twenty-four bytes below the lowest page once `2>` put a
second `FileOut`, each with a 256-byte staging buffer held by value, on the shell's `run_pipeline`
frame. Twelve leaves four pages of headroom, because each smaller raise bought exactly enough and
the next change found the wall again. The cost is 48 KiB of address space per child.

`SHELL_STACK_PAGES` is twenty-eight, for the shell alone. A file's name may be 252 bytes (milestone
946), an `Endowment` holds four file grants, and a debug build keeps a copy of one in a frame for
every argument and return that carries it. A directory path packs up to 512 bytes
(`grant_plan::navigation::MAXIMUM_PATH_BYTES`), which grew each `Endowment` by 1920 bytes.
Twenty-one, the earlier measure of seventeen plus four pages of headroom, then faults on the boot's
first pipeline; twenty-eight adds the growth of a pipeline's four planned endowments and the debug
copies kept of them. The planner (`grant_plan`) is compiled optimized even in a debug build, which took 14 KiB off
its largest frame. The progenitor builds the shell from its own pages, once a boot, so the pages are
not a job's. The kernel's `pipeline_service::SHELL_EXTRA_STACK` must stay level with it: a test
wiring with less headroom finds faults the boot does not have.

`CARETAKER_STACK_PAGES` is four. The caretaker has no allocator and no recursion, and its one
large frame is a sixteen-entry handle table and, in `fs_nameset_caretaker`, its name set and the
two `grant::MAXIMUM_NAME_BYTES` name buffers a rename compares.

`NET_STACK_STACK_PAGES` and `RESOLVER_STACK_PAGES` are nine: the kernel harness's eight extra pages
and the one every process gets, since `build_child` counts the whole stack. The resolver's debug
build faulted below three on its first resolve (2026-10-06 UTC).

## Job regions

`JOB_REGION_PAGES` is sixty. It holds one spawned program's image, its stack, a thread control
block, an address-space root, the intermediate tables for the windows a child touches, and the
mapping records of §13 (capability revocation and untyped reclamation). Under the address-space map
a child's image and stack sit in the second gigabyte and its pair pages in the first. So a child
with any window mapped walks two gigabyte-level tables. On `x86_64` every child also pays three
tables for its timebase page. `top`'s debug image is nineteen pages and its row buffer in `.bss` is
twelve more (`ps::MAXIMUM_ROWS` rows of 48 bytes), as it is for `ps` and `pgrep`. At forty-eight
neither leg of `script/swish-check` could build `top`, and at sixty both legs pass every line.

`DIR_JOB_REGION_PAGES` is ninety-eight: the program, the caretaker that carries its grant, and the
two endpoints between them. The caretaker is a second address space with its own tables and stack,
and each of the two spaces pays one more gigabyte-level table. A region too small fails inside
`build_child`, which the prompt reports as "could not spawn" with no way to tell it from an empty
pool.

`SHELL_BUDGET_PAGES` is 1,896: 128 pages for `--mem` grants, pipes and the shell's own windows,
1,024 staging pages for the frames of a program it runs, and `program_table::JOB_POOL_PAGES` at
744 pages.
It is the floor of the console session's arena, which `split_shell_budget` makes half of what is
free after the boot servers and the kept pools, never less. The arena's first carve is the shell's
own 32-page region (`SHELL_OWN_REGION_PAGES`); the shell holds no budget. A held job's region
comes from the spawn service, which splits it from the arena. A non-held job, a pipeline stage or
a file-granted job, draws from the 744-page job pool instead.

`JOBS_BUDGET_PAGES` is six job regions and one `std` region (`program_table::STD_REGION_PAGES`). It is
small on purpose. `script/swish-check` runs more jobs through it than it could hold without the
regions coming back, so the gate proves that a bounded budget is enough. Widening it silently
retires that gate. The `std` region is there so a `std` job does not need every native job before
it to be reclaimed first.

`GRAPHICAL_TERMINAL_SESSION_PAGES` is 648, out of the job pool once for the life of a session. It
is 464 measured pages, `DIRECT_DRIVERS_PAGES` at 24 for the drivers' direct transports, and
`line_editor_component::supervisor::BUDGET_PAGES`, which is 160 (two instances of `INSTANCE_PAGES`,
72 each, and 16 more). The session's `terminal_supervisor` takes that supervisor budget whole, so
the term sits beside the 464 rather than inside it: a larger line editor instance grows the session
with it, and a const assert pins the sum at 648. While one session runs, the 96 pages left of the
744-page pool hold one native job, and the pool refuses a directory job, a `std` job or a second
session.

Counting the constants (four program-shaped children, the discipline and its blob, two map budgets,
nine endpoints and pages) gave 457, which was too low, so the 464 comes from measurement. Under
`script/swish-check`'s graphical launch with a keyboard, the whole session needs 585 to 592 pages on
aarch64 and at most 576 on riscv64. On aarch64, 584 fails with the progenitor out of memory and 592
passes. Both figures have the drivers' direct transports in their images. The session reserves about
five percent above the larger figure. A driver image that grows spends it: CI's aarch64 launch could
not spawn at 592 once the display driver carried its direct transport (run 46825180581). `x86_64`
has no graphical leg, so its need is unmeasured and ungated, and that leg's arrival must bisect
again.

## The progenitor's own budgets

`PROGENITOR_RESERVED_PAGES` is 128. It pays for the page tables reaching the loader's scratch
window, which are the progenitor's own mappings and must never come out of a child's region. Tearing
that region down would free tables under a window the progenitor never unmaps. The loader's cursor
wraps inside `supervision_contract::SCRATCH_WINDOW`, so those tables cost at most
`SCRATCH_TABLE_PAGES` however long the machine runs, and an assertion holds that half spoken for.
The other half builds `job_undertaker` (its image, twelve stack pages, tables, address space and
thread) and the tables under `ACTIVATION_FS_VA` and `IMAGE_STAGING_VA`.

`IMAGE_POOL_PAGES` holds the largest image twice, with a `std` program's heap beside it. One copy is
the child's pages, and the other is the progenitor's own, which §219 (how the shell names an
installed program to the spawner) has it hash. It is apart from the job pool so that the job
pool's gate keeps its meaning. Named programs never carve from it, and an image never carves from
the job pool.

The image is held three times while a child is built: the shell's frames, the progenitor's copy,
and the child's pages. Hashing each byte as the loader copies it into the child would drop the
copy and halve the pool. That needs building the child from the caller's still-mapped frames and a
loader that hashes as it fills, which is more work than the copy.

Everything the job pool and the image pool can have built at once must fit in half of the scratch
window. Every page the progenitor builds for a job stays mapped there until the job's region is
destroyed. The other half is left for the boot servers' pages, which are never given back. Those
were not measured; the whole archive is under 2,400 pages of file, so half is generous. A pool grown
past it fails the build rather than a spawn.

## The login stack

`LOGIN_CONSTRUCTION_PAGES` is 768 plus one durable session's budget. The 768 covers `login`'s
one-time costs (128 and 32 pages) and a handful of sessions at 64 and 64 pages each that never log
out. `login` splits the durable budget at start-up whenever it is handed the timetable programs,
before it serves anyone, so it is derived from `login_contract::durable::BUDGET_PAGES`.
`CRED_BUDGET_PAGES` and `CRED_STACK_PAGES` match `kernel::user::credential_service`, where they were
sized from `credentialer`'s Argon2id cost.

## The region check

`script/region-check` (`cargo xtask region-check`, in `xtask/src/region_check.rs`; both names
provisional) fails when a spawnable program outgrows its region, before a QEMU suite reports
"could not spawn". It builds every `program_table::Program` in debug for one architecture and reads
each ELF's loaded pages: the union of the `PT_LOAD` segments' memory sizes, so `.bss` counts. It
adds the fixed costs and compares the sum with `program_table::job_region_pages`, which is
`JOB_REGION_PAGES`, or `DIRECTORY_JOB_REGION_PAGES` behind a directory grant. Four pages of margin stay free. A failure names the program, its image pages, its need and the region. A
`std` program has its own region and needs no check.

The fixed costs reuse the budgets above. The check reads `CHILD_STACK_PAGES` and
`CARETAKER_STACK_PAGES` from `crates/system_initializer/src/layout.rs`, and the regions from
`grant_plan`. The check owns two provisional numbers: eight pages for one address space's tables,
thread control block, root and mapping records, and the four-page margin. The eight is a low
reading of the `top` measurement: 31 image pages pass at sixty and the build fails at forty-eight,
so an address space costs between 18 and 29 pages beyond its image, stack included. A
directory-granted job counts its caretaker the same way, as a second address space with its own
stack and image.

The first step of the three `swish-check` rows in `script/ci-build` runs it, since those rows build
the same programs. When the check passes and a QEMU suite still cannot spawn, the fixed costs are
too low: raise `TABLES_AND_RECORDS` and put the measurement beside it.
