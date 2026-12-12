---
status: NOT-STARTED
raised: 2026-11-29
promoted_from: the-nvme-admin-process-recovers-a-controller-that-stops-answering
milestone_dependencies: 811
decision_dependencies: 86
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1291. The NVMe admin process recovers a controller that stops answering

Raised 2026-11-29 (UTC) by lane `lane/811-supervision-on-boot`, while building milestone 811 (the boot services leave the kernel)'s step 3, which gives the NVMe data plane its I/O queue pair from the admin process (fork 7, in 811's rulings).

Reuse: the admin process's own bring-up in `components/src/non_volatile_memory_express_admin.rs`, which already disables, configures and enables the controller, and the delete and create commands in the `partsfoundry/non_volatile_memory_express` crate. A restart by the supervision tree, which milestone 811 puts the admin process under, would reuse that bring-up whole. The work needs no outside crate.

Name: provisional. The lane mints no name.

## The gap

Found by reading the code while writing fork 7's protocol, not by a run.

When an I/O command times out, the data plane asks the admin process for a fresh queue pair. The admin process deletes the pair and creates it again with admin commands. If the controller does not answer those admin commands either, `renew_queue_pair` fails, the admin process replies with a refusal, and it goes back to waiting. It stays alive and holds a controller that answers nothing. Every later request from a client fails, and nothing resets the controller or restarts the admin process, so the disk stays dead until the machine reboots.

The data plane cannot recover this alone. It holds only the doorbell page and its own queue memory. The controller's registers, and with them the reset, belong to the admin process.

## The work

1. Decide who acts when the admin queue stops answering. This proposal picks neither of these:
   - the admin process resets the controller itself (clear `CC.EN`, wait for `CSTS.RDY` to drop, bring it up again) and then answers the pending `QUEUE_PAIR` call;
   - the admin process exits, and its supervisor restarts it, which resets the controller through the ordinary bring-up. The data plane's call on the control endpoint then waits for the new admin process, as it already does at boot.
2. Bound the attempts, so the admin process reports a controller that never comes back as failed rather than resetting it forever.
3. A system test that makes the admin queue stop answering (a falsifiable stand-in, since QEMU's controller does not hang on request), then shows a client served again after recovery.

What drives it: a machine whose only disk is NVMe. The file server and every program behind it depend on this one controller, and today a controller that stops answering costs a reboot, which is the gap milestone 811 exists to close for everything below the kernel.

## Index row

The NVMe admin process recovers a controller that stops answering, instead of leaving the data plane dead.
