---
status: NOT-STARTED
raised: 2026-12-26
milestone_dependencies: 515, 909, 976
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1338. basalt publishes an installable system

*(The number, title and slug are provisional; the merge queue mints the number.)*

## What this milestone owns

Each basalt release for x86_64 first carries the base packages, the kernel and loader packages, a
system manifest that names them by digest, and an install stick made from the composed image. A
gate downloads a published release, installs from its stick under QEMU, boots the installed disk to
a shell, and builds nothing from source.

Its end condition needs milestone 515 (the installer: a stick that puts itself on the machine's
disk and is then not needed)'s open condition, the installer installing a release image, which is
why 515 is a dependency. x86_64 comes first. The other two architectures follow through milestone
568 (the boot file has nowhere to go on a device-tree machine). Milestone 908 (the kernel is a
package: `jig` installs it, the next boot runs it, and a failed boot rolls back) carries them too.
Signed manifests and unattended updates are outside this milestone. Publishing stays within what
basalt's releases do today.

## Division with other milestones

- Milestone 909 (basalt composes the bootable image from its packages) composes the image and owns
  the kernel and loader packages. This milestone consumes its composed image and packages for a
  release.
- Milestone 976 (an OS update is a set of packages that lands through a slot) owns updating an
  installed system through a slot and the system manifest's format. This milestone owns publishing
  the release, including that manifest, and the install stick.
- Milestone 515 (the installer: a stick that puts itself on the machine's disk and is then not
  needed) owns the installer. This milestone owns only making and publishing the stick.
- Milestone 802 (the trivial install that makes a second customer possible: a web page a stranger
  follows) owns the stranger-facing web page and the real-hardware path. It waits on this
  milestone, and this milestone owns neither.

Reuse: basalt's package build and publish path, `stick_maker`, `system_installer`, milestone 515's
installer, milestone 909's composer and milestone 976's system manifest. This milestone takes no new
build.

## Index row

Journey 4 ends with a person installing a system composed from packages without building the tree.
No milestone yet publishes the base packages, kernel and loader packages, manifest and install
stick, or gates an install from a released image. This one does, and x86_64 comes first.
