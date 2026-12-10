# Specifications

Work on the Packer image builder is specified here with Spec Kit, under
the [constitution](../.specify/memory/constitution.md). A specification
says what changes and why, for a named user, names the cs-image-system
[GOALS.md](https://github.com/infrastructurebuilder/cs-image-system-3/blob/develop/GOALS.md)
requirement it advances (or says it advances none and why), and ends in
an acceptance that a command or a CI job can pass or fail. The
repository holds the Packer image builder, `packages/packer-plugin`,
brought here from cs-image-system-3 with its history by its first
specification, 001, together with the fixture, golden and tests that
prove it and the tooling that releases it.

Each specification is one directory: `spec.md` says what and why,
`plan.md` how, and `tasks.md` the steps, each ticked when it is done and
recorded with its evidence. A specification is **complete** only when
the constitution's definition of done holds (Development Workflow: every
task checked and recorded, `/speckit-converge` run after the last
implementation, its quickstart walked, its branch squash-merged, its
release published with every run it started green when its plan names
one, and its status line saying so); until then a merged one is
**merged**.

**Converged** is ✅ when the last `/speckit-converge` run on the
specification appended no task, and ❌ when it appended tasks or has
never been run. **Last converge check** is the date of that run, or
`never`.

| # | Spec | Converged | Serves | Ends in | State | Needs first | Branch | Tasks | Released in | Last converge check |
| ---: | --- | --- | --- | --- | --- | --- | --- | ---: | --- | --- |
| 1 | [001 The Packer image builder is built, tested and released from this repository](001-relocate-packer-plugin/spec.md) | ❌ | a plugin author; operators and an adopting team; the operator who releases | a fresh clone passing its acceptance tests with no other repository checked out, its golden read file by file against the system's shared golden, and release 0.2.0 published by this repository's own workflow with no stored token and installing; cs-image-system-3 no longer holding the plugin is cs-image-system's own specification | tasks ready, 2026-12-07 ([tasks.md](001-relocate-packer-plugin/tasks.md)) | nothing | `feature/001-relocate-packer-plugin` | 54 | | never |

001 is the first half of the Packer image builder's move out of
cs-image-system-3 (`packages/packer-plugin`): the plugin, with its
history, built, tested and released from here, with no other repository
checked out. The second half, that repository no longer
holding its copy, is a specification of cs-image-system's own, not yet
made; so are the two questions only it can answer (how the system
installs the plugin once it is released from here, and what its own
suite bakes through). Until it lands, the system's releases carry their
own copy at 0.1.x and this repository's line starts at 0.2.0.
