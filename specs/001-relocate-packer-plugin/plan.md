# Implementation Plan: The Packer image builder is built, tested and released from this repository

**Branch**: `feature/001-relocate-packer-plugin` | **Date**: 2026-12-07 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/001-relocate-packer-plugin/spec.md`

## Summary

Carry `packages/packer-plugin` out of cs-image-system-3 ("HERE") with
its 100 commits of history, cut at HERE's release `v0.1.22.dev1`
(`d3e539f1`), into this repository at the same path, changing no
behaviour: the only source change is a written meaning on each field
the builder declares, from which the configuration reference's field
table is generated (clarified 2026-12-07). Around it, build the Okta
plugin's single-plugin repository shape: a never-published workspace
root, the `Justfile`'s five targets, `ci.yml` on every push and pull
request, `publish.yml` by trusted publishing, the release tooling and
its tests, and the two documents. The plugin's exact pins on the kit and the Terraform
library become ranges from the cut's versions. Its proof here is a
fixture copied from HERE's shared fixture's Packer entries, baked on
the docker family taken from the index for the tests alone, with a
golden of its own read file by file against HERE's 24 files of the
same builder, and the eleven proofs HERE's suite holds (ten that
import the plugin's modules and one, the version check, that reaches
it through the registry), each carried or rewritten. The first
release is 0.2.0 to TestPyPI, published by this
repository's own workflow after the operator names it a trusted
publisher. Nothing in any other repository changes; HERE's side is its
own specification.

Research: [research.md](research.md). Design:
[data-model.md](data-model.md), [contracts/](contracts/),
[quickstart.md](quickstart.md).

## Technical Context

**Language/Version**: Python 3.13 (`requires-python = ">=3.13"`, as at the cut)

**Primary Dependencies**: the plugin: `cs-image-system-contract>=0.5.8,<0.6` (floor raised at T023),
`cs-image-system-base>=0.2.11,<0.3`, `cs-image-system-hashicorp-utils>=0.2.8,<0.3`,
Jinja2, python-hcl2, pydantic, PyYAML (research
[R4](research.md#r4-the-plugins-own-dependencies)). The tests alone:
the system's command line and test kit, the docker family and the
core plugins the fixture declares, `>=0.1.22.dev1,<0.2`, from TestPyPI
(research [R5](research.md#r5-what-the-tests-take-from-the-index)).
Tooling: uv, just, hatchling, ruff, pyright, reuse, bump-my-version,
`git filter-repo` through `uvx` (once, for the cut).

**Storage**: files: the fixture (`tests/fixture`) and the golden (`tests/golden`)

**Testing**: pytest under the system kit's strict session (a run that
collects nothing or skips anything fails); ruff; pyright standard,
zero errors; the kit's surface check; `reuse lint`

**Target Platform**: the operator's local machine (macOS) and GitHub
Actions `ubuntu-24.04`; no Packer binary, daemon or cloud anywhere in
`test` or `full-test`

**Project Type**: a library (one plugin distribution) in a uv workspace

**Performance Goals**: none beyond the siblings' (about two minutes
for `just test`); this repository's figures are recorded at their
first runs

**Constraints**: the sources byte-identical to the cut except the
meanings of the builder's own fields (FR-003, FR-014);
nothing reads another repository's checkout; TestPyPI alone, by
trusted publishing, no token anywhere; no version either index ever
held; no change to any other repository (SC-005)

**Scale/Scope**: 7 modules, 1,482 source lines; 2 test files, 6 cases;
11 proofs carried from HERE's 8 test files; 24 golden files read
against HERE's

No item is left as NEEDS CLARIFICATION.

## Constitution Check

*GATE: passed before Phase 0; re-checked after Phase 1 (below), still
passing.* Constitution 1.0.0.

| Principle | Holds? | How |
| --- | --- | --- |
| I. Purpose first | yes | The spec names its users (a plugin author; operators and an adopting team; the operator who releases) and its `GOALS.md` line ("Be entirely plugin-based"). |
| II. Acceptance is executable | yes | The spec ends in `just test` and `just full-test` from a fresh clone, a green Publish run and `just published 0.2.0`; [quickstart.md](quickstart.md) walks them, each result recorded. The strict session makes a skip a failure. |
| III. Nothing irreversible by default | yes | No test or leg runs `packer build`, reaches a daemon or a cloud: the kit's `stub_core` turns a run's version check off, and the daemon is the docker family's published stub. The plugin's own version checker is proven apart, over a fake `packer` on the test's own path (research [R7](research.md#r7-every-proof-here-holds-of-the-plugin-fr-009), row 11). The release's dry form changes nothing. |
| IV. The emission is the contract with the past | yes | `tests/golden` pins the fixture's whole emission; its builder files are read one by one against HERE's (research [R6](research.md#r6-the-fixture-the-golden-and-the-read-against-the-shared-golden)), each difference recorded. |
| V. Public by construction | yes | No token is stored or read (the release script has no upload path); the fixture's identity and personas are dummies; `just public-safe` runs in CI. |
| VI. Layers point one way | yes | The plugin depends on the contract, kit and Terraform library by range and imports nothing else of the system; the surface check and `test_keeps_to_the_surface.py` hold it. The runtime and the CLI are named only in the tests' groups. |
| VII. A budget | yes | [Below](#budget-principle-vii). |
| VIII. One source per fact | yes | `docs/CONFIGURATION.md`'s table of the builder's own fields is generated from the plugin's models by `just docs-fields`, and `just test` fails when the page and the models differ (clarified 2026-12-07; research [R12](research.md#r12-the-documents)). The carried README keeps no hand-kept table of facts, no count and no version number: its tables of fields, service keys, image fields, Packer variables and the AWS family's golden files give way to generated pages and links, and its failures table keeps placeholders (T038). No version number is written by hand in `docs/` or the README: `docs/RELEASING.md` tells the two version lines apart in words, writes its commands with `<version>`, and sends a reader who needs a number to the plugin's manifest and the index's project page. One exception is tracked [below](#complexity-tracking): the builder's fields are described in two repositories until cs-image-system's own specification lands. |
| IX. Tests guard behaviour or architecture | yes | The carried cases test behaviour, and a carried case that asserted words is rewritten to assert the behaviour instead (research [R7](research.md#r7-every-proof-here-holds-of-the-plugin-fr-009), rows 1 and 2; the release tooling's cases, T019 and T031): what is refused and with what exception or exit code, what is emitted, what state is left. The order of the provisioners a root emits is emitted behaviour, not the ordering IX forbids (`test_block_ordering.py`; row 10). The repository-property tests are the surface test (VI), the index-pins test (VI and V: no name served from the wrong index), `test_golden.py`'s second case (III: the fixture bakes on a stubbed container runtime and nothing else, so no test can reach a cloud) and the release tooling's tests, which run the release and publish commands sending nothing (allowed by IX's last clause). The link check is a quickstart step, not a test (research [R12](research.md#r12-the-documents)). |
| X. What a change makes false | yes | [Below](#statements-this-change-makes-false-principle-x). |

Additional constraints: the `Justfile` is added with its five targets;
Python runs through `uv run`; everything of the system comes from the
index by range; TestPyPI by trusted publishing, and the project already
exists, so no token upload; no live bake (none is needed: no behaviour
changes); live testing is not used.

Workflow: one feature branch from `develop`, squash-merged with the
branch kept; the six conditions of done (below).

### Budget (Principle VII)

| Measure | At the cut (HERE) | After this plan (here) | Why | Actual (T043, 2026-12-10) |
| --- | --- | --- | --- | --- |
| Plugin source lines | 1,482 | 1,482 plus one meaning per field the builder declares itself (a handful of lines in `packer_models.py`) | FR-003 and FR-014 (clarified 2026-12-07): the meanings are what the reference is generated from; they change no behaviour, and nothing else in the sources moves. | 1,483: the one `#:` line of T036 (the builder declares one field of its own, `required_plugins`); nothing else moved (T041) |
| Generator of the field table | none | `scripts/docs-fields`, about 100 lines | VIII: the table is generated, not kept by hand; `just docs-fields check` holds the page to the models inside `just test`. | `scripts/docs-fields`, 152 lines. Grew beyond about 100: the meanings are parsed from the `#:` lines by `ast` with their line spans, the entry's own four fields carry their meanings beside the script, and the `check` mode refuses with its own exit codes |
| Plugin modules | 7 | 7 | unchanged | 7 |
| Plugin's own test files and cases | 2 files, 6 cases | 3 files, 8 cases | `test_keeps_to_the_surface.py` added (2 cases): the surface check over the tests, as every plugin repository has it (VI). | 3 files, 8 cases |
| Repository tests (`tests/`) | none here | the golden and the command line (3 cases), the eleven carried proofs (about 14 cases, some parametrized), the word forms (5 or more), the release tooling (about 45 cases, carried from the Okta repository, their word assertions rewritten) | The carried proofs leave HERE's suite when cs-image-system's own specification removes them, so the system as a whole does not grow; the tooling tests are what a release from a repository of its own needs, and are the Okta repository's, renamed. | the golden and the command line 3; the carried proofs 22 (`test_bake_provisioners.py` 5, `test_docker_builds.py` 4, `test_packer_variables.py` 4, `test_version_check.py` 3, `test_words.py` 6, the word forms among them); the release tooling 57 (`test_installable.py` 39, `test_index_pins.py` 3, `test_publish_commands_parse.py` 1, `test_release_refuses_a_held_version.py` 14). Grew beyond the estimates: the proofs are parametrized over both lifecycles and every word, and the tooling cases are the Okta repository's whole set (T030, T019, T031) |
| Tooling lines (scripts, workflows, harness) | none here | about 700 (`installable` 193, `release` about 190, `full-test-legs` about 100, workflows about 140, harness and regen about 80) | A repository that releases needs them; each is the Okta repository's, with its names changed and its token path removed. | 1,103: `installable` 193, `release` 193, `full-test-legs` 181, workflows 112, `harness.py` 164, `regen_golden.py` 47, `conftest.py` 61, `docs-fields` 152. Grew beyond about 700: `full-test-legs` reads the low end from the `dev` and `index-pins` groups and installs wheels only (T023, the PyYAML build and the contract floor), and the harness keeps the names of HERE's shared harness so each carried case reads as it did there (T012); `conftest.py` and `docs-fields` were not in the estimate |
| Public surface the plugin uses | contract, kit, Terraform library (35 import lines, 4 of them type-only) | the same 35 | unchanged; the surface check is the evidence | the same: 35 import lines of the system's packages, identical file by file to the cut's (14 kit, 17 contract, 4 Terraform library by statement; T041's source diff touches none); the surface check passes |
| Dependencies of the plugin | 7 | 7 | two exact pins become ranges | 7; the two exact pins are ranges, and the contract's floor rose to 0.5.8 (T023) |

### Statements this change makes false (Principle X)

**Here, corrected by this specification:**

| Where | Statement | Correction |
| --- | --- | --- |
| `.specify/memory/constitution.md`, Additional Constraints | "The repository has no code yet; the first specification that adds some adds the `Justfile`." | Amendment 1.0.1, **on the operator's approval only** (FR-016; research [R13](research.md#r13-the-constitutions-wording-amendment-fr-016)) |
| the same, Development Workflow | "The repository starts empty, so its first specification describes what it holds." | the same amendment |
| the same, Sync Impact Report | "It holds nothing yet; the Packer image builder today ships from cs-image-system-3 ..." | the 1.0.1 entry says what changed; the 1.0.0 record stays as it was |
| `specs/README.md`, opening | "The repository starts empty: its first specification, 001, says what it holds." | rewritten with the row's state |
| `packages/packer-plugin/README.md` (carried; line numbers are the cut's) | 44 relative links into HERE's tree | URLs on HERE's `develop`, or links to this repository's own documents (T038; research [R12](research.md#r12-the-documents)) |
| the same, "Configuration reference" (line 524), the table under it of the builder's Packer variables (557), the tables of service keys (33 to 38), of the image fields the builder reads (130 to 142) and of the AWS family's golden files (294 to 301, 312 to 319), and the counts and version numbers it states (T038) | tables, counts and version numbers kept by hand, of facts the models, the emission and other repositories hold (Principle VIII) | removed: a link to `docs/CONFIGURATION.md`, a pointer to the README's own sentence about the variables (line 110) and the golden's `*-vars.pkr.hcl`, a sentence linking `main.py`, links by URL to HERE's reference and to the AWS family's folders; counts dropped or the things named; version numbers written `<version>` or `<requirement>`, or linked; the failures table (881 to 907) kept, with placeholders |
| the same, lines 442 to 446, 846 to 850 and 883 | the fixture's `packer` requirement is `>=1.14, <1.15`, "the floor CI's runners run inside"; "CI bakes with the latest inside it"; "CI symlinks into `/usr/local/bin`" (this repository's CI runs no Packer) | this repository's CI runs no Packer; the requirement is linked to `tests/fixture/cfg/executables.yml`; the CI that bakes named by URL, or the phrase dropped with its reason recorded |
| the same, lines 283 to 287 and 329 to 331 | "This repository's shared golden, under `tests/fixtures/golden/generated`, holds the docker bakes alone (`pckr-docker`), since the AWS family moved"; "this repository's fixture, since the AWS family moved, holds `pckr-docker` alone, in `tests/fixtures/config/cfg/image-builders.yml`" | `tests/golden/generated` and `tests/fixture/cfg/image-builders.yml`, and what each holds here |
| the same, lines 780 to 787 and 951 | "The repository's tests cover the emission itself: the golden tree under `tests/fixtures/golden/generated` ..., the assertion enforcement, the local bundle, the GCE parity, and the encrypted-key emission"; "Tests: `tests/` -- block ordering and manifest parsing" | what `tests/` proves here (the golden, the proofs of research [R7](research.md#r7-every-proof-here-holds-of-the-plugin-fr-009), the surface); for the assertion enforcement, the local bundle and the GCE parity, the repository whose tests prove each, by URL, or the phrase dropped with its reason recorded |
| the same, throughout | nothing says how the plugin is built, tested, installed or released: at the cut the system's repository did all four | one paragraph: the five `just` targets, `docs/RELEASING.md`, and FR-015's install words; no version number in it |
| `packages/packer-plugin/pyproject.toml` (carried) | `[project.urls]` naming HERE; exact pins; version 0.1.22.dev1 | this repository; ranges; 0.2.0 |

**In cs-image-system-3, owed by its own specification (FR-017), not
made here** (measured at `df272dba`: 26 files outside the package name
it):

- the package itself, `packages/packer-plugin/`;
- `pyproject.toml`: the `cs-image-system` meta-package's exact pin
  (line 34), the workspace source (120), `testpaths` (232) and the
  pyright paths (255, 362), lines as at the cut;
- `packages/docker-plugin/pyproject.toml`: the `test` extra's exact pin
  (line 41);
- the release script's test (`tests/test_release_script.py`), which
  names the plugin among what HERE publishes (the script itself,
  `scripts/release.py`, names no package); and HERE's trusted
  publisher on the TestPyPI project;
- the seven test files with the ten imports (research
  [R7](research.md#r7-every-proof-here-holds-of-the-plugin-fr-009)),
  `tests/test_docs_examples.py`, and
  `packages/hashicorp-utils/tests/test_agreement_is_scoped.py`;
- `tests/test_version_checks.py`: its `packer` entries, which pass
  only while the plugin is installed (R7 row 11). It is not among the
  26, because it names the tool and not the package;
- `Justfile` (the docker bake legs that bake through the plugin),
  `.vscode/settings.json`;
- documents: `README.md`, `docs/CONFIGURATION.md` (section 6, which
  then links to this repository's `docs/CONFIGURATION.md` as its one
  source), `docs/DAILY_DRIVER.md`, `docs/INCIDENTS.md`,
  `docs/OPERATIONS.md`, `docs/PLUGINS.md`, `docs/WRITING_A_PROVIDER.md`,
  and the READMEs of `ansible-plugin`, `base`, `bash-mod-plugin`,
  `docker-plugin` and `hashicorp-utils`;
- the two questions only HERE answers: how the system installs the
  plugin once it is released from here, and what its own suite bakes
  through.

Until that specification lands, the Packer builder's fields are
described both in HERE's `docs/CONFIGURATION.md` section 6 and in this
repository's; HERE's copy stays true, because the plugin's behaviour
does not change. That is one fact in two repositories, against
Principle VIII, for as long as it lasts:
[Complexity Tracking](#complexity-tracking) records it.

**Elsewhere, each that repository's own (FR-019), none false today:**

- the Google Cloud family's, the AWS family's and the Okta plugin's
  `dev` groups name the plugin `>=0.1.1x.dev1,<0.2`: still true (they
  take HERE's copy); each widens its range when it chooses;
- the reference configuration (`cs-image-system-testconfig`) and the
  starters take the plugin through the system's release: nothing
  changes until the system's does.

## Project Structure

### Documentation (this feature)

```text
specs/001-relocate-packer-plugin/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0
├── data-model.md        # Phase 1
├── quickstart.md        # Phase 1
├── contracts/
│   ├── lifecycle.md     # the Justfile's commands, the release, CI
│   └── plugin-surface.md  # the names kept, what the plugin may import
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks, not this command
```

### Source Code (repository root)

```text
.github/workflows/
├── ci.yml                      # every push and pull request: init, test, public-safe
└── publish.yml                 # a v* tag: build, uv publish --index testpypi (trusted)
Justfile                        # init build test full-test release, and the helpers
pyproject.toml                  # the workspace root, never published; dev and index-pins groups
uv.lock
REUSE.toml                      # exists; already declares tests/fixture and tests/golden
docs/
├── CONFIGURATION.md            # the Packer builder's own fields: the one source
└── RELEASING.md                # the release, the operator's settings, the FR-018 check, a fork
packages/packer-plugin/         # carried with its history (R2)
├── LICENSE
├── README.md                   # links rewritten; install words (FR-015)
├── pyproject.toml              # 0.2.0; ranges; urls here
├── src/cs_image_system/packer_plugin/   # 7 modules; only the fields' meanings added (FR-014)
└── tests/
    ├── test_block_ordering.py           # carried
    ├── test_manifest_parsing.py         # carried
    └── test_keeps_to_the_surface.py     # new (VI)
scripts/
├── installable                 # the Okta repository's, names changed
├── release                     # the Okta repository's, names changed, no upload path
├── full-test-legs              # the Okta repository's low and high legs, no starter leg
└── docs-fields                 # writes, or with `check` compares, docs/CONFIGURATION.md's field table
tests/
├── conftest.py                 # fixture_run, golden_dir
├── harness.py                  # FixtureRun over tests/fixture, the docker family's stubs
├── regen_golden.py             # just golden-regen
├── fixture/                    # from HERE's shared fixture's Packer entries (R6)
├── golden/                     # the whole emission
├── test_golden.py              # the emission; the command line (US2 scenario 1)
├── test_words.py               # R7 rows 8-9; US2 scenario 2
├── test_version_check.py       # R7 row 11
├── test_docker_builds.py       # R7 rows 3, 5, 6, 7
├── test_packer_variables.py    # R7 rows 1, 2
├── test_bake_provisioners.py   # R7 rows 4, 10
└── tooling/
    ├── test_index_pins.py
    ├── test_installable.py             # scripts/installable's cases alone
    ├── test_publish_commands_parse.py
    └── test_release_refuses_a_held_version.py   # every case that loads scripts/release
```

**Structure Decision**: the Okta plugin's single-plugin workspace
(research [R3](research.md#r3-the-repositorys-shape)), with one suite
at `tests/` instead of Okta's `tests/instance/`, at the paths the
constitution and `REUSE.toml` already name.

## Order of the work

1. **The cut and the history** (R1, R2): filter HERE's clone at the
   cut, merge into the feature branch; record the cut.
2. **The workspace** (R3 to R5): root manifest, the plugin's manifest
   changes, `Justfile`, `uv.lock`; `just init` and the plugin's own six
   cases green.
3. **The fixture and golden** (R6): `tests/fixture`, harness,
   `just golden-regen`, `test_golden.py`; the 24-file read (Q3)
   recorded.
4. **The proofs** (R7): the five test files; eleven of eleven rows
   proven.
5. **The surface and tooling tests**, `just test` and `just full-test`
   green.
6. **The documents** (R12), the field table generated and its check
   in `just test`, and the statements made false here; the
   amendment drafted and **asked** (R13).
7. **The proofs on the branch and the merge**: the branch committed
   and pushed, its CI green, the quickstart's Q1 to Q9 walked (Q0 was
   walked before the work began),
   `/speckit-converge`, then the squash-merge into `develop` with the
   branch kept. The squash leaves `develop` with one commit for the
   carried files: their history is the kept branch's (clarified
   2026-12-07), so Q4 is walked once more after the merge.
8. **After the merge, the release** (R9), as the Google Cloud family's
   and the Okta plugin's releases were cut: the operator's two
   settings (Q10), the check of R11 once more, 0.2.0 cut from a clean
   `develop`, pushed, published, installable (Q11, Q12), the other
   repositories unmoved (Q13); the records on the kept branch once it
   has taken `develop`; the six conditions.

Steps 1 to 6 change only this repository's feature branch. The
history's merge commit (step 1), every other commit and push, the
squash-merge, the release's cut and pushes, and the amendment each
wait for the operator's word.

## Decisions this plan leaves to the operator

Each is asked on its own when its task is reached, with a default:

- **The constitution's wording amendment 1.0.1** (FR-016). Default:
  make it as research R13 drafts it.
- **Whether US3 scenario 4 is observed** (T049): a tag pushed before
  the index trusts this repository's workflow publishes nothing.
  Default: it is not run on purpose; the settings are made before the
  first tag, and the scenario stays documented in `docs/RELEASING.md`.
- **The two index settings** (Q10): the `testpypi` environment on this
  repository and the trusted publisher on TestPyPI. Default: the
  operator makes both; if asked, the environment can be created with
  `gh api` on the operator's word, the TestPyPI setting only in the
  operator's browser.
- **The release's cut and its pushes** (Q11), and before them the
  commits, the push of the branch and the squash-merge.

## Complexity Tracking

| Violation | Why needed | Simpler alternative rejected because |
| --- | --- | --- |
| Principle VIII, "a fact is stated in one owning place": from this repository's first release until cs-image-system's own specification lands, the Packer builder's fields are described here (`docs/CONFIGURATION.md`, generated) and in cs-image-system-3's `docs/CONFIGURATION.md`, section 6 | This specification may not change another repository (FR-017, SC-005), and the reference must exist here before HERE's section can become a link to it | Waiting for HERE's specification before writing the page here leaves the released plugin with no reference of its own, and that specification with nothing to link to; changing HERE's section from here breaks SC-005 |

The exception the first draft of this plan carried (a field table
kept by hand) was removed by the operator's answer of 2026-12-07: the
table is generated, and the carried README's hand-kept tables, counts
and version numbers go with it (T038).

## Definition of done (the constitution's)

1. Every task in `tasks.md` checked, each with its record.
2. `/speckit-converge` run after the last implementation, appending
   nothing, or every task it appended done.
3. [quickstart.md](quickstart.md) walked, Q0 to Q13, each result
   recorded.
4. The branch squash-merged into `develop`, kept.
5. Release 0.2.0 published, every run it started green (SC-004).
6. `spec.md`'s status and `specs/README.md`'s row say **complete**,
   with the date.
