---
status: NOT-STARTED
raised: 2026-12-10
milestone_dependencies: 1239
decision_dependencies: 331
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1241. A client learns when the file server restarted

*(The number, title and slug are provisional.)*

Step 4 of journey 11. Each file-server instance carries a number that differs from every earlier
instance on the volume, as an NFSv3 server's write verifier does (RFC 1813, section 3.3.7). Replies
carry it, and std's file-system runtime compares it with the number its earlier replies carried.
When it changes, work acknowledged by the old instance and not synced may be gone, so the runtime
resends what it kept or reports an error to the program. No client reads rolled-back data as
current.

Where the number travels on the wire, how wide it is, and whether the runtime resends or only
reports, are the architect's to rule when this step is reached. They change the file-system
contract, which is published.

What drives it: under §331 (when the ext4 server commits its journal) a crash restart can drop up
to 5 seconds of acknowledged work while the client keeps running. A file system in a kernel never
meets this, because its crash takes the clients with it.

Reuse: NFSv3's write verifier and `COMMIT`. Membrane and Re-FUSE replay a server-side log instead,
which this milestone does not take, since it would make the server keep every acknowledged write.

## Done when

Under QEMU, the file-service restart probe kills the server after an unsynced write, and the
client's runtime reports or resends instead of reading the older data without an error.

## Index row

The file server's replies carry an instance number, so a client's runtime sees a crash restart and
resends or reports the work it may have lost.
