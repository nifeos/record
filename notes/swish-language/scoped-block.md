# The scoped block, the isolated child, and what `( ... )` became

*Milestone 52 (subshells without `fork`), [§160 (what a subshell copies)](../../design/decisions/0160-what-a-subshell-copies.md),
under [§312 (swish has one way to do each job)](../../design/decisions/0312-swish-has-one-way-to-do-each-job.md).
`crates/swish/src/scope.rs` and `components/src/swish/scope.rs` for the block,
`crates/swish/src/routing.rs`, `components/src/swish/isolation.rs`,
`crates/program_table/src/isolated_child.rs` and
`crates/system_initializer/src/shell_child.rs` for the child. `Nav::return_to` puts a block's
position back. Both spellings are provisional and go to the naming pass.*

## What it is

`scope { commands }` runs its commands as a group and puts back, on the way out, the part of this
shell's own state they changed. It is the one form that groups and the one that scopes. It is a
prefix word like `time`, so its tail is the whole braced block, and the connectors inside belong to
the block:

```text
$ scope { cd logs ; ls } && echo done
```

The block's status is its last command's. A brace is syntax only as a word of its own (`scope { ls }`,
not `scope {ls}`), and a block takes nothing after its closing brace but a connector.

## What is put back

The state this shell holds as values: where it stands, and the names `bind` filed. It holds no
variables or options yet, so there is nothing else; when it does, they belong in the same save and
restore. Restoring happens on every way out, because a failing command is a status and not a jump.
`Nav::return_to` restores the position by opening it again from the root of its tree, one
`OPENDIR` per level, with the bound names set aside so a name cannot redirect a component. If the block removed a level of its own starting place, the shell says so, stays where the
block left it, and the block answers with a failure.

What a command did to the world stays done: a file it made, a program it ran. A subshell never undid
those either.

## What it refuses

The shell refuses a block that would start, stop, wait for or resume a background job before
anything in it runs (`Refusal::ScopeCannotRestore`). The shell holds a job as capabilities, a region and a thread,
that leaving a block cannot give back. The message names the isolation form, `swish -c`. The check
reads the block's text, nested blocks and the `time` and `xargs` wrappers included, so nothing runs
on the way to the refusal. Blocks nest three deep (`Refusal::ScopeTooDeep`), because each level is a
frame on the shell's few pages of stack.

## `( ... )`

It parses as nothing. The shell refuses a line with a command, or a pipeline stage, that opens
with `(`, whole and before any of it runs (`Refusal::GroupingParentheses`), naming `scope { ... }`
and `swish -c`. The refusal covers the line and not the segment, because cutting `(a; b)` at its
connector would run `b)` alone.

## The block's BUGS

- The block refuses only a job change. A command that changes the world runs, by design.
- The shell has no variables or options, so the block saves none.
- A scoped block cannot be a pipeline stage, and nothing pipes to or from one.
- Tab completion offers `scope` but not the first word after its brace.

## The isolated child

`swish -c '<line>'` is the other form, and the one this milestone's isolation half needed. The shell
reads one word after `-c` and takes its quotes off once. It routes the line to the child before
anything else, because the line after `-c` is the child's to route. A `(` inside it is the child's
refusal to give, and a `;` or `|` inside it belongs to the child. A tail that is not one word
refuses at the prompt, since no child ever runs to say it.

The parent mints nothing and delegates one capability: a budget split off its own untyped. The
spawn service builds the child, so the child's holdings derive from the service's own and cannot
exceed them:

| child slot | what it is |
|---|---|
| 0 | `WRITE` on the terminal's sink adapter, where everything it prints goes |
| 1 | the spawn endpoint, badged with the child's label (`SHELL_REQUEST_BADGE`) |
| 2 | `READ` on a result endpoint minted for this child alone |
| 3 | the budget the parent split off |
| 4 | a caretaker over the directory the parent stood in |
| 5 | the spawn endpoint, badged for its final status (`SHELL_STATUS_BADGE`) |

The child learns that it is one from its first `START` word (`SHELL_CHILD_ROLE`, then the rights
its directory carries). It reads its line from a `program_argument` page at `SHELL_ARGUMENTS_PAGE`
and runs it through the same dispatcher the prompt uses. Then it ends its stream on slot 0, and only
after that sends its status on slot 5. The sink's caretaker finishes printing one message before it
receives the next, so it receives the end of stream only once every byte before it is on the
screen. The parent's prompt therefore cannot land inside the child's last line. The service
answers the parent there and then, so the parent's `&&` and `||` read the child. The service
answers a child reaped without a status with `SHELL_CHILD_FAILED` (`1`), a status code and never a
sentinel, because the parent tells the child's answer from a stray word by value alone. The parent
waits past a word that is not a status, since a job of the child's can fault on the same endpoint.

What it cannot do matters as much as what it can. A child has no terminal: it cannot take input,
it reads no `^C` (its interrupt count is zero), and it prints through the sink. Its own `swish -c`
refuses, and so does a background job in it.

What it does not hold it cannot reach. A child holds only the service authorities its parent passes
it, and none without `--pass` (ruled 2026-12-12 (UTC), a pass list and never a drop list). The list
comes after `-c` and before the line, one word of names joined by commas, with no spaces:

```text
$ swish -c --pass clock,network 'date'
```

The names are the eight authorities a manifest declares, spelled as its fields: `clock`, `domain`
(the supervision domain), `configuration` (the configuration page), `entropy`, `network`,
`job_budget` (a view of the job budget), `reboot` and `sync`. A name given twice counts once. A
parent can pass `job_budget` until `moho_abi` drops it, as fork 7 of [the spawn service brokers
memory with a ceiling for each
session](../../design/roadmap/proposals/the-spawn-service-brokers-memory-with-a-ceiling-for-each-session.md#fork-7-the-published-job-budget-view)
rules. The prompt refuses, with nothing spawned, a `--pass` with no list, an empty item (`clock,`),
an unknown name and a `--pass` before `-c`, and its sentence lists the eight names. The service
grants a job of the child's what its manifest declares and the child's parent passed. It refuses a
job whose manifest declares an authority the parent did not pass, naming the first:
`could not spawn (clock not passed to this child)`. The owner's parts have no name, so no parent
can pass them, and the service refuses them too: the installer, the index store, any activation
verb, a graphical terminal session and a program that declares the console's input.

A directory-granted program in a child that stands below the tree root refuses with
`SPAWN_CHILD_BELOW_ROOT`: every caretaker the service builds descends from the tree root it holds,
and the same names in the root's tree are the wrong subtree.

## The child's BUGS

- A child's budget is 448 pages, which the parent splits off its own: 45 for the running child,
  one `std` region of 384 and 19 of headroom, so it holds one `std` job. The child holds the whole
  reservation whether its line needs it or not, until the spawn service brokers memory with
  per-session ceilings. The child refuses by name, before it splits anything, what does not fit:
  an installer verb, or a large file run by its path
  ([nifeos/nife#4773](https://github.com/nifeos/nife/issues/4773)).
- A job the child holds reports its own death to the child. The progenitor builds the rest inside a
  child: a redirection, a pipeline stage, a program that answers in a word, a program run by its
  path. A job of those reports `JOB_FAULTED` to the boot shell's result endpoint instead, because
  the undertaker's endpoint is the boot shell's. The boot shell relays it to the child on the
  endpoint the service hands it with `SHELL_CHILD_STARTED`. It cannot tell whose job faulted, so it
  relays a fault of its own background job during the wait to the child too. If the child shell
  itself faults, the word it leaves on the boot shell's result endpoint is stale. If the child never
  reads, the boot shell waits in the relay until the undertaker reaps the child. [The fault-relay
  boot](../swish-check-boot.md#nothing-may-die) gates the relay.
- `^C` does not reach a child. The parent waits in a blocking receive and nothing polls its
  interrupt count; tearing the child's subtree down needs a wait that also wakes on the interrupt,
  or a service verb that destroys the child's region. Neither exists, so a child that never ends
  holds the prompt ([nifeos/nife#4774](https://github.com/nifeos/nife/issues/4774)).
- No virtual-machine test runs the service's refusal of a child's console-input program: every verb
  that declares console input is an installer verb, which the child's own budget check refuses
  first. A host test runs it.
- A parent passes only what it holds, so a nested child would narrow its parent's pass list
  further. A child cannot isolate again, so nothing narrows yet.
- A shell that stands more than one level down cannot isolate, and neither can one in the mounted
  tree: a caretaker is descended by one name.
- `SPAWN_CHILD_BELOW_ROOT` refuses every directory grant from a child below the root, not only the
  ones that would resolve wrongly. Its own caretaker works, so the builtins that walk through it
  do.
