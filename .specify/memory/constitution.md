<!--
Sync Impact Report (the amendments' record)

Version change: 1.0.0 -> 1.0.1 (PATCH: wording; no principle changed)
Amended: 2026-12-10, by the operator, with specification 001
  (specs/001-relocate-packer-plugin).
Changed: three statements the move made false. The record of 1.0.0
  below says the repository holds nothing yet; it now holds the Packer
  image builder (`packages/packer-plugin`), with its fixture, golden,
  tests and release tooling, brought from cs-image-system-3 by
  specification 001. Additional Constraints: the `Justfile` exists.
  Development Workflow: a specification describes changes only.
Templates: not modified.

Version change: none -> 1.0.0
Ratified: 2026-12-06, by the operator ("setup cs-image-system-mkosi-plugin and cs-image-system-packer-plugin as speckit-enabled projects just like the others in this workspace").
Source: cs-image-system's constitution 1.4.0 (cs-image-system-3,
  .specify/memory/constitution.md), carried over in the shape the Google
  Cloud family's repository and the AWS family's repository took it:
  its users, principles, constraints, workflow and governance, fitted to
  one image builder plugin; where this file is silent, that one holds
  (Governance). It holds nothing yet; the Packer image builder today ships from cs-image-system-3 (`packages/packer-plugin`), and what this repository takes from it is for its first specification to say.
Sections: Users; Core Principles I-X; Additional Constraints; Development
  Workflow; Governance.
Templates: plan, spec and tasks templates read this file at run time and
  were not modified.
Deferred items: none.
-->

# cs-image-system-packer-plugin Constitution

## Users

Every specification names which of these it serves.

- **Operators** declare Packer image builders, and the base and
  instance images they bake, in a configuration, and keep them working
  through its CI.
- **An adopting team** starts a configuration repository whose images
  are baked with Packer, and runs the system itself.
- **A plugin author** maintains this plugin, or forks it, and writes it
  against the published kit.
- **Modellers and scientists** are served at one remove: they log into
  machines started from the images this plugin bakes, and never touch it.

## Core Principles

### I. Purpose first

The plugin exists so that the system's images can be baked with
Packer, correctly and on the record.
Every specification MUST name the user it serves from the list above.
Work that serves none of them MUST state its reason in its
specification.

The system's founding requirements are cs-image-system's
[GOALS.md](https://github.com/infrastructurebuilder/cs-image-system-3/blob/develop/GOALS.md).
Every specification MUST name the `GOALS.md` requirement it advances,
or say that it advances none and why, as a header line after **Users
served**: `**Advances (GOALS.md)**: <requirement>` or
`**Advances (GOALS.md)**: none: <why>`.

Rationale: a named user and a named requirement keep work pointed at
the payload, an image correct for a given HPC model.

### II. Acceptance is executable

Every specification MUST end in a command or CI job that passes or
fails. A review, a reading or a document is not acceptance. A skipped
check is a failed check: no gate may report success when a leg it
depends on did not run.

Rationale: a gate that skipped and passed lets a release through
unproven.

### III. Nothing irreversible by default

A run is a dry run unless told otherwise. No test, tool or job of this
repository may run a real bake on a runtime or create anything in a
cloud account, except the live tests a specification names and the
operator runs by hand, which remove what they create.

Rationale: a bake on a cloud runtime costs the operator's own money, and
an image or a machine left behind keeps costing it.

### IV. The emission is the contract with the past

Generated output for the plugin's fixture MUST be byte-identical to its
golden (`tests/golden`) unless the change says it moves. A moved golden
MUST be read file by file, never accepted wholesale.

Rationale: the plugin is part of a compiler; its output is its
behaviour.

### V. Public by construction

Everything in this repository MUST be safe for the open internet. A
credential is never written to a file, a log or an output; the tests use
dummies, and a secret a workflow needs comes from the platform, never
from the tree.

Rationale: the repository is public, and so are the configuration
repositories the plugin writes into.

### VI. Layers point one way and plugins do not interfere

The plugin depends only on the system's published SDK (the contract and
the kit, and the Terraform libraries if it needs them), by range, and
MUST keep to its declared surfaces (its surface check). It MUST NOT
import the engine or another plugin. Installing, loading or testing the
plugin MUST NOT change the behaviour of another.

Rationale: a plugin that reaches past the SDK breaks on the system's
next release.

### VII. A budget, and subtraction preferred

Every plan MUST state its expected effect on source lines, test count
and the public surface the plugin uses. Growth in any of them MUST carry
a reason written in the plan. Deleting is a first-class outcome and
needs no further justification.

Rationale: what is not there cannot break.

### VIII. One source per fact

Counts, field tables and version numbers in documents MUST be generated
from the code or be absent. A fact is stated in one owning place and
linked from the others: the plugin's fields are this repository's
`docs/CONFIGURATION.md`, its releasing is `docs/RELEASING.md` (once
they exist);
everything else of the system is cs-image-system's own documents,
linked by URL.

Rationale: hand-kept facts drift, and a fact kept in two repositories
drifts twice.

### IX. Tests guard behaviour or architecture

A test MUST NOT assert wording, naming, ordering or the prose of a
document. A test that asserts a property of the repository itself is
allowed only when it holds an architectural invariant of Principle VI or
a safety invariant of Principles III to V, or when it runs one of the
repository's own release or publish commands, as the release would run
it but sending nothing anywhere, to show the command is accepted.

Rationale: tests of form fail legitimate refactors and catch no defect a
user would meet; a release command runs for real only when a release
already depends on it.

### X. What a change makes false is part of the change

Every plan MUST list the statements elsewhere that the change makes
untrue (this repository's documents, cs-image-system's documents and
starters that describe the plugin, the reference configuration), and the
change MUST correct them, or name the change in the other repository
that will.

Rationale: a plugin in its own repository is described in two places,
and each change opens a seam between them.

## Additional Constraints

- The `Justfile` is the single entry point: `init`, `build`, `test`,
  `full-test`, `release`. `just test` is the local acceptance bar; lint,
  the type check (zero errors), the surface check and the tests all
  block. `just full-test` runs before a release. The `Justfile` is at
  the repository's root.
- Python runs through `uv run python`.
- Everything of the system comes from the package index, by range.
  Nothing here reads another repository's checkout.
- Every release goes to TestPyPI until cs-image-system's 1.0, published
  by trusted publishing from the repository's own workflow; no upload
  token is stored in the repository or its secrets. A project new to the
  index is created by the operator's own token upload, then given its
  trusted publisher (`docs/RELEASING.md`).
- A bake on a cloud runtime spends the operator's own money. No live
  bake runs unless a change could break what a bake does, and whatever it
  stands up is removed.
- Live testing, when a specification needs it, uses the
  `cs-image-system-testconfig` repository as its configuration,
  read-only. Fast and local tests use the plugin's fixture.

## Development Workflow

- Work is specified with Spec Kit: a specification (what and why, for a
  named user), then a plan, tasks, implementation and convergence.
- A specification describes changes only.
- One feature branch per specification, `feature/<name>` from `develop`,
  finished by a squash-merge with the branch kept. Nothing is committed
  to `main` directly. Nothing is committed or pushed unless the operator
  asks.
- A specification is **done** when all of the following hold, each shown
  by a command or a record, not by a reading:
  1. Every task in its `tasks.md` is checked, and each has a record of
     what was done and the evidence (a commit, a run, a count).
  2. `/speckit-converge` was run after the last implementation and
     appended nothing, or every task it appended is itself done.
  3. The acceptance it ends in (Principle II) was run at the end and
     passed: its quickstart walked step by step, each result recorded.
  4. Its branch is squash-merged into `develop`, the branch kept.
  5. When its plan names a release, that release is published and every
     run it started passed. When the plan names none, a release that
     carries the specification is still preferred where one is possible;
     if none is cut, the records say why.
  6. Its `spec.md` status line and its row in `specs/README.md` say
     **complete**, with the date.

  Until all six hold, a specification is **in progress**; one that is
  merged but not yet done is **merged**. A step that does not apply is
  named as not applying in its tasks' records rather than left out.

  Rationale: a merge proves the code moved, not that the user was
  served.
- A defect that does not block a named user waits until its code is
  touched for another reason.

## Governance

This constitution is derived from cs-image-system's constitution
(1.4.0). Where this one is silent, that one holds; where they disagree,
this one holds for this repository, and the difference is named in an
amendment.

- **Amendment.** The operator amends the constitution. Each amendment is
  recorded with a version bump: MAJOR when a principle is removed or
  redefined, MINOR when a principle or section is added or materially
  expanded, PATCH for wording.
- **Compliance.** Every plan carries a constitution check against
  Principles I to X. A violation MUST be justified in the plan's
  complexity section, or the plan changes.
- **Review.** A specification is reviewed against Principles I and II
  before it is planned: it names its user and its requirement, and ends
  in an executable acceptance.

**Version**: 1.0.1 | **Ratified**: 2026-12-06 | **Last Amended**: 2026-12-10
