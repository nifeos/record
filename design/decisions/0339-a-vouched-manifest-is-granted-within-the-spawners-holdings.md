---
status: DECIDED
raised: 2026-12-13
decided: 2026-12-13
ratified_by: calef
---

# 339. A vouched manifest is granted within the spawner's holdings

Raised 2026-12-13 by nifeos/nife#4829 to record the grants model of that day, which replaces
ruling B of the same day (nifeos/nife#4830). *(Section number provisional until the merge queue
lands it.)*

## What is decided

An audit found that the spawn service grants whatever a vouched program's own manifest declares.
That covers the clock, entropy, the configuration page, the machine statistics page and the process
domain for any vouched program. The owner separately grants only the network, by a `grant` line at
install that the service checks against the digest at spawn. Built-in programs hold `reboot`,
`sync`, the installer and the other authorities that only they hold by their declaration in
`program_table`. So a program installed by `jig install` could hold the network and a program
installed by `vouch` could not. That gap arose from the `grant` lines, which only `jig install`
wrote, and no ruling intended it.

The model, decided 2026-12-13:

- Every authority is a capability, the network included. None is ambient.
- Vouching is installing. `jig install` is how the owner installs packaged software, and `vouch` is
  how the owner installs a program they built locally. The two are two doors to one act.
- The two doors differ in where trust comes from. `jig install` trusts a trusted source's reviewed
  recipe, under §195 (a reviewed recipe vouches for a package, and the machine's owner may overrule
  it). `vouch` trusts the owner.
- They also differ in names. §229 (how a bare name at the prompt reaches an installed program)
  stands unchanged: a vouched program never claims a bare name, so a local build runs by path and
  the packaged program keeps the bare word. A local build never changes what a bare name runs for
  any other user, so one user can iterate on a program without affecting others. The question
  reopens from experience, when there is demand, and not before.
- They are the same in what is granted: the whole manifest, after the door lists its asks.
- Either door puts the program in the installed-programs table and grants the capabilities its
  manifest asks for. One install covers the whole manifest. The owner does not grant each
  capability separately.
- Either door lists what the manifest asks for before it installs. `vouch <file>` does as
  `jig install` does.
- The installed-programs table carries no `grant` lines. The table writer stops writing them,
  because the install alone grants the manifest, by either door. The reader ignores the `grant`
  lines that older generations of the table hold. An approval file still bounds what a scripted
  install may accept, as milestone 911 (scripted installs grant only what the owner's approval
  file allows) describes.
- Built-in programs hold no authority of their own. Installed bytes may ask for `reboot`, `sync`,
  the installer and the others only built-ins hold today, and the spawner's holdings decide, as
  for any other ask. The list either door prints before it installs puts those asks in capitals.
- Built-in programs follow the same rule. The distribution writes their manifests, and the
  `program_table` declaration in nife stays their source. Installing the distribution vouches for
  them.
- The spawner cannot give a capability it does not hold, so a child never exceeds its parent.
- A grant therefore holds when an installed program's manifest, or a built-in's declaration, asks
  for it and the spawner holds it.
- Unvouched bytes keep what §219 allows them: the clock and configuration pages only.

The point on the spawner makes two earlier rulings general. The `swish -c` ruling of 2026-12-12
gives a child only what its parent passes, by a pass list, never a drop list. Fork 9a of
nifeos/nife#4824, ruled D on 2026-12-13, makes the ledger page a capability the spawner passes.
Each is one case of the rule that a child holds nothing its parent lacks.

## What it amends

- **§219 (how the shell names an installed program to the spawner).**
  - Option D says "A digest in the activation set is vouched and runs with that entry's manifest."
    It becomes: a digest in the activation set is installed, by `jig install` or by `vouch`, and
    installing grants what that entry's manifest asks for, within what the spawner holds.
  - "Authority: what an unvouched child may hold" stays as written for unvouched bytes. Its
    opening sentence says "The progenitor endows five things from a program's own manifest rather
    than from the line". The spawner now endows them from an installed program's manifest only
    where it holds them.
- **§225 (`free` sees the machine and your share).**
  - "Owner policy grants it to every login by default, the way `UNVOUCHED_MANIFEST` grants the
    clock and configuration pages under §219 (how the shell names an installed program to the
    spawner), and the owner can withhold it." It becomes: the machine statistics page reaches a
    job only through a parent that holds it, and an installed program gets it when its manifest
    asks for it and its spawner holds it.
  - "Granting it by default costs one manifest field, and the default is the owner's to change."
    It becomes: granting it costs one manifest field, and the owner withholds it by withholding it
    from the parent.
- **§251 (restarting the machine is a kernel object the progenitor hands out).**
  - Point 2 says that "an owner's `grant` line for installed bytes" vouches for them, and that
    "The grant line binds to the bytes' digest, or to the package identity where a package vouches
    for them". It becomes: the owner's install of the bytes, by `jig install` or by `vouch`,
    vouches for them, and the install binds to the bytes' digest, or to the package identity where
    a package vouches for them.
- **§270 (a package manager holds an installer endpoint, not the spawn endpoint).**
  - "Who grants it" carries the same two phrases, and they change the same way.

## Prior art

The strongest BSD comes first.

- OpenBSD `pledge(2)` takes `execpromises`, the promises a process holds after `execve`. The
  parent sets that ceiling, and the child's own `pledge` can only narrow within it. A child never
  exceeds the ceiling its parent set, which is this model's spawner rule.
- FreeBSD Capsicum: a process in capability mode holds only the descriptors others gave it.
  Authority flows from the parent, never from the program's own claim.
- Android's per-permission grants are the contrast. There the owner approves each declared
  permission, at install or at run time. This model does not: one install covers the whole
  manifest.

## Until the code lands

The code lands in steps under nifeos/nife#4829. Until it does, the spawn service grants what a
vouched manifest declares, the owner's network grant included. `vouch <file>` does not list the
asks before it installs, the table writer still writes `grant` lines, and the spawn service still
refuses installed bytes the authorities only built-ins hold.
