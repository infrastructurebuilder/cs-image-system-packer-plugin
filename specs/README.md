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
| 1 | [001 The Packer image builder is built, tested and released from this repository](001-relocate-packer-plugin/spec.md) | ❌ | a plugin author; operators and an adopting team; the operator who releases | a fresh clone passing its acceptance tests with no other repository checked out, its golden read file by file against the system's shared golden, and release 0.2.0 published by this repository's own workflow with no stored token and installing; cs-image-system-3 no longer holding the plugin is cs-image-system's own specification | [complete 2026-12-10](#001-the-packer-image-builder-is-built-tested-and-released-from-this-repository) | nothing | `feature/001-relocate-packer-plugin` | 57 | 0.2.0 | 2026-12-10 |

001 is the first half of the Packer image builder's move out of
cs-image-system-3 (`packages/packer-plugin`): the plugin, with its
history, built, tested and released from here, with no other repository
checked out. The second half, that repository no longer
holding its copy, is a specification of cs-image-system's own, not yet
made; so are the two questions only it can answer (how the system
installs the plugin once it is released from here, and what its own
suite bakes through). Until it lands, the system's releases carry their
own copy at 0.1.x and this repository's line starts at 0.2.0.

## Where each spec stands

### [001 The Packer image builder is built, tested and released from this repository](001-relocate-packer-plugin/spec.md)

- complete 2026-12-10
  - drafted 2026-12-06; clarified, planned and tasks ready 2026-12-07 (54 tasks, [tasks.md](001-relocate-packer-plugin/tasks.md))
  - T001 to T045 done on `feature/001-relocate-packer-plugin`: the carried history merged as `3d19b02`, the work in seven phase commits `0ee90f9` to `975654c`, pushed 2026-12-10; `CI` run `48675952494` on `975654c` success, its acceptance tests and public-safe check both ran; quickstart Q1 to Q9 walked as written
  - the converge run of 2026-12-10, by an independent reader with each finding put to a refuter, appended T055 to T057 (two counts and a uv sentence against Constitution VIII and IX, the contract's raised floor in four spec files), all done
  - in progress (50 of 57 tasks) 2026-12-10
  - squash-merged into `develop` as `a5b1deb` on 2026-12-10, the branch kept (its last commit before the squash `7ee5ba3`, its CI run `48679931808` success); `develop`'s CI run `48680229256` success; no Publish run (no tag); Q4 walked again, the history still the kept branch's
  - merged 2026-12-10
  - released in 0.2.0: the testpypi environment and TestPyPI's trusted publisher set before the tag (US3 scenario 4 documented only); `v0.2.0` on `a5b1deb`, the cut committing nothing; `Publish` run `48682354401` success, installable; no secret on the repository or its environment; no other repository moved
  - the constitution's six conditions of done each recorded with its evidence in T054; still owed elsewhere: cs-image-system-3's own specification for the plugin leaving it, and the contract floor of the test kit it releases
