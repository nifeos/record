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

Step 4 of journey 11. Each file-server instance carries a number that no earlier instance on the
volume carried. An NFSv3 server's write verifier works this way (RFC 1813, section 3.3.7). Replies
carry the number, and std's file-system runtime compares it with earlier replies. A change means
the new instance may lack unsynced work the old one acknowledged. The runtime then resends what it
kept or reports an error to the program. No client reads rolled-back data as current.

Three things are a wire format, which the architect rules when the journey reaches this step:
where the number travels, how wide it is, and whether the runtime resends or only reports.

What drives it: under §331 (when the ext4 server commits its journal) a crash restart can drop up
to 5 seconds of acknowledged work. The client keeps running meanwhile. A file system in a kernel
never meets this, because its crash takes the clients with it.

Reuse: NFSv3's write verifier and `COMMIT`. Membrane and Re-FUSE replay a server-side log instead.
This milestone does not take that, since the server would have to keep every acknowledged write.

## Done when

Under QEMU, the file-service restart probe kills the server after an unsynced write. The client's
runtime then reports or resends. It never reads the older data without an error.

## Index row

The file server's replies carry an instance number, so a client's runtime sees a crash restart and
resends or reports the work it may have lost.
