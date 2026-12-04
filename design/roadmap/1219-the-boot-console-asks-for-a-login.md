---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: none
decision_dependencies: 221, 253
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1219. The boot console asks for a login

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: `login`, the credential service, `fs_subtree_caretaker` and the spawn presentation, as milestone
806 (concurrent login sessions) lists. `greeter` is new glue over them, in the shape of Unix's
`getty`.

Split from milestone 806 (concurrent login sessions), whose fork 1 and the owner half of fork 4 hold the argument.
§253 (concurrent login sessions) and §221 (the boot prompt is the owner's console) hold the rulings.

## What it builds

- `greeter` on the boot console. It reads an identity and a secret, asks `login`, starts a shell from
  what `login` returns, supervises it on the fault endpoint, and logs out when it dies.
- `login` loses the terminal and `terminal_held`, and `LOGOUT` moves to the session's private
  channel.
- The §221 amendment: owner authority belongs to an identity, a boot whose credential store holds no
  owner asks for a password before any shell, and an unreadable store refuses every login and names
  the recovery boot.
- The recovery boot, chosen on purpose, which starts the shell the boot console starts today.
- A build-time owner credential for test images. Every gate and bench script that types at the
  prompt logs in first.

One session exists at a time, so its shell comes out of the pages the progenitor carves for the boot
shell (`SHELL_BUDGET_PAGES`). Milestone 1222 (a broker hands sessions their memory) replaces that.

How a person chooses the recovery boot is open on aarch64 and riscv64. x86_64 has the chooser on the
boot partition; the other two have no menu.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, in one `cargo xtask` gate that `script/test` runs:

1. A boot with no owner credential asks for one before any shell. One with an unreadable store
   refuses every login and names the recovery boot.
2. The recovery boot reaches a shell with no password.
3. A listed identity logs in on the console and gets a shell. Killing that shell brings back the
   greeter's prompt, and `login` is not restarted.
4. `login` hands out no terminal: the test
   `login_hands_out_the_terminal_once_and_denies_a_concurrent_second_login_until_logout` goes
   away, and one greeter per test terminal gets a session of its own in its place.
5. A release image carries no preset credential, checked by the gate.
6. A `design/decisions/` section records the session object.

## BUGS

- Until milestone 1220 (a login session may run programs) lands, a session can run nothing but the
  shell's own commands.

## Index row

The boot console shows a greeter instead of an owner's shell. It starts a shell at login, returns
when that shell dies, and leaves one shell without a password, behind a recovery boot.
