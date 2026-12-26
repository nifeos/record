# The kernel test harness: watchdogs, the frame ledger, skips, filters and repeats

*Name: provisional, minted 2026-10-23 (UTC) by comments/929-kernel-system-call-selftest.*

`kernel/src/testing.rs` is the runner every `#[test_case]` in the kernel and in `system_tests` runs
under. `cargo test` builds the kernel with `cfg(test)`, the runner in `.cargo/config.toml` boots it
under QEMU, and the kernel reports pass or fail by asking QEMU to exit with a status through
semihosting. A panic anywhere lands in the panic handler, which exits with a failure, so the first
failing assertion ends the run. This note carries the design the file's doc comments link to.
`kernel/src/preemption_window_tests.rs` is covered at the end.

## The hang watchdog: two mechanisms for two ways a test never finishes

Both run off the boot core's timer interrupt, so they cost a few atomic loads per tick and do not
perturb the scheduling they watch. Either one firing fails the run with a thread dump.

1. The no-progress heartbeat, for a lost wakeup. `note_progress` counts every observable kernel
   step: a completed rendezvous or device-interrupt wake (`sched::wake`, `wake_load_aware`) and every
   line of console output, which covers each test's `ok`. A core running a real, non-idle thread
   also counts, so a CPU-bound userspace poll with no wake and no output is progress. Sixty seconds
   with none of that fails the run: every thread blocked, every core idle.
2. The per-test ceiling, for a livelock. A loop that keeps doing IPC resets the heartbeat on every
   rendezvous. `Testable::run` stamps a budget per test and every core's tick count at its start,
   and `test_times::limit_passed` fails the run on either of two limits, even while progress is
   being made (nifeos/nife@f42592717c6b):
   - The tick budget: every online core has taken the budget's seconds of timer ticks, as
     `EveryCoreTickBudget` counts them (below). A host that deschedules the guest delivers fewer
     ticks, so the budget stretches on a loaded host and a slow but correct test does not trip it.
     Its line is `WATCHDOG: test passed its tick budget`, and it says the work was still making
     progress.
   - The wall-clock backstop: `test_times::BACKSTOP_FACTOR` (4) times the budget on the guest
     clock, for a core that takes no ticks at all. Its line is `WATCHDOG: test passed its
     wall-clock backstop`, and it names the slowest core and how few of the budget's ticks it took.

What each can and cannot see:

- The heartbeat catches a total stall fast, wherever it happens, before any test starts included.
  It is blind to any loop that keeps doing IPC.
- The ceiling catches any test that does not end, livelock included, however busy it looks. It
  cannot fire faster than the budget's ticks, so it is a backstop rather than a diagnostic.
- Neither can tell a livelock from slow but correct work while it runs. Only the budget separates
  them, and a budget is a person's declaration of expected cost.
- The heartbeat credits work by any thread, leftovers from earlier tests included, so a test whose
  server died can look busy. The kernel cannot attribute a thread to a test. Read the dump's
  address-space roots, not its program counters, to tell a leftover spinner from the process under
  test.
- A ceiling failure reports the limit, not the cost. "9,001 ticks" against a 90 s budget says
  nothing about how long the work would take.
- Both depend on the boot core's timer interrupt. The backstop for losing it is `xtask`'s host
  watchdog (`time_record::HOST_GRACE_SECONDS`, notes/scheduler.md), which kills QEMU at the test's
  wall-clock backstop (`test_times::backstop_seconds_for`) plus a grace, 420 s by default. The
  ceiling still fires first, and its dump says more.

The per-test budgets live in `crates/test_times`, because `xtask`'s host watchdog reads the same
numbers. The livelock probe (feature `watchdog_probe`) proves the tick budget: on riscv64 it
fails at 9,001 ticks against its 90 s budget. It has the shape of the
RedoxFS repeat-write livelock, which spun in an allocator commit while still serving block IPC. That
turned a loud 60-second trip into a silent hang at about 400% CPU.

## Skips

A test whose fixture is absent on this machine calls `skip!(reason)`. That is a third outcome
beside pass (return) and fail (panic), and milestone 145 (a test that needs hardware the boot
doesn't have can say so) added it when the suite first ran on the VisionFive 2. About thirty tests
correctly expected a device only `xtask`'s QEMU runners attach. `skip!` is a macro because only a
macro's `return` leaves the calling test; called from a nested helper, it returns from the helper.
The reason should name the missing thing, because it is the only record of why the test did not
run. The final line counts skips apart from passes, and nothing yet compares that count across runs.

A test that prints "skip" and then returns without a reason fails the run. Milestone 214 (a test
that prints "skipping" and returns is counted as passed) found eighty-odd tests printing and
returning, which every count read as a pass. The console checks each fragment printed while a
test runs, so the check fires on what was printed rather than on the source. It costs one
`str::contains` per fragment, in test builds only. A test that prints "skip" for another reason and
passes is a false positive, and the tree has none. A test that returns early having printed nothing
is invisible to it.

## Filtering and repeating

`NIFE_TEST_FILTER`, baked in by `kernel/build.rs`, selects tests whose full path contains it. It is
a compile-time constant because that is the one channel identical on all three architectures: two
boot with a device tree this kernel does not parse, and the third through PVH with none. A filter
change costs about 2.3 s of relink against about 53 s of aarch64 suite. A filter that selects
nothing fails the run, unless `xtask` is counting selections across several images in one leg.

A filtered run is not the suite. The frame ledger's ceiling, the thread peak and the stack
high-water are whole-suite numbers. A filtered run can still fail the stack high-water where the
suite passes, because work the suite did early, such as wiring the FS service, runs under the
selected test's frames ([nifeos/nife#5414](https://github.com/nifeos/nife/pull/5414)). And a test that passes only
because an earlier one wired a service will fail alone, which is a true finding about the test.

`NIFE_TEST_REPEAT` repeats the filtered tests in one boot. It exists for a failure that shows once
in many boots on a bench where each boot costs a trip with a USB stick (milestone 321 (a corpse that
did not park, on four real cores)). The first failing iteration ends the boot, because continuing
would need the kernel to survive a failed invariant, and a second failure could be the first one's
wreckage. A repeat is refused without a filter, because the whole suite keeps services for the
boot. The baseline is the second iteration, since a first run may wire a service the boot keeps.
From there the runner projects the average loss over the iterations left, and refuses the run
before it would fail by running out, which would read exactly like the rare failure being counted.

## The frame ledger

A boot has one pool of physical frames, and no test accounts for what it took. That is how the
aarch64 suite once failed in whichever test spawned last, one run in three, with the wrong code
blamed three milestones running (notes/frames.md). The ledger keeps two numbers per test, because
only the second fails a boot: frames never given back, and the longest run still free. A suite can
hold 137 free frames with no run of 128.

- Each reading closes the previous test's account and opens the next, so the charges partition the
  run and every frame lost lands on exactly one test.
- `SUITE_PAGE_FRAME_BUDGET` caps what the suite may keep. [frame-budget.md](frame-budget.md) prices
  what is kept on purpose and holds the conventions and history of the number.
- `SUITE_MINIMUM_FREE_RUN` is the floor on the longest free run at the end, because loading a
  program takes a contiguous run. `redoxfs_server` and `net_stack` are the largest programs the boot
  loads, a few hundred pages each with their page tables.
- The thread, region and rendezvous peaks and the frame low-water print beside the ledger. They
  report and do not gate: what fills those tables is mostly services kept on purpose, so a rising
  peak is usually a boot doing more. The region and rendezvous peaks and the low-water each name the
  test during which the mark moved, where to start reading. The region table once reached 252 of 256 in `timetable_tests`, from a leak many tests
  earlier. On 2026-09-26 no allocation was refused on any architecture, so a run that prints the
  refusal line has met the ceiling somewhere.

`RegionRun` names a root region's frames while it is alive. A frame-return test then asserts that
those frames came back, rather than bracket `memory::free_page_frames()` and claim that nothing
else in the machine allocated in the window. Two such brackets were proved wrong on CI (pull
requests #1101 and #1120, notes/load-sensitive-assertions.md).

## Waiting on ticks: `TickBudget`

A wall-clock deadline keeps running whether the guest executes or not, so on a contended host it
shrinks in the only currency a test cares about. A descheduled emulator misses deadlines, so fewer
ticks arrive over the same stretch, and a tick budget stretches under exactly those conditions.
`sched::tests::within_ticks` must not yield, since it waits for a preemption, and
`smp::tests::a_migrated_kernel_thread_keeps_its_hart_pointer` must, so the two share only the
arithmetic. Ticks are per core, so a change of core re-anchors the budget. A thread that migrates
repeatedly could stretch it without bound, which is why the per-test ceiling is the last line.

A wait on work another core holds needs `EveryCoreTickBudget`, which runs out only once every
online core has taken its ticks. The host can stop one vCPU while the waiter's keeps ticking, and a
budget of the waiter's ticks then fails over a stall the guest never caused. A core that takes no
ticks at all, stopped by the host or wedged with interrupts masked, holds the budget open until a
backstop on the counter. `wait_on_every_core` gives two seconds of ticks on every core and a 20 s
backstop. A seeded fuzz driver chooses among it, `Stage::wait_on` and the two waits below by what
the wait is on. On a dedicated x86_64
virtual machine under KVM, each of four guests running side by side stalled once for 1.45 s of the counter on
2026-10-31 (UTC). Every stall ended without a fault, so two seconds of the counter alone is no
margin. The `BUGS` of milestone 752 (a seeded system call driver with a shadow model) has the false reds
such stalls caused.

A held-open budget is not enough on its own. A busy host can keep delivering ticks at about 100 Hz
while the guest makes no progress for two to four seconds, so a tick budget can run out on an actor
that is runnable. `Stage::wait_on` (`nifeos/nife@f4778fe2e`) tells the two cases apart by the
actor's state. An actor still `Blocked`, a lost wake, fails at the two-second tick budget. A `Ready`
or `Running` actor waits on to the 20 s backstop. The expiry message names the actor's state. The
system call fuzzer uses it to wait on an actor that finishes or parks, and on one that should wake.

Two more waits fit the cases the two above do not:

- A wait on what one thread does uses `wait_on_thread`, a `ThreadTickBudget` of two seconds of that
  thread's own ticks with the same 20 s backstop on the counter. A host pause that stops the whole
  guest stops that thread's ticks with the rest, so the pause cannot end the wait. A budget on every
  core can run out over the pause, since the counter and the other cores' ticks go on when the
  guest resumes. A thread that runs and never finishes fails after its two seconds. A thread
  blocked for good takes no ticks and fails at the backstop. The confined fuzzer's step, setup
  and exit waits use it, as do the system call fuzzer's end-of-run waits for each actor to exit and
  for its thread to leave the scheduler.
- A wait tied to no one thread uses `wait_on_progress`, such as the reclaim of a fuzz region that no
  actor lives in, which either succeeds or fails for good. It gives up no sooner than two seconds of
  ticks on every core, as `wait_on_every_core` does, and past that only once no thread but the
  waiter and the idle threads is `Ready`, `Running` or `Finished`. While another thread can still
  move, it runs on to the backstop. Both fuzzers reclaim their regions with it.

After it prints a panic whose message holds `BUDGET_EXPIRED_MARKER`, the panic handler calls
`testing::dump_threads_after_panic`, which runs `sched::dump_threads`. That covers both fuzz drivers
and every site that uses the marker. The dump lists each thread's state and wait and each core's
`inbox_len` and ticks (notes/scheduler/thread-dump.md), so it tells a lost wake from slowness.
The message line stays as it was and the dump holds no marker, replay line or seed, so the
supervisor and the filer read the same fields with it as without. A test checks the dump through
`testing::capture_console`, which records what the machine prints.

## The preemption window tests

`bench/spawn_map.rs`'s `map_new` masks interrupts across a timed window of about 250 µs against a
10 ms tick, because one preemption inside it once read as a 26.4% regression
([benchmarks/preemption-in-the-window.md](benchmarks/preemption-in-the-window.md)). The benchmark
build runs no tests, so `preemption_window_tests.rs` tests the primitive instead: masking holds the
tick back, and `restore` delivers it.

- The count is per core. The global `sched::preemptions()` once read nine preemptions inside a
  masked window, every one another core ticking its own thread.
- Each window ends only once the tick is architecturally pending. The emulator raises the timer
  from its own loop, as late as 86 ms after the deadline, so a window ended on the clock alone could
  hold nothing ([load-sensitive-assertions.md](load-sensitive-assertions.md) has the measurement).
- The tests spin on the wall clock rather than count instructions, so they hold under `-icount`
  and under HVF alike.
- `RAISE_BOUND_PERIODS` is a leak trap rather than a timing claim: a timer that never raises turns
  into a failure that says so rather than a hang.

## BUGS

- The repeat leak check sees frames and the runner's own capability slots, not every table. A test
  that leaks a rendezvous or a thread per run fails in whichever iteration runs out, under its own
  message. The per-iteration line prints the live thread count so the trend is on the page.
- Two test sites keep their endpoints for the boot on purpose: `pipeline_service`'s stub, a kernel
  thread that loops forever, and `a_user_client_moves_data_through_shared_memory`'s client, which
  spins. Reclaiming either would leave a thread spinning on a stale endpoint. Each takes its pages
  from a region of its own, so the cost is charged to that test.
- The kernel's own `user::*_service` wiring still uses the never-freed pool, much of it once per
  test (`fs_service`, `ntp_service`, `display_service` among others), so those tests move the ledger
  in steps of 32. Milestone 670 (test helpers give their clients a region to retype from) and
  milestone 671 (tests retype their rendezvous from their own region, so the registry stops filling)
  are that work.
