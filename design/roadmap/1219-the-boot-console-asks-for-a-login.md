---
status: NOT-STARTED
raised: 2026-12-04
milestone_dependencies: none
decision_dependencies: 221, 253, unwritten
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1219. The boot console asks for a login

*(The number, title and slug are provisional, and so is every name this block introduces.)*

Reuse: `login`, the credential service, `fs_subtree_caretaker`, the spawn presentation and the
system log of milestone 613 (a system log service), as milestone
806 (concurrent login sessions) lists. `greeter` is new glue over them, in the shape of Unix's
`getty`.

Split from milestone 806 (concurrent login sessions), whose fork 1, the owner half of fork 4
and the owner events of fork 5 hold the argument.
§253 (concurrent login sessions) and §221 (the boot prompt is the owner's console) hold the rulings.

## What it builds

- `greeter` on the boot console. It reads an identity and a secret, asks `login`, starts a shell
  from what `login` returns, supervises it on the fault endpoint, and logs out when it dies.
- `login` loses the terminal and `terminal_held`, and `LOGOUT` moves to the session's private
  channel.
- The §221 amendment. Owner authority belongs to an identity. `system_installer` asks for the
  owner's password when it installs to disk, and any boot whose credential store holds no owner asks
  for one before any shell. An unreadable store refuses every login and names the recovery boot.
- The recovery boot, chosen on purpose, which starts the shell the boot console starts today.
- Three owner events in the system log from the first recovery boot on: the setting of the owner
  password, a recovery boot, and the refusal of an unreadable credential store.
- A build-time owner credential for test images. Every gate and bench script that types at the
  prompt logs in first.

## What is interim until milestone 806

§253 rules the end state, and this milestone reaches part of it. Two things wait for milestone 806:

- Memory. Ruling 4 gives a session its memory from `memory_broker`. Here the console has one
  session at a time, and its shell comes out of the pages the progenitor carves for the boot shell
  (`SHELL_BUDGET_PAGES`).
- The login audit. Ruling 5 sends `login`'s records and the greeter's logouts to the system log.
  Here `login_audit_receiver` still throws away ordinary logins, and only the owner events reach the
  log.

§253 (concurrent login sessions) carries this cut, amended as the architect ruled on 2026-12-09
(UTC). Its sentence on building says that 1219 builds ruling 1, the §221 amendment and ruling 5's
owner events. It says 1220 builds the first half of ruling 2, and 806 builds rulings 3 and 4 and
the rest of 5. Its Open section has 1219 record the session object, 1220 the spawn endpoint's
restriction, and 806 the broker's request and reply.

## How a person chooses the recovery boot

Ruled 2026-12-09 (UTC), option A: one word on the kernel command line, the same on aarch64, riscv64
and x86_64. The word is `recovery`, and the name is provisional.

- The kernel reads it from `/chosen/bootargs` on aarch64 and riscv64 and from the boot command line
  on x86_64.
- Nothing running in nife may persist the word, so a compromised session cannot choose the next
  boot's shell.
- A person sets it with QEMU's `-append`, at U-Boot's prompt, or from a server's remote console.
  U-Boot's saved environment can hold it, set by a person at the board.
- A key that `uefi_loader` reads may later become another way to set the same word. Fork 7 of
  milestone 858 (lab machines update themselves through packages) recommends that loader on radon
  and argon. Until it reads a key, an x86_64 PC without a remote console cannot set the word,
  because the loader writes the line.
- Refused: a held key as the only way, which needs a loader of our own on every architecture; and a
  boot-menu entry, which sits in a file a running system can rewrite.
- Prior art: the BSD loader's `boot -s` and the secure or insecure console in `/etc/ttys`. A
  person at the console chooses, and the file that gates it belongs to the owner. Apple silicon's
  Recovery is chosen at power-on and read by firmware before the system runs. Linux's `single` and
  GRUB's recovery entries serve as a cross-check.

## Done when

Under QEMU on aarch64, riscv64 and x86_64, in one `cargo xtask` gate that `script/test` runs:

1. A boot with no owner credential asks for one before any shell. One with an unreadable store
   refuses every login and names the recovery boot. `system_installer` asks at install, and the
   installed system's first boot then shows a greeter and asks for nothing.
2. The recovery boot, chosen with the word `recovery` on the kernel command line, reaches a shell with no password. A boot that did not choose
   it reaches no shell without a login.
3. A listed identity logs in on the console and gets a shell. Killing that shell brings back the
   greeter's prompt, and `login` does not restart.
4. In a kernel test, two greeters on two terminals hold two logins at once, and each session gets its
   own terminal. The test
   `login_hands_out_the_terminal_once_and_denies_a_concurrent_second_login_until_logout` goes away.
5. The log's reader in the owner's session shows each of the three owner events.
6. A release image carries no preset credential, checked by the gate.
7. A `design/decisions/` section records the session object.

## BUGS

- Until milestone 1220 (a login session may run programs) lands, a session can run nothing but the
  shell's own commands.
- The log lives in memory until milestone 687 (the system log persists through RedoxFS), so a reboot
  loses the record of a recovery boot.

## Index row

The boot console shows a greeter instead of an owner's shell. It starts a shell at login, returns
when that shell dies, and leaves one shell without a password, behind a recovery boot.
