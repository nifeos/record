# Milestone 811's rulings

The fork rulings of [milestone 811 (the boot services leave the kernel)](../0811-boot-services-leave-the-kernel.md),
kept here under [§212 (a prose budget)](../../decisions/0212-a-prose-budget-for-every-document.md)
because the block's budget has no room for them. The block carries the plan, the exit and the
status; each fork it cites by number is here.

The rulings: forks 1 to 3 on PR #1807 on 2026-10-07 (UTC), the maintainer recording each there,
forks 4 to 6 on nifeos/nife#4186 on 2026-11-28 and 2026-11-29 (UTC), and fork 7 on nifeos/nife#4207
on 2026-11-29 (UTC). §148 (a supervisor restarts by asking) and §26 (the fault endpoint) carry
fork 6's ruling.

### Fork 1, ruled A: the kernel keeps no starter

Ruled 14:19 UTC: *"Yes"* to option A. The kernel keeps no service starter on any default build. The
tour's demonstrations and `x86_userspace_demo` move behind a non-default `tour` feature, and the
x86 install offer moves into the progenitor. The offer's argument (ask before the authority to wipe
exists) holds there too, because the progenitor holds the disk capabilities and need not delegate
them until a person answers. Refused: keeping the tour on the default build and proving the exit on
the `shell` build only, which proves the claim on a build no image ships; and keeping the install
offer in the kernel. Prior art (recalled): seL4's kernel starts only the root task, and Genode's
core starts only `init`. This also answers the question milestone 267 (the milestone tour is three
things wearing one name) left open about the tour's console server, for the default build.

### Fork 2, ruled A now: fixed slots, a `DeviceFrame` page count, a 64-slot table

Ruled 14:20 UTC: option A now. Device authority reaches the progenitor in fixed slots, as
every grant does today. `DeviceFrame` gains a page count, as §102 (a frame names a run of pages)
gave `PageFrame` one, and `CAPABILITY_TABLE_SLOTS` grows to 64 (the 2026-09-27 ruling raised it from 16 to 32 on
2026-09-27). The new method's semantics owe a `design/decisions/` record when it is built. Option B
(seL4-style device regions plus a read-only boot-information page) is recorded as its own later
milestone, for when devices number in dozens: see [milestone 1190 (the progenitor reads its devices
from a boot-information page)](../1190-the-progenitor-reads-its-devices-from-a-boot-information-page.md). Refused: a kernel-served
endpoint that hands out devices by kind, because it puts a protocol server in the kernel.

### Fork 3, ruled B: `root_supervisor`'s tree supervises drivers

Ruled 14:23 UTC: *"B"*. The progenitor starts `root_supervisor`'s tree from milestone 22 (trusted
init). `spawner` builds each program and `sub_server_supervisor` restarts it, holding no memory
itself. This closes the gap PR #1796 found: nothing starts the tree on a real boot. Refused: the
progenitor restarting what it built, whose only argument was effort; and a driver manager per
device class. Prior art (recalled): MINIX 3's reincarnation server.

### Fork 4, ruled A: the progenitor hands the tree its programs' checked bytes

Ruled 2026-11-28 21:34 UTC, option A. Work item 1 found that the tree could not run on a real
boot as written. `root_supervisor` read its programs from the initial ramdisk, which only the
kernel can map into a process. It supervised `first_attempt_crasher`, which is in the `fixtures`
package, and no release image carries that package. And one `spawner` builds one image, while
step 2 needs two programs, each with its own endowment.

- The progenitor builds `root_supervisor` with a budget, a report endpoint and the checked image
  bytes of each program to supervise. It never hands over the archive, so the tree builds only
  bytes the progenitor measured.
- `root_supervisor` builds one `spawner` per program, so each spawner still builds only the one
  image `root_supervisor` hands it (§148 (a supervisor restarts by asking)).
- `sub_server_supervisor` takes its child list from its parent, not from a constant.
- The tree's reports reach the progenitor's spawn loop under a badge of the spawn endpoint, the
  way `net_stack`'s lease does under `LEASE_BADGE` (milestone 1180 (the boot takes its lease when it
  comes)).
- `system_tests/src/user/authority_tests.rs` passes its test program through the same path.

Refused: supervising a service the progenitor already builds, which moves a service ahead of its
step; and shipping `first_attempt_crasher` in the image, since fixtures never ship.

### Fork 5, ruled A: a program's spawner holds its device capabilities

Ruled 2026-11-29 00:02 UTC, option A. Step 2 found that nobody in the tree could keep a driver's
device capabilities while no instance of it is alive: the spawner builds each instance, and
`sub_server_supervisor` holds nothing.

- The progenitor hands `root_supervisor` each program's device capabilities beside its image
  bytes. `root_supervisor` passes them to that program's spawner and deletes its own copies.
- The spawner endows every instance it builds with them, mapping a window rather than granting
  it, so the driver holds no name it could delegate. A restart is the same build request.
- `redoxfs_server`'s file endpoint follows the same answer: its spawner holds it, so a client's
  capability outlives a restart.

Refused: the progenitor handing them in on every restart, which is fork 3's refused restarter;
and `sub_server_supervisor` holding them, which would give one process every device in its
subtree.

### Fork 7, ruled A: the NVMe data plane asks for its queue pair

Ruled 2026-11-29 04:15 UTC, option A. Step 3 found that the two-process NVMe driver of milestone
1062 (the device control planes leave the kernel) could not restart. The admin process sent the
data plane its handoff and grants once, so a rebuilt data plane waited forever for them. A rebuilt
admin process reset the controller, which destroyed the queue pair under a live data plane.

- The data plane calls the admin process's control endpoint for its handoff when it starts and
  after a timeout. The admin process deletes the I/O queue pair, creates it again and replies with
  the handoff.
- The data plane's spawner holds the doorbell page and the data plane's pages of the DMA run and
  maps them into each instance (fork 5), so the admin process delegates nothing. Either process
  restarts alone, and each restart is the same build request.
- The disk tree's server leaves the kernel with the driver in this step.

Deleting the submission queue is what makes the pair safe to reuse. NVM Express 1.4, section 5.6
(Delete I/O Submission Queue command): once the deletion completes, every command submitted to that
queue is complete, explicitly or as aborted by the deletion, and the controller posts no further
completion for any of them. Section 5.5 requires the submission queue to go before its completion
queue.

Refused: restarting the two processes as a pair, which adds a restart group to the tree plan for one
driver. Also refused: supervising them without restart. The disk driver then never restarts, which
§159 (lab machines upgrade like user machines, and only a new kernel needs a reboot) needs it to.
