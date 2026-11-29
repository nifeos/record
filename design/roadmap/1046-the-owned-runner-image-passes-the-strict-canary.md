---
status: REFUSED
promoted_from: the-owned-runner-image-passes-the-strict-canary
raised: 2026-11-05
refused_by: none
milestone_dependencies: none
decision_dependencies: none
machine_requirements: none
specific_machine: none
needs_person: no
---
# 1046. The owned runner image passes the strict canary

Raised by lane/record-follow-on-items, which gathered the follow-on work of the owned-runner lanes.
The milestone asked for an image on the project's own CI hosts that passed a strict canary, so the
merge queue could route its x86_64 stage 1 jobs there.

Refused: CI runs on GitHub-hosted runners only, and the project keeps no pool of its own. No
scenario was found in which the pool added capacity. A replay of the 812 merge-group runs of 14
days put the three routed jobs on four or five owned slots, first-come first-served, at the same
speed as hosted and at 1.4 times slower. Every model left the p90 run wall at or above the
all-hosted 38.3 minutes. Milestone 965 (gating CI rents more concurrency before it owns a runner)
holds the comparison of the options.

## Revisit

- **Condition.** The hosted pool binds again on a measured day under the trigger of milestone 965's
  first ruling, and the Enterprise tier it names does not lift the limit.
- **Condition.** A job appears that hosted runners cannot run at all, such as one that needs
  hardware GitHub does not offer.

## Index row

An image for the project's own CI runners was proposed and refused: CI runs on hosted runners only.
