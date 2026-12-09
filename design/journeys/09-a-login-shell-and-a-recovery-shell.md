---
status: PROPOSED
raised: 2026-12-04
---
# 9. Log in to a shell with a full line editor, and keep a small one for recovery

*The number, the slug and every program name here are provisional.*

A person boots nife and a login prompt appears. They log in and get a shell that searches its
history as they type, offers completions in a menu, colors the command line and wraps a long line
correctly at the width of their terminal. The editor is `reedline`, a third-party crate. If that
shell dies, the login prompt returns and they log in again. If logging in is impossible, they choose
a recovery boot, which reaches a shell with no password and a small editor that needs no `std`.

One shell language serves both. The parser and the grant planner are shared; only the line editor
and the program around it differ. Maintaining our own editor to `reedline`'s size is not a goal.

## Why the order is this one

The greeter comes first because it changes what a dead shell costs. `reedline` ends its program
when memory runs out. The boot shell is the owner's console, and it may never panic
(`notes/heap.md`). With a greeter, a dead login shell costs a person a login. The recovery shell
keeps the never-panic rule. Whether the login shell is exempt from it is a ruling below.

The terminal comes before the editor. A `std` program cannot be granted raw keystrokes today, and no
program can learn the window's size. Milestone 170 (`nano`) holds the rulings for both and says to
split its terminal layer out if another program needs it first. This journey is that program.

| step | milestone | decision | what this step needs |
|---|---|---|---|
| 1 | 1219 | 253 | a greeter on the boot console that starts a shell at login and returns when it dies, and the recovery boot |
| 2 | 1220 | 253 | a login session that may run programs, and no authority its login did not grant |
| 3 | 1223 | | the terminal layer, split from 170: a terminal grant the manifest declares, and the window-size operation |
| 4 | 1224 | | a read that gives up after a time without losing a key, and a lone Escape told apart from an arrow key |
| 5 | 1225 | | a `std` program can be a shell: room for a shell's capabilities beside `std`'s |
| 6 | 1226 | 46 | `crossterm` and `reedline` on nife's `std`, pinned, within the dependency rule |
| 7 | 1227 | | the login shell: the shared language with `reedline` in front, started by the greeter |
| 8 | 1228 | | the recovery shell: today's `swish` reduced to what recovery needs, with the small editor |

Steps 1, 3 and 4 wait on nothing here. Step 2 follows 1, step 5 follows 2, and step 6 follows 3
and 4, though its ruling and its port can be prepared beside them. Step 7 needs all six. Step 8
comes last, since removing features from `swish` before the login shell exists would leave a worse
prompt.

Logging in two people at once is not part of this journey. Milestone 806 (concurrent login sessions)
keeps that, with the memory broker and the audit of ordinary logins. Until it lands, a session's
memory comes from the boot carve, and milestone 1219 (the boot console asks for a login) audits only
the owner's events.

## What "done" looks like

Under QEMU on aarch64, riscv64 and x86_64:

1. Logging in gives a prompt with history search, a completion menu, hints and highlighting.
2. A line longer than the window is edited without corrupting the display, at two window sizes.
3. An arrow key sent one byte at a time, within the wait step 4 names, moves the cursor and types
   nothing.
4. A terminal that never answers a cursor query still gets a prompt within half a second.
5. Filling the login shell's memory kills it. The login prompt returns, and nothing outside that
   session is harmed.
6. The login shell cannot use an authority its login did not grant.
7. A recovery boot reaches a shell that links neither `reedline` nor `std`, and whose heap
   exhaustion is a refusal with a sentence.
8. On one board over its serial line, a person types at the login shell and judges it usable.

## Rulings this journey will ask for

Each comes separately, when its step is ready:

- how a person chooses a recovery boot (step 1). Ruled 2026-12-09 (UTC): one word on the kernel
  command line, which milestone 1219 records;
- the amendment to §253 (concurrent login sessions) that milestone 1219 lists (step 1). Ruled and
  done 2026-12-09 (UTC);
- the badge the terminal grant carries, and what `TERM` it grants (step 3);
- `WINDOW_SIZE`, its opcode and `TERMINAL_SLOT` 31, provisional until ruled with their names (step
  3);
- the timed read's form (step 4);
- a `std` shell's startup contract (step 5);
- the third-party crates and the `crossterm` fork (step 6);
- whether the never-panic rule exempts the login shell (step 7);
- which commands the recovery shell keeps. The `package` verbs and 1228's rollback criterion are
  provisional until then (step 8).

Step 8 also settles whether milestone 657 (a live history search at the prompt) is still wanted in
the small editor.

## What was measured

Measured 2026-12-04 (UTC) at `nifeos/nife@40cae0fbf5`. `reedline` 0.53 over `crossterm` 0.29 was
run as a `std` program on aarch64 under QEMU. Typing, history, search, menu, hints and highlighting
worked. The editor painted 112 bytes a key and used 34 KB of heap. A cursor query nobody answered
delayed each prompt by 4.01 s. The editor was not run on a board, on riscv64 or on x86_64, and it
was not yet a shell. Milestone 1226 (`reedline` and `crossterm` run on nife) holds the port's size,
and the crates it brings.
