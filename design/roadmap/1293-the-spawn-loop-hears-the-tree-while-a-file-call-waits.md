---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: the-spawn-loop-hears-the-tree-while-a-file-call-waits
milestone_dependencies: 811
decision_dependencies: 26, 148
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1293. The spawn loop hears the supervision tree while a file call waits

Raised 2026-11-29 (UTC) by lane `lane/811-supervision-on-boot`, while building milestone 811 (the boot services leave the kernel)'s step 2, which puts `redoxfs_server` under `root_supervisor`'s tree.

Reuse: the crash injector in `redoxfs_server` and the restart probe `script/swish-check --file-service-restart`, which milestone 811 built, arm the death this needs. No outside crate applies, since the question is about nife's own kernel and tree.

Name: provisional. The lane mints no name.

## The gap

Found by reading the code, not by a run. Nothing has measured it yet.

The progenitor's spawn loop does two jobs on one thread:

- It receives the tree's reports on the spawn endpoint, under `SUPERVISION_BADGE`.
- It calls the file server directly, for example the `BIND` and `BIND_SYNC` calls in `crates/system_initializer/src/client_windows.rs` that bind a job's file window.

`sub_server_supervisor` sends `REPORT_SUP_SAW_DEATH` to the report endpoint before it reaps and rebuilds a dead child (`components/src/sub_server_supervisor.rs`). A send blocks until someone receives it. Suppose the file server dies while the spawn loop is blocked in a call on the file endpoint, and that call is still waiting for a receiver. Then three threads wait on each other:

- the spawn loop waits for a file server to answer;
- the rebuild waits for the supervisor to get past its report;
- the supervisor's report waits for the spawn loop to receive it.

Each one waits on the next, and the boot hangs with the file service down. The restart probe in `script/swish-check --file-service-restart` does not reach this case: the call that crashes the server is the shell's, and the spawn loop is idle.

## The work

1. Measure first. Find out what a caller blocked on a dead server's endpoint sees: an error at the death, or a wait for the next receiver. Also find out whether a call the server had already received gets an error when its reply capability dies. A probe can show both by arming the crash injector on a request the spawn loop makes. If both cases return an error to the caller, there is no deadlock, and this proposal's record is that measurement.
2. If either case waits, take the report off the path a file call blocks. This proposal picks none of these options:
   - the supervisor reports with a notification or another non-blocking signal instead of a send;
   - it reaps and rebuilds first and reports after;
   - the spawn loop's file calls move to a thread that does not receive reports.

   The choice touches how §26 (the fault endpoint) and §148 (a supervisor restarts by asking) describe the order a supervisor acts in, so it is an architect's call.
3. Add a test that fails without the fix: a server killed while the spawn loop is in a file call, then a prompt that still answers.

## Index row

The progenitor's spawn loop both calls the file server and receives the tree's reports. Reading the code suggests a file server that dies during one of the loop's own calls could deadlock the boot. This measures whether it does, and fixes the order if so.
