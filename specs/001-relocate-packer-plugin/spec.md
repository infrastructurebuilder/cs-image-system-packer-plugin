# Feature Specification: The Packer image builder is built, tested and released from this repository

**Feature Directory**: `specs/001-relocate-packer-plugin`

**Feature Branch**: `feature/001-relocate-packer-plugin` (from `develop`, 2026-12-06)

**Created**: 2026-12-06

**Status**: In progress (50 of 57 tasks), 2026-12-10 ([tasks.md](tasks.md); tasks ready 2026-12-07 with 54, clarified and planned the same day; the converge run of 2026-12-10 appended T055 to T057, done)

**Input**: User description: "move packer plugin from main repo to plugin repo" (the operator, 2026-12-06, for this repository)

**Users served**: a plugin author (primary: whoever maintains or forks
the Packer image builder builds, tests and releases it with no checkout
of the system's repository); operators and an adopting team, whose
Packer image builders load, validate and emit as before; the operator
who releases, who publishes the plugin by a tag with no stored token.

**Advances (GOALS.md)**: "Be entirely plugin-based": the image builder
becomes a plugin built, tested and released against nothing but the
system's published interface, as the provider families and the Okta
plugin already are, so the system's own repository comes nearer to
holding the plugin manager alone. "Manage images of target systems" is
served only by being kept working: no image is baked differently.

## Why

The Packer image builder (`cs-image-system-packer-plugin`) turns the
system's base images and instance images into Packer roots on whatever
runtime a builder is bound to. It is the one image builder the system
has. It still lives in the system's repository (cs-image-system-3,
`packages/packer-plugin`) and is released with the system, at the
system's version.

The provider families and the Okta identity plugin have left that
repository for their own (cs-image-system's specifications 005, 007 and
008). Each now builds, tests and releases against the system's
published SDK alone, and a change to the core no longer needs their
code checked out. The image builders are next: cs-image-system's
specification 018 names them as getting repositories of their own.

This repository was made for the Packer image builder and holds nothing
yet but its constitution, whose record says: "It holds nothing yet; the
Packer image builder today ships from cs-image-system-3
(`packages/packer-plugin`), and what this repository takes from it is
for its first specification to say." This is that specification.

Three things make this move unlike a family's:

- **Most of what proves the plugin is not in its package.** The package
  is small (seven modules and two test files on 2026-12-06). The
  system's shared fixture bakes through it, the shared golden holds the
  files it writes (24 on 2026-12-07: 15 Packer files and the 9 it
  stages beside them), seven of the system's test files import its
  modules, and an eighth proves its version check through the
  registry. A move that carried the package alone would leave the
  plugin with almost no proof of its own.
- **It is not an extra.** The system installs it always, pinned exactly
  at the system's version, and the docker family's tests name it the
  same way. The AWS family's, the Google Cloud family's and the Okta
  plugin's repositories each take it from the index for their tests.
  How the system installs it once it is released from here is the
  system's question, not this repository's.
- **Its name is already on the index, under every version the system
  released.** Until the system's repository lets go of it, two
  repositories publish one name, and their versions must never meet.

This specification changes this repository, and names the changes the
other repositories owe; each of those is that repository's own
specification. That is the rule the operator set for the Google Cloud
family's rename (that repository's specification 002, Clarifications,
2026-12-06: it "ends on its own side"), applied here. So this
specification is the move's first half: the plugin built, tested and
released from here. The second half, cs-image-system-3 no longer
holding it, is a specification of cs-image-system's own (FR-017).

## Clarifications

### Session 2026-12-07

- Q: How should this repository's configuration reference present the
  table of the Packer builder's fields: moved by hand as an exception
  to Constitution VIII, generated from the plugin's models with a check
  that it stays current, or left out? → A: Generated from the plugin's
  models, with a check that it stays current (FR-014, FR-003).
- Q: The feature branch is finished by a squash-merge, so `develop`
  shows the carried files as one commit. Where must their carried
  history be? → A: On the kept feature branch,
  `feature/001-relocate-packer-plugin`, which is pushed and never
  deleted (FR-002, SC-006, User Story 1 scenario 3).

## User Scenarios & Testing *(mandatory)*

### User Story 1 - The plugin builds, tests and releases from this repository (Priority: P1)

A plugin author clones this repository and, with nothing else checked
out, builds the plugin, runs its acceptance tests and cuts a release.
Everything of the system the plugin needs comes from published
releases, by the ranges the plugin declares.

**Why this priority**: this is the move. Until it holds, the repository
is empty and every other story has nothing to stand on.

**Independent Test**: a fresh clone passes its acceptance tests in an
empty environment, with nothing skipped, and its `full-test` passes at
both ends of the plugin's SDK ranges.

**Acceptance Scenarios**:

1. **Given** a fresh clone and no checkout of any other repository,
   **When** its acceptance tests run, **Then** the builder's models, the
   roots it writes for a base image and for an instance image, the order
   of its provisioners, its reading of Packer's manifest and its version
   check are all proven, the emission equals the golden, and nothing is
   skipped.
2. **Given** the ranges the plugin declares on the system's SDK,
   **When** `full-test` runs, **Then** the plugin's own tests and its
   surface check pass at the oldest and at the newest published
   releases those ranges allow.
3. **Given** a file carried from the system's repository, **When** a
   reader asks who changed a line and when, **Then** the history on
   this repository's kept branch,
   `feature/001-relocate-packer-plugin`, answers, back to the file's
   first commit there.

---

### User Story 2 - A configuration's Packer image builders behave and emit as before (Priority: P2)

An operator or an adopting team whose configuration declares Packer
image builders gets, from the plugin released here, the same loads, the
same refusals and the same files as from the copy the system released.

**Why this priority**: the plugin is part of a compiler, and its output
is its behaviour (Constitution IV). A move that changed one emitted
byte would change what every configuration bakes.

**Independent Test**: the fixture's emission by a released system with
this repository's plugin (a stubbed run of the system's test kit, and
once through its command line) equals this repository's golden; and
each golden file the builder writes has been read against the file of
the same role in the system's shared golden.

**Acceptance Scenarios**:

1. **Given** this repository's plugin installed beside a released
   system's command line and core plugins, **When** a configuration
   with a Packer image builder validates and dry-runs (the command
   line's `validate`, then its `generate`: every root written, nothing
   applied), **Then** it loads, plans its bakes and writes its roots
   as before: both commands exit 0, and the builder's files are the
   golden's.
2. **Given** a configuration that writes the builder's word bare
   (`packer`), qualified, or as one of the three older keys
   (`packer-ebs`, `packer-gce`, `packer-docker`), **When** it loads,
   **Then** each form loads as it does today, and each older key still
   gets its one line naming the replacement (a test counts that line;
   its words are not asserted, Constitution IX).
3. **Given** this repository's golden, **When** its files are compared
   with the files the same builder writes in the system's shared golden
   at the commit the move is cut from, **Then** no file differs except
   by the fixture's own names, and each such difference is recorded.

---

### User Story 3 - The operator who releases publishes the plugin by a tag, with no token (Priority: P3)

The operator cuts a release with one command and pushes its tag; this
repository's own workflow publishes the plugin to TestPyPI. The first
release from here is above every version the index holds, and the
system's releases, which keep carrying their own copy until the
system's specification lands, never collide with it.

**Why this priority**: a plugin that cannot be released from its
repository has not moved; and a release that needs a stored token, or
that could publish over the system's own, is one the operator cannot
trust.

**Independent Test**: one release cut from this repository installs
from TestPyPI, published by the workflow's own run, with no upload
token in the repository or its secrets and none used for the upload.

**Acceptance Scenarios**:

1. **Given** the index's record of who may publish the plugin names
   this repository's workflow, **When** a release's tag is pushed,
   **Then** the workflow publishes the one distribution to TestPyPI
   with no token, and one command then waits until the release installs
   from the index.
2. **Given** a version either index ever held for the plugin, **When**
   the release command is asked for it, **Then** it refuses and changes
   nothing.
3. **Given** acceptance tests that do not pass, **When** a release is
   attempted, **Then** nothing is committed, tagged or published.
4. **Given** the index's record does not yet name this repository's
   workflow, **When** a tag is pushed, **Then** the publish fails,
   nothing is published, and the release document says what the
   operator sets first.

---

### Edge Cases

- **Two repositories, one name.** From the cut until cs-image-system-3
  removes its copy, the system's releases publish the plugin at the
  system's versions (0.1.x) and this repository publishes it on its own
  line. The two lines must not meet: this repository's starts at 0.2.0,
  and its release command refuses any version either index ever held.
- **A change to the system's copy after the cut.** If cs-image-system-3
  changes `packages/packer-plugin` before it removes it (its
  specification 018, or a defect), this repository would release a
  plugin that behaves differently from the system's. Such a change is
  carried here before this repository's next release (FR-018).
- **The project already exists on the index.** No upload with a token
  is needed to create it (unlike a name new to the index); the operator
  adds this repository's workflow to the existing project's trusted
  publishers before the first tag. The system's repository stays a
  publisher of the name until it removes its copy.
- **A released system pins its own copy.** Installing a system released
  before cs-image-system's specification lands installs the 0.1.x copy,
  never this repository's release. This repository's documents must say
  so, and must not tell an operator to install the plugin by itself.
- **The other repositories' tests name the plugin below 0.2.** The AWS
  family's, the Google Cloud family's and the Okta plugin's test
  dependencies keep taking the copy released with the system until each
  widens its range. Nothing breaks; they follow when they choose.
- **The carried README links into the system's tree.** It links by
  relative path to the kit's models and the system's configuration
  reference; those links stop resolving here and are rewritten as URLs,
  or as links to this repository's own documents. Its hand-kept tables,
  counts and version numbers give way to this repository's generated
  reference and to links (Constitution VIII), and what it
  says of the system's fixture, golden and tests is rewritten to what
  is true here (FR-016).
- **The plugin needs a runtime to be shown at all.** It depends on no
  runtime and imports none, but a Packer root's source block is the
  bound runtime's answer. Its fixture therefore binds a runtime the
  tests take from the index; the plugin's own package still names none.
- **A proof that cannot come.** A case in the system's suite may prove
  the plugin only together with something that stays there (the
  engine's finalizer, the docker runtime's real bake on a daemon). Each
  such case is either rewritten here against what the index provides or
  its removal is recorded with the reason (FR-009); none is dropped
  silently.
- **No real bake.** Nothing in this repository's `test` or `full-test`
  runs `packer build` or reaches a daemon or a cloud (Constitution
  III). The real bake on a local daemon stays the system's repository's
  leg, where the docker runtime lives.
- **A fork.** Someone who forks the repository must be told what to
  change to publish under a name of their own.

## Requirements *(mandatory)*

### Functional Requirements

**What this repository holds**

- **FR-001**: The plugin's package (its sources, its own tests, its
  README and its licence) MUST live in this repository, under the same
  distribution name (`cs-image-system-packer-plugin`), import package
  (`cs_image_system.packer_plugin`), entry point and registered words
  (`packer`, and the older keys `packer-ebs`, `packer-gce` and
  `packer-docker`) as at the cut.
- **FR-002**: The move MUST be cut from one named commit of
  cs-image-system-3's `develop`, recorded in this specification's
  tasks, and the carried files MUST keep their commit history from that
  repository. That history is kept on this specification's feature
  branch, `feature/001-relocate-packer-plugin`, which MUST be pushed
  and MUST NOT be deleted; `develop`, which takes the branch by a
  squash-merge, holds the carried files as one commit.
- **FR-003**: The move MUST change no behaviour of the plugin: no field,
  word, refusal or emitted file differs from the cut. What changes is
  where the plugin lives, how it declares its dependencies, where its
  documents' links point, and the meaning of each of the builder's own
  fields written into its models so the reference can be generated
  from them (FR-014), which changes no behaviour.
- **FR-004**: Of the system, the plugin MUST depend only on the
  contract, the kit and the Terraform library it uses, each by a range
  and none by an exact version. It MUST import neither the engine nor
  another plugin, and MUST keep to the SDK's declared surfaces
  (Constitution VI).

**How it is proven here**

- **FR-005**: This repository MUST have the five lifecycle targets
  (`init`, `build`, `test`, `full-test`, `release`) and a CI job that
  runs its acceptance tests on every push to a branch and every pull
  request. A tag's push starts no second run of it: the tagged commit
  was already pushed on its branch.
- **FR-006**: The acceptance tests MUST pass from a fresh clone with no
  other repository checked out, no cloud account, no container daemon
  and no real bake, in a session where a run that collects nothing or
  skips anything fails. `full-test` MUST also run the plugin's own
  tests and its surface check at both ends of its ranges: the oldest
  and the newest published releases they allow.
- **FR-007**: The plugin's emission MUST be proven over a fixture and a
  golden of this repository's own (`tests/golden`): at least a base
  image and an instance image built from it, baked on a container
  runtime taken from the index (the docker family, which the system's
  shared suite bakes on today). That runtime, the system's command
  line and test kit, and the core plugins the fixture declares are
  dependencies of the tests alone, named apart from the plugin's own,
  so the runtime can be replaced later without touching the plugin.
- **FR-008**: Every golden file the builder writes MUST be read against
  the file of the same role in the system's shared golden at the cut,
  file by file. Each difference MUST be one of the fixture's own names
  or be explained in the record; none is accepted wholesale
  (Constitution IV).
- **FR-009**: Every proof the system's repository holds of the plugin's
  own behaviour MUST be proven here, or its removal stated and
  justified, one by one: the plugin's two test files, and each case in
  the system's suite that imports the plugin's modules (on 2026-12-06,
  ten imports in seven test files: its reading of Packer's manifest,
  its image variable, its admin-user commands, its package-source
  steps, its docker builder and model, its registration, and its
  manifest's file name), and each case that reaches a class the plugin
  registers without importing it (on 2026-12-07, one: the version
  check of the `packer` executable, which a stubbed run never
  reaches). A carried case that asserted words is rewritten to assert
  the behaviour (what is refused, what is emitted), because this
  repository's tests may not assert wording (Constitution IX); the
  system's own case keeps the words.

**Releasing**

- **FR-010**: The plugin MUST be released from this repository on a
  version line of its own, starting at 0.2.0, above every version
  either index holds for it (every 0.1.x, released with the system).
  The release command MUST refuse any version either index ever held.
- **FR-011**: Every release MUST go to TestPyPI alone until
  cs-image-system's 1.0, published by this repository's own workflow by
  trusted publishing when the release's tag is pushed. No upload token
  is stored in the repository, its secrets or its documents. Before
  the first release is published, the index's record of who may
  publish the plugin MUST name this repository's workflow; that record
  is the operator's to set.
- **FR-012**: A release MUST NOT be committed, tagged or published
  unless `full-test` passed for it.
- **FR-013**: After a tag's push, one command MUST wait until the
  release installs from the index and say so, so whoever takes the
  release next needs no rerun.

**Documents**

- **FR-014**: This repository MUST carry the plugin's documents: a
  README (what the plugin is; how it is built, tested and released),
  the reference for the Packer builder's own fields
  (`docs/CONFIGURATION.md`), which becomes the one source for them and
  whose table of those fields (each one's name, type, default and
  meaning) is generated from the plugin's models by a lifecycle command,
  with `just test` failing whenever the page and the models differ
  (Constitution VIII), and
  the release document (`docs/RELEASING.md`), which says how a release
  is cut, how the trusted publisher is set, in what order, and what a
  fork changes to publish under a name of its own. Everything else of
  the system is linked by URL to cs-image-system's documents; no link
  in this repository's documents may leave it by a relative path.
- **FR-015**: Where this repository's documents tell a reader how the
  plugin is installed, they MUST say what is true at the plugin's
  release: an operator does not install it by itself, the system
  installs it; and a system released before cs-image-system's own
  specification lands installs the copy released with that system.
- **FR-016**: Every statement in this repository that the move makes
  false MUST be corrected. The constitution's statements that the
  repository is empty (in its constraints and in its workflow) are
  among them; correcting them is a wording amendment (1.0.0 to 1.0.1)
  that changes no principle, is recorded in the constitution's own
  record of amendments, and MUST have the operator's approval before it
  is made (Governance); if the operator declines it, those statements
  stand and are recorded as the operator's choice. The specifications
  index's opening is another; so are the carried README's statements
  of where its fixture, its golden and its tests are.

**The system and the other repositories**

- **FR-017**: cs-image-system's side is not this specification's work.
  cs-image-system-3 no longer holding the plugin (its package, its
  place in the workspace, the system's exact pin on it, the docker
  family's test dependency on it, its publishing of it, the tests that
  import its modules, and every document there that names it: about two
  dozen files outside the package on 2026-12-06) is a specification of
  cs-image-system's own. So are the two questions only that repository
  can answer: how the system installs the plugin once it is released
  from here (always, by a range on this repository's releases, or as an
  extra), and what its own suite bakes through (this repository's
  release, from the index, or a stand-in of its own). This
  specification MUST name that change in its plan's list of the
  statements it makes false, and MUST NOT wait for it.
- **FR-018**: From the cut until cs-image-system-3 removes its copy, a
  change that repository makes to its copy MUST be carried here, with
  its history, before this repository's next release. A commit there
  that moves only the copy's version or its pins on the system's own
  packages (for example that repository's release commits) is recorded and not
  carried: this repository's manifest states its own version and
  ranges. A change found while this specification is open is carried
  on this specification's kept branch, as tasks appended to its
  `tasks.md`, with the converge run repeated; one found later is a
  specification of its own. A change made here is not carried back.
- **FR-019**: The other repositories' changes are theirs, each named in
  this specification's plan: the AWS family's, the Google Cloud
  family's and the Okta plugin's test dependencies, which name the
  plugin below 0.2; the reference configuration and the starters, which
  take the plugin through the system's release and change nothing until
  the system does. This specification MUST NOT change any of them.

### Key Entities

- **The Packer image builder (the plugin)**: one distribution,
  `cs-image-system-packer-plugin` (`cs_image_system.packer_plugin`):
  the `packer` image builder, its three older keys, and the version
  check of the `packer` executable.
- **This repository**:
  `infrastructurebuilder/cs-image-system-packer-plugin`, the plugin's
  home once this specification is done.
- **The cut**: the one commit of cs-image-system-3's `develop` the
  plugin's files and their history are taken from.
- **The system's copy**: `packages/packer-plugin` in cs-image-system-3,
  released with the system at 0.1.x until that repository removes it.
- **The fixture and the golden**: this repository's own small
  configuration and the files the plugin emits for it, byte for byte.
- **The shared golden**: cs-image-system-3's golden for its shared
  fixture, the reference this repository's golden is read against.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A fresh clone of this repository passes its acceptance
  tests in an empty environment (no other repository, no cloud account,
  no container daemon) with zero tests skipped, and `full-test` passes
  at both ends of the plugin's SDK ranges.
- **SC-002**: The fixture's emission equals the golden byte for byte,
  and every golden file the builder writes has a record of being read
  against the shared golden: zero unexplained differences.
- **SC-003**: Every proof FR-009 lists (the two test files, the ten
  imports and the version check) has a passing test here or a recorded
  reason for its removal: zero unaccounted.
- **SC-004**: One release, 0.2.0, is published from this repository to
  TestPyPI by its workflow with no upload token anywhere, installs from
  the index, and every run the release started passed.
- **SC-005**: That release is cut without a change to any other
  repository: cs-image-system-3, the two families, the Okta plugin, the
  reference configuration and the starters are as they were.
- **SC-006**: On the kept feature branch, as origin holds it, every
  carried file's history reaches back to its first commit in the
  system's repository.
- **SC-007**: Zero links in this repository's documents leave it by a
  relative path; the configuration reference's field table has zero
  differences from what the plugin's models generate; every statement
  the plan lists as made false here is corrected, or recorded as
  declined by the operator (FR-016), and every one owed
  elsewhere is named with its repository.

## Assumptions

- **It ends on its own side.** By the operator's answer for the Google
  Cloud family's rename (2026-12-06), applied here without being asked
  again: this specification is complete when the plugin is built,
  tested and released from this repository. The plugin leaving
  cs-image-system-3 is that repository's specification, and the
  criteria that need it (an installed system carrying this
  repository's release; the reference configuration's drift check with
  it) are stated there.
- **Nothing is renamed.** The distribution, the import package, the
  entry point, the registered words and their namespace are as at the
  cut, so a configuration and the index see the same names.
- **The line starts at 0.2.0**, as the AWS family's and the Okta
  plugin's did when they left, and moves by its third number after.
  Starting above the system's line is what keeps the two repositories'
  releases apart while both publish the name.
- **The three older keys move as they are.** They were kept "for one
  release"; ending them is a change of behaviour and a later
  specification of this repository.
- **The order with cs-image-system's specification 018 is free.** The
  plugin moves as it stands at the cut. If 018 has landed, it moves as
  018 left it; if not, the plugin's later use of 018's image kind is a
  specification of this repository, and a change 018 makes to the
  system's copy after the cut is carried here (FR-018). 2026-12-10:
  018 has landed (released in 0.1.22.dev1), so the plugin moves as
  018 left it; 018 changed none of the plugin's sources, only the
  docker family's layout, which this repository's tests take from the
  index.
- **The fixture's groups and users are the core's POSIX identity's**,
  as the families' fixtures are, so the tests need no identity plugin
  beyond the core's.
- **No live bake is needed.** The move changes no behaviour, so no bake
  on a cloud runtime or a daemon runs for it (Constitution III and the
  constraint on live bakes).
- **The index's settings are the operator's.** Adding this repository's
  workflow to the project's trusted publishers, and later removing
  cs-image-system-3's, are done by the operator alone.
- **PyPI is untouched.** It keeps the versions it has; nothing is
  published there until cs-image-system's 1.0.
- **The interval is meant to be short.** cs-image-system's own
  specification is expected to follow this repository's first release,
  so the plugin does not live in two repositories for long.
