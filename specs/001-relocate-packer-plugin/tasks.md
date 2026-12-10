# Tasks: The Packer image builder is built, tested and released from this repository

**Input**: [spec.md](spec.md), [plan.md](plan.md),
[research.md](research.md), [data-model.md](data-model.md),
[contracts/lifecycle.md](contracts/lifecycle.md),
[contracts/plugin-surface.md](contracts/plugin-surface.md),
[quickstart.md](quickstart.md)

**Tests**: requested: the specification's requirements are proofs
(FR-006 to FR-009, and the release's refusals). The plugin's code
exists already, so the cases that prove it pass when written; the
cases of the release tooling (Phase 5) are written before the script
and seen to fail without it.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run in parallel (different files, nothing unfinished it
  depends on)
- **[Story]**: the user story it serves (US1 to US3). A task with no
  label serves the setup, the foundation, the documents, or the
  records.
- Every path is relative to this repository's root unless it starts
  with `S/`, the scratch directory of T001.

## Working rules

- The work is on `feature/001-relocate-packer-plugin`, from `develop`
  at `8839f22` (the specification).
- **Nothing is committed, pushed, merged, released or published unless
  the operator asks.** A task marked **COMMIT**, **PUSH**, **MERGE** or
  **RELEASE** is done on the operator's word, asked when the task is
  reached. A task marked **THE OPERATOR'S** changes GitHub or TestPyPI
  settings and is done by the operator alone: its record is written
  from what the operator reports and from a read-only check. A task
  marked **YOUR DECISION** stops and asks, giving its default.
- T005 creates a merge commit by its nature (a carried history arrives
  no other way). It is the one commit the implementation needs before
  Phase 7, and it too waits for the operator's word.
- Commits are made as the repository's configured noreply identity;
  `-c user.email` is never passed and `--no-verify` is never used.
- **Nothing here changes another repository** (FR-017, FR-019,
  SC-005). cs-image-system-3 ("HERE") and the Okta plugin's repository
  are read only from fresh clones in the scratch directory `S`, taken
  from GitHub; the local checkouts of the other repositories are not
  touched, fetched or read.
- The plugin's sources are byte-identical to the cut, except the
  meaning written on each field the builder declares itself (T036;
  FR-003). Nothing else under
  `packages/packer-plugin/src/` changes.
- The golden is written by `just golden-regen` at T013, and again only
  where a task says so. Every file it writes or rewrites is read
  before anything else goes on (Constitution IV).
- No test asserts a sentence, a name's spelling or a document's prose
  (Constitution IX): assert what loads, what is refused, what is
  emitted, and the fields a refusal carries. A case carried from
  another repository that asserts words is rewritten, before it is
  kept here, to assert the exception's type, the exit code, the calls
  made or the state left; its task says which.
- No test, leg or job runs `packer build`, reaches a container daemon
  or a cloud (Constitution III). No upload token is read, stored or
  written anywhere, a record included (Constitution V).
- Run every `just` and `uv` command with cs-image-system's virtual
  environment off the `PATH` (`unset VIRTUAL_ENV`). Python runs
  through `uv run`.
<!-- REUSE-IgnoreStart -->
- Every file a task creates carries the SPDX two-liner
  (`SPDX-FileCopyrightText: 2026 Mykel Alvis
  <mykelalvis@infrastructurebuilder.org>`, `SPDX-License-Identifier:
  Apache-2.0`) unless `REUSE.toml` already declares its path (the
  fixture, the golden, `docs/`, every `*.md`, `uv.lock`).
<!-- REUSE-IgnoreEnd -->
- A file "carried from the Okta repository" is copied from `S/okta`
  (T001) and changed only as its task says: `okta-opa-plugin` becomes
  `packer-plugin`, `cs-image-system-okta-opa-plugin` becomes
  `cs-image-system-packer-plugin`, the repository's address becomes
  `infrastructurebuilder/cs-image-system-packer-plugin`, and comments
  that name Okta's own history are rewritten to say what is true here.
- Times: the siblings' `just test` takes about 2 minutes, `just
  full-test` about 2.5, a release about 4.5, CI about 1.5. This
  repository's own figures are not known until T022 and T023 record
  them.

## Records

Filled in as tasks complete.

| Task | Record |
| --- | --- |

---

## Phase 1: Setup (the cut, the history, the workspace)

**Purpose**: the plugin's files and their history are here, in a
workspace that installs.

- [ ] T001 Make the scratch directory `S` outside every repository and record its path in `specs/001-relocate-packer-plugin/tasks.md`. Confirm this checkout is on `feature/001-relocate-packer-plugin` and say what `git status --short` shows. Clone HERE fresh from GitHub, twice, at the cut's tag: `git clone --branch v0.1.22.dev1 https://github.com/infrastructurebuilder/cs-image-system-3.git S/here` (kept unfiltered, for reading) and the same into `S/cut` (to be filtered by T004); and the Okta plugin's repository at its `develop` head into `S/okta` (`--depth 1`). Confirm the cut (research R1): in `S/here`, after `git fetch origin develop`, list the commits since the cut that touch the three paths, `git log --format=%h v0.1.22.dev1..origin/develop -- packages/packer-plugin tests/fixtures/golden/generated/base-image/pckr-docker tests/fixtures/golden/generated/instance-image/pckr-docker`, and read each with `git show <commit> -- <the three paths>`. A commit is **version only** (quickstart Q7) when the only file it changes within those paths is `packages/packer-plugin/pyproject.toml` and its change there moves only `version` or a pin on one of the system's own packages; each is recorded as "version only, not carried" (FR-018). On 2026-12-10 there is one: `2fd66f49`, the kit pin 0.2.11→0.2.12. Any other commit moves the cut as research R1 says, to HERE's newest release tag whose copy equals `develop`'s apart from version-only commits, and the record says which tag and why; only if no release carries `develop`'s copy, stop and ask the operator. Record the cut's commit (`d3e539f1`), its tag, its commit date in UTC, HERE's `develop` head at that moment, and `S/okta`'s commit
- [ ] T002 Walk quickstart Q0 (box 1), before any other work, and copy its six lines into the record in `specs/001-relocate-packer-plugin/tasks.md` (the other repositories' `develop` and `main` heads before the work; SC-005). Those recorded lines are what Q13 is compared with (T053); Q0 keeps no file
- [ ] T003 Measure the left side of the plan's Budget in `S/here` and record it in `specs/001-relocate-packer-plugin/tasks.md`: the lines of `packages/packer-plugin/src/cs_image_system/packer_plugin/*.py` (expected 1,482 in 7 modules), the cases in `packages/packer-plugin/tests/` (expected 6 in 2 files), the import lines of the system's packages in those sources (expected 35: 31 at module level, which are contract 15, kit 12 and Terraform library 4; plus 4 under `TYPE_CHECKING`, which are kit 2 and contract 2), the 24 files under the two `pckr-docker` golden folders, and the README's relative links (expected 44 leaving the package, 16 inside it)
- [ ] T004 In `S/cut`, carry the history (research R2): `git switch -c cut` (a branch at the cut; the clone's `HEAD` is detached at the tag), then `uvx git-filter-repo --path packages/packer-plugin --refs cut` (add `--force` only if it refuses a clone it does not judge fresh, and say so). Record in `specs/001-relocate-packer-plugin/tasks.md` the count of commits left (`git -C S/cut log --oneline cut | wc -l`; expected 100, the count `git -C S/here log --oneline v0.1.22.dev1 -- packages/packer-plugin | wc -l` gives; a different count is recorded with its reason), the first commit's date and subject (HERE's `74e8fd7c`, 2026-09-16), that `git -C S/cut log --follow --format=%ad --date=short cut -- <file> | tail -1` gives 2026-09-16 for each of the three files renamed inside the path (`packer_image_builder.py`, `bake_provisioners.py` and `local_mods.py`, under `packages/packer-plugin/src/cs_image_system/packer_plugin/`; research R2), and that `git -C S/cut ls-files` lists only paths under `packages/packer-plugin/` and equals `git -C S/here ls-files packages/packer-plugin`
- [ ] T005 **COMMIT (the operator's word)**: merge the filtered history into this branch: `git fetch S/cut cut` then `git merge --allow-unrelated-histories FETCH_HEAD -m "Carry packages/packer-plugin from cs-image-system-3 at v0.1.22.dev1, with its history"` (the body says why: FR-002; the trailer last). The working tree must hold nothing uncommitted that the merge would touch; this repository's own `LICENSE`, `REUSE.toml`, `.gitignore`, `specs/` and `.specify/` are untouched by it. Record in `specs/001-relocate-packer-plugin/tasks.md` the merge commit, `git log --oneline -- packages/packer-plugin | wc -l` (100 or more), and that `diff -r S/here/packages/packer-plugin packages/packer-plugin` is empty
- [ ] T006 Write the workspace root `pyproject.toml`, carried from the Okta repository's `S/okta/pyproject.toml` (research R3, R5): project `cs-image-system-packer-workspace`, version `0.2.0`, `classifiers = ["Private :: Do Not Upload"]`, no dependencies; `[dependency-groups]` `dev` = `cs-image-system-packer-plugin` (the workspace member, no extra), `cs-image-system-system[testing]`, `cs-image-system-docker-plugin` (**without** its `test` extra), `cs-image-system-ansible-plugin`, `cs-image-system-bash-mod-plugin`, `cs-image-system-default-os-plugin`, `cs-image-system-local-state-plugin`, `cs-image-system-posix-identity-plugin`, each `>=0.1.22.dev1,<0.2`, and `pytest>=8.3`, `ruff>=0.15`, `pyright>=1.1.390`, `reuse[charset-normalizer]>=6.2.0`, `bump-my-version>=1.2`; `index-pins` = `cs-image-system-engine>=0.1.22.dev1,<0.2` and `cs-image-system-tofu-roots>=0.2.8,<0.3` (the Terraform roots library is on the SDK's own line, 0.2.8 at the cut: the system's range matches none of its versions); no `instance` group; `[tool.uv]` `package = false`, `default-groups = ["dev"]`, workspace members `packages/*`; `[tool.uv.sources]` the member from the workspace and every name of the system the lock reaches from the `testpypi` index; the two explicit indexes; `[tool.bumpversion]` at `0.2.0` over `pyproject.toml` and `packages/packer-plugin/pyproject.toml`; ruff as Okta's; pytest `testpaths = ["packages/packer-plugin/tests", "tests"]`, `norecursedirs` including `fixture` and `golden`, `addopts = "-p cs_image_system.system.testing.strict --import-mode=importlib"`, `pythonpath = ["tests"]`; pyright as Okta's with `extraPaths = ["tests", "packages/packer-plugin/src"]`. The header comment says what is true here (FR-015): an operator does not install the plugin by itself
- [ ] T007 Change `packages/packer-plugin/pyproject.toml` and nothing else in the package (research R4; contracts/plugin-surface.md): `version = "0.2.0"`; `cs-image-system-base>=0.2.11,<0.3`; `cs-image-system-hashicorp-utils>=0.2.8,<0.3`; `cs-image-system-contract>=0.5,<0.6` as it is; `[project.urls]` Repository, Documentation and "Package README" naming `https://github.com/infrastructurebuilder/cs-image-system-packer-plugin` (its `docs/CONFIGURATION.md` and its `packages/packer-plugin/README.md` on `develop`). The name, the description, the entry point, the third-party ranges and the build section stay byte for byte (FR-001)
- [ ] T008 [P] Carry `scripts/installable` from `S/okta/scripts/installable` (the wait until a version installs from TestPyPI, each asked alone, twice in a row), its names changed and nothing else
- [ ] T009 Write the `Justfile` as contracts/lifecycle.md says, carried from `S/okta/Justfile`: `packages := "packer-plugin"`; `init`, `lock`, `lock-upgrade`, `_floors`, `_locked`, `build`, `test` (`lint typecheck surface-check pytest`), `full-test`, `release`, `published`, `lint`, `lint-fix`, `typecheck`, `surface-check`, `pytest`, `golden-regen` (`tests/regen_golden.py`), `public-safe` (`--config tests/fixture/cfg/_config.yml`). The `docs-fields` target and its place in `test` are added by T036, not here
- [ ] T010 Run `just lock` (writes `uv.lock`), `just init`, then `just pytest packages/packer-plugin/tests`. Record in `specs/001-relocate-packer-plugin/tasks.md`: the versions the lock took for the contract, the kit, the Terraform library, `cs-image-system-system`, the engine and the docker family; that the lock holds `cs-image-system-packer-plugin` once, from the workspace at 0.2.0, and from no index; and the plugin's six cases passed with none skipped. If the lock cannot resolve, record the conflict whole and stop

**Checkpoint**: the plugin is here with its history, installs, and its own six cases pass.

---

## Phase 2: Foundational (the fixture, the harness, the golden)

**Purpose**: the plugin emits here what it emits HERE, and the golden
says so. Every user story's proof stands on this.

**⚠️ CRITICAL**: no story's tests can be written before this phase is done.

- [ ] T011 Build `tests/fixture/` from HERE's shared fixture at the cut, `S/here/tests/fixtures/config/` (research R6), taking each entry as it is written there: `.age-identity` and `.age-recipient` (the fixture's TEST identity); `cfg/_config.yml` (its id, `generation_directory`, `encryption`, `public_safe.allow`, `gitignore`, `dateformat`, and the `config` keys the loader needs, the encrypted admin key among them); `cfg/executables.yml` (the entries this tree uses); `cfg/image-builders.yml` whole (`pckr-docker`, `type: packer-docker`, runtime `docker-fixture`, its two `required_plugins`); `cfg/runtime-builders.yml` with `docker-fixture` alone; `cfg/os-builders.yml` with `rh10-container` alone; `cfg/mod-builders.yml`; a local state backend from `cfg/state-backends-3.yml`; `cfg/group-builders.yml` with the POSIX identity builder alone, and under `groups/` the group the two images name, `pxgroup`, as `groups/group-pxgroup.yaml` writes it, with the entries of `groups/users.yaml` for its two members and no other group or user (fixture personas on `example.invalid`, as they are HERE); `images/image5.yaml` with `imgfile-container` and `imgfile-container-chained` alone; `setup_dask.yml`; and a `README.md` saying what the tree is and where it came from (the cut). Leave out instances, storage, overlays and every other runtime. Whatever the loader refuses the tree without is added from the same source, and whatever it does not need is left out; record in `specs/001-relocate-packer-plugin/tasks.md` the files taken and each addition or omission with its reason
- [ ] T012 Write `tests/harness.py` and `tests/conftest.py`, on the model of `S/okta/tests/instance/harness.py` and `conftest.py` and of the docker family's own suite (`S/here/packages/docker-plugin/tests/`): `FIXTURE_CONFIG = tests/fixture`; `copy_config` (the kit's `copy_fixture`); `stub_environment` (the kit's `stub_core` with the fixture's identity and the stubs of the docker family, `cs_image_system.docker.testing.stub`, and of the Terraform roots library, `cs_image_system.tofu_roots.testing.stub`, the second only if the tree emits a root that needs it); `FixtureRun` (a stubbed run over a private copy, with `run`, `ctx`, `generated`, `meta_state`, `restore_cwd`); the kit's names the carried cases use re-exported (`load_context`, `FIXED_TIMESTAMP`, `plain` and the rest); and the two helpers T028's cases call, which the kit does not hold, carried from `S/here/tests/harness.py` at the cut with whatever of that file they call (a build's id), each docstring naming its origin: `docker_manifest` (line 440: writes the Packer manifest a docker bake leaves at the builder's block path) and `docker_build` (line 427: a docker build's record, for its id). Nothing else of HERE's harness is carried. `conftest.py` gives `fixture_dir`, `golden_dir` (`tests/golden`), a `fixture_run` factory that restores the working directory, and the kit's `root_logger_restored` autouse fixture. Nothing in either reaches a daemon
- [ ] T013 Write `tests/regen_golden.py` (carried from `S/okta/tests/regen_golden.py`, its paths `tests/fixture` and `tests/golden`), run `just golden-regen`, and record in `specs/001-relocate-packer-plugin/tasks.md` the count of files written under `tests/golden/` and the list of those under `tests/golden/generated/base-image/pckr-docker/` and `tests/golden/generated/instance-image/pckr-docker/` (expected: the same 24 relative paths as HERE's, T003)
- [ ] T014 Write `tests/test_golden.py`: `test_the_emission_matches_the_golden` (a stubbed run of all lifecycles over the fixture; the kit's `assert_matches(golden_dir, kit.emitted(run.generated, run.meta_state), regenerate_with="just golden-regen")`); `test_the_fixture_bakes_with_packer_on_a_docker_runtime_and_nothing_else` (every image builder in the run's context is this plugin's, every runtime the docker family's: a safety invariant of Constitution III, so that no test here can reach a cloud); and `test_the_command_line_validates_and_generates_the_fixture` (US2 scenario 1): in-process, the released system's command line (`cs_image_system.system.cli.app` through typer's `CliRunner`, called as `_invoke` calls it in `S/okta/tests/instance/test_load_failures.py`) under the same stubs, over a private copy of the fixture: `validate` exits 0; `generate` exits 0 and the files under `generated/base-image/pckr-docker/` and `generated/instance-image/pckr-docker/` are the golden's, byte for byte. No output text is asserted. If the command line cannot be driven in-process under the stubs, stop, record why, and ask the operator before any word of US2 scenario 1 changes. Run `just pytest tests/test_golden.py`; all three pass
- [ ] T015 Read the golden against the shared golden (FR-008, SC-002; data-model "A golden file read"): for each of the 24 files, `diff S/here/tests/fixtures/golden/<path> tests/golden/<path>`. Record in `specs/001-relocate-packer-plugin/tasks.md` one line per file: its path, and `identical` or each differing line with its cause (a name of this fixture, or an explanation). A difference with no cause that is this fixture's own stops the work: the fixture is corrected (T011) and the golden regenerated and read again, never accepted
- [ ] T016 Read every other file of `tests/golden/`, one by one (Constitution IV: a new golden is read, not accepted wholesale), and record in `specs/001-relocate-packer-plugin/tasks.md` their count by folder, what each kind is (whose emission: the engine's, the docker family's, the identity's), and that none holds a secret in clear, a real person, an account id or a project number (Constitution V)

**Checkpoint**: the builder's 24 files are accounted for against HERE's, and the golden test passes.

---

## Phase 3: User Story 1 - The plugin builds, tests and releases from this repository (Priority: P1) 🎯 MVP

**Goal**: a fresh clone, with nothing else checked out, passes its
acceptance tests and `full-test` at both ends of the ranges.

**Independent Test**: quickstart Q1, Q2 and Q4.

- [ ] T017 [P] [US1] Write `packages/packer-plugin/tests/test_keeps_to_the_surface.py`, carried from `S/okta/packages/okta-opa-plugin/tests/test_keeps_to_the_surface.py` with `OWN = ["cs_image_system.packer_plugin"]`: the sources import only the contract, the declared surfaces and themselves; the plugin's own tests import only those and the test kit (FR-004, Constitution VI)
- [ ] T018 [P] [US1] Carry `tests/tooling/test_index_pins.py` from `S/okta/tests/tooling/test_index_pins.py` (three cases: every name of the system in `uv.lock` comes from TestPyPI; no third-party name does; every name of the system has its `testpypi` source), its names changed
- [ ] T019 [P] [US1] Carry `tests/tooling/test_installable.py` from `S/okta/tests/tooling/test_installable.py`: the cases of `scripts/installable` alone, their names changed. The three cases of that file that load `scripts/release` through the helpers `_release` and `_index_of` (`test_the_release_waits_for_the_floors_before_its_lock_and_names_the_wait_after_the_push`, `test_the_release_stops_before_anything_changes_when_the_wait_says_no`, `test_the_release_dry_form_names_the_waits_and_asks_nothing`) are not carried into this file: `scripts/release` does not exist until T033, and `just test` must pass at T022, so they go to T031's file with their helper; `_index_of` goes with them, and `_after` stays here, because cases carried in this file use it too, and T031's file gets its own copy. Drop only a case that names something this repository lacks (the `instance` group, the AWS family). Where a carried case asserts words the script prints, it asserts instead the exit code, what the script asked the index for, or what it returned (Constitution IX). Record in `specs/001-relocate-packer-plugin/tasks.md` each case dropped, moved or rewritten, and why
- [ ] T020 [US1] Carry `scripts/full-test-legs` from `S/okta/scripts/full-test-legs` (research R8): `PACKAGES = ("packer-plugin",)`; its high end as it is; its starter leg removed. Its low end's install is rewritten, because Okta's names the plugin "with its test extra" and no index, while here the plugin's manifest gains no extra (FR-007) and the tests' floors are `.dev` releases on TestPyPI. Into the leg's scratch environment, one `uv pip install --python <that environment's python> --resolution lowest-direct` with the index flags `scripts/installable` holds as `INDEX_FORM` (TestPyPI, then PyPI, `--index-strategy unsafe-first-match`), naming: (a) the plugin from this checkout; (b) every `cs-image-system-*` requirement of `packages/packer-plugin/pyproject.toml`, each as an argument of its own, so that `lowest-direct` takes the contract, the kit and the Terraform library to their floors (reached only through the plugin they would be taken at their newest); (c) every requirement string of the root manifest's `dev` and `index-pins` groups except the workspace member's own name. All three are read with `tomllib`, none written in the script. Then the plugin's own tests and the surface check under the strict session (FR-006). The leg prints the versions it installed of the contract, the kit and the Terraform library
- [ ] T021 [P] [US1] Write `.github/workflows/ci.yml`, carried from `S/okta/.github/workflows/ci.yml` (contracts/lifecycle.md): `on: push` with `branches: ['**']` (every branch and no tag, so a tag's push starts `Publish` alone), `pull_request`, `workflow_dispatch`; one job `verify` on `ubuntu-24.04`: checkout, just, uv with Python 3.13, the OpenTofu step as Okta's file has it (T022 removes it if no test starts the real `tofu`), `just init`, `just test`, `just public-safe`; no `lookup` job, no secret, no Packer; the actions at the versions Okta's file uses (none on a Node.js 20 runtime)
- [ ] T022 [US1] Run `just test` to a log in `S/` and record in `specs/001-relocate-packer-plugin/tasks.md`: ruff and `reuse lint` clean, pyright at 0 errors, the surface check clean, the count of tests passed with 0 skipped, whether any test started the real `tofu`, and how long it took. To tell, run `just test` once more with `tofu`'s directory removed from `PATH`: if it passes the same, no test starts `tofu`. If no test started `tofu`, remove the OpenTofu step from `.github/workflows/ci.yml` and record that; if one did, the step stays. Fix what fails in the tooling or the tests, never by changing the plugin's sources
- [ ] T023 [US1] Run `just full-test` to a log in `S/` and record in `specs/001-relocate-packer-plugin/tasks.md`: each leg's verdict, the versions of the contract, the kit and the Terraform library at the low end and at the high end, and how long it took. A low end that cannot resolve or install is the leg's install to correct first (T020; research R8), never a floor to raise: record the resolver's message whole and what was changed in `scripts/full-test-legs`. A floor is raised only when the low end installed and the plugin's own tests then failed at it: record what the plugin needs that the floor lacks, raise that floor in `packages/packer-plugin/pyproject.toml` to the first release that has it, and run again (research R4)
- [ ] T024 [US1] Run `just public-safe` and record its verdict in `specs/001-relocate-packer-plugin/tasks.md`; an allowance it needs is written in `tests/fixture/cfg/_config.yml` with its reason, as HERE's fixture writes them, and never a blanket one
- [ ] T025 [US1] Walk quickstart Q4 on this checkout (the history on the kept branch; US1 scenario 3, SC-006) and record in `specs/001-relocate-packer-plugin/tasks.md` the commit count and the oldest line of each of the three renamed files' `git log --follow`; the box's last line names no branch here, because the history is not pushed before T044

**Checkpoint**: User Story 1 holds on this checkout; its fresh-clone form (Q1, Q2) is walked at T045, once the branch is pushed.

---

## Phase 4: User Story 2 - A configuration's Packer image builders behave and emit as before (Priority: P2)

**Goal**: every proof HERE's suite holds of the plugin is proven here
(research R7's eleven rows), and every form of the builder's word
loads as it does today.

**Independent Test**: quickstart Q3, Q5 and Q6.

Each file's docstring names, for each case, the file and line it was
carried from in HERE at the cut. The sources of the originals are in
`S/here/tests/`.

- [ ] T026 [P] [US2] Write `tests/test_packer_variables.py` (R7 rows 1 and 2), rewritten from `S/here/tests/test_bake_sources.py` so that no words are asserted (Constitution IX). Row 1, from `test_an_image_variable_packer_cannot_take_is_refused` (line 194): parametrized over HERE's two refused inputs alone (the key `tiers` with a list as its value; the key `9lives`, a name Packer cannot take), `image_packer_variable("imgfile-container", key, value)` raises `ValueError`; and one more case, an input Packer can take (a plain name with a string value), is not refused. Neither message's text, nor the image's name in it, is matched. Row 2, from `test_a_packer_string_default_is_quoted_and_the_version_variable_says_what_it_emits` (line 228): over a stubbed run of this fixture, every `*-vars.pkr.hcl` under the builder's two folders, parsed with `hcl2`, declares `base_image_version` with the `BASE_IMAGE_VERSION` environment lookup as its default and no literal one; the module's source text is not read. That case's three assertions on `hashicorp_utils.packer_variable`'s rendering are the Terraform library's and stay HERE's; the record says so
- [ ] T027 [P] [US2] Write `tests/test_bake_provisioners.py` (R7 rows 4 and 10): `test_the_admin_key_provisioner_carries_the_ciphertext`, carried from `S/here/tests/test_encrypt_anywhere.py` line 167, its ciphertext made with the kit's helpers and the fixture's identity (the marker is in `admin_user_commands`' lines and the key's body is not); and, rewritten from the helper `_settle_with` of `S/here/tests/test_package_sources.py` line 194 and the four cases that use it, cases of `bake_provisioners.settle_provisioner` over a run of this fixture whose OS builder is made to answer package-source lines: those lines run after the first-boot wait and before the runtime's own settle, between `SOURCES_WITHOUT_SUDO` and `SOURCES_SUDO_RESTORED`; with no such lines the step is what it is today; and nothing after the settle step moves, for the base image and for the instance image. Which Debian versions are retired stays HERE's
- [ ] T028 [P] [US2] Write `tests/test_docker_builds.py` (R7 rows 3, 5, 6 and 7), each over this fixture with the docker family's published stubs: a Packer manifest of a docker build reads, through the runtime that made it, as the image id (`parse_packer_manifest`; from `S/here/tests/test_container_runtime.py` line 126); a manifest written at the builder's block path under `generated/instance-image/pckr-docker/image-generation/block-000/` reads as the build's id (the plugin's half of `S/here/tests/test_docker_and_cloud_world_helpers.py` line 163; the meta-state's build record stays HERE's); an images entry's `output_image_name` template gives `PackerDockerImageBuilder._final_name` and the runtime's deferred lookup pattern (from `S/here/tests/test_output_image_name.py` line 165); and the plugin's `MANIFEST_FILENAME` equals the contract's `PACKER_MANIFEST_FILENAME`, which the run's `generated/.gitignore` lists (from `S/here/tests/test_committed_files.py` line 143)
- [ ] T029 [P] [US2] Write `tests/test_words.py` (R7 rows 8 and 9; US2 scenario 2; FR-001): `initialize()` registers `packer-docker` with its model (carried from `S/here/tests/test_container_runtime.py` line 260); and, parametrized over the five forms a tree may write (`packer`, `packer/packer`, `packer-ebs`, `packer-gce`, `packer-docker`), a copy of the fixture whose image builder's `type:` is that form loads with no validation error and its builder is an instance of `PackerImageBuilder` (each older key's builder is a subclass of it); each of the three older keys logs exactly one INFO record from the plugin's models' logger for that builder, and the bare and the qualified word log none. The record's text is not asserted. Also write `tests/test_version_check.py` (R7 row 11; US1 scenario 1's version check), carried from the `packer` entries of `S/here/tests/test_version_checks.py` (lines 68 and 92, with that file's `plugins` fixture and `_fake` helper): over the installed plugins' registry (`cs_image_system.engine.loader.installed_registry`), the engine's `version_checker_for` gives the plugin's `PackerVersionChecker`, compared by identity with the class imported from `cs_image_system.packer_plugin.packer_builder` and not by its name, for an executable named `packer` of type `executable` and for one of another name whose type is `packer`; and `check_single_version`, over a fake `packer` script on the test's own path that prints `1789674564,,version,1.14.3`, returns no error for the requirement `>=1.14, <1.15`, reports one check that carries the version read (`1.14.3`), and returns exactly one error for the requirement `>1.14.3`. No real `packer` runs (Constitution III). The lookup order, the other tools' checkers and the fixture's requirements are the core's and stay HERE's
- [ ] T030 [US2] Run `just pytest packages/packer-plugin/tests tests -v` and write research R7's table into the record in `specs/001-relocate-packer-plugin/tasks.md` with one more column: for each of the eleven rows and for the plugin's two carried test files, the case or cases here that prove it and `passed` (SC-003: eleven of eleven, zero removed; if a row cannot be proven here, the reason is written and the operator asked before it is called removed). Record also the number of cases passed in the files quickstart Q6 names: Q6's `passed:` is compared with it

**Checkpoint**: User Stories 1 and 2 hold on this checkout.

---

## Phase 5: User Story 3 - The operator who releases publishes the plugin by a tag, with no token (Priority: P3)

**Goal**: one command cuts a release that `full-test` passed; a pushed
tag publishes it by trusted publishing; no version either index held
can be cut; no token is read anywhere.

**Independent Test**: quickstart Q9 before the merge; Q10 to Q12 after it.

### Tests first

- [ ] T031 [P] [US3] Write `tests/tooling/test_release_refuses_a_held_version.py`, carried from `S/okta/tests/tooling/test_release_refuses_a_held_version.py` (a version the plugin ever held is found; a version none holds is free; an index that cannot be asked refuses rather than guess; a version either index ever held refuses the release; `pypi` is refused before anything is asked), and from the three cases of `S/okta/tests/tooling/test_installable.py` that load `scripts/release`, with their helpers `_release` and `_index_of`, and a copy of `_after` (T019 leaves them for this file: the wait for the floors comes before the lock; a wait that says no stops the release before anything changes; the dry form waits for nothing and asks nothing). The changes: **no case asserts the words the script prints** (Constitution IX; Okta's cases match phrases such as `test already lists 0.2.0`, `published by the tag's push` and `just published 0.2.4`): each asserts the exit code or the exception's type, which calls were made and in what order (the fakes record them), and that no file, commit or tag changed; the dry form plans the tag and starts no upload **with or without** `UV_PUBLISH_TOKEN` and `TEST_PYPI_TOKEN` in the environment (the script reads neither; FR-011); and a new case in a scratch repository, a `full-test` that fails leaves no commit and no tag (FR-012; US3 scenario 3, which no quickstart box walks). Each runs the script sending nothing anywhere (Constitution IX's last clause). Run them: they fail, because `scripts/release` does not exist yet
- [ ] T032 [P] [US3] Carry `tests/tooling/test_publish_commands_parse.py` from `S/okta/tests/tooling/test_publish_commands_parse.py`: every `uv publish` line in `.github/workflows/publish.yml` is one uv accepts (parsed, never run against an index)

### Implementation

- [ ] T033 [US3] Write `scripts/release`, carried from `S/okta/scripts/release` (contracts/lifecycle.md "Release"; research R9): `NAMES = ("cs-image-system-packer-plugin",)`; versions of the form `X.Y.Z`; `pypi` refused with exit 2 before anything is asked; the probes (a clean checkout, no local tag, no version either index ever listed); `yes` stops at the plan; the wait for the floors; the bump (none when the manifests already carry the version); `uv lock`; `just full-test`; `uv build`; the commit `release <version>`, made only when the bump or the lock changed a file (at 0.2.0 with a current lock nothing changes, and the tag marks the head as it was); the annotated tag `v<version>`. **Remove the upload path whole**: no `uv publish`, no reading of `UV_PUBLISH_TOKEN`, `TEST_PYPI_TOKEN` or `PYPI_TOKEN`. The closing line names the operator's pushes and `just published <version>`. T031's cases pass
- [ ] T034 [US3] Write `.github/workflows/publish.yml`, carried from `S/okta/.github/workflows/publish.yml`: on a pushed `v*` tag; `if: github.repository == 'infrastructurebuilder/cs-image-system-packer-plugin'`; the tag is the version in `packages/packer-plugin/pyproject.toml`; build; `uv publish --index testpypi` by trusted publishing (`id-token: write`) in the environment `testpypi`; nothing to PyPI; no secret. T032's case passes
- [ ] T035 [US3] Write `docs/RELEASING.md`, on the model of `S/okta/docs/RELEASING.md` (FR-011, FR-014, FR-015, FR-018; research R9 to R11): how a release is cut and what the command refuses; what the operator sets first and in what order (the `testpypi` environment on this repository, then the trusted publisher on TestPyPI's existing project: owner `infrastructurebuilder`, repository `cs-image-system-packer-plugin`, workflow `publish.yml`, environment `testpypi`; no token upload, because the project exists; HERE's publisher stays until HERE's own specification); what a tag pushed before that does (the Publish run fails, nothing is published, the failed job is rerun afterwards); the check before every release that HERE has not changed its copy since the last carried commit (quickstart Q7's command), which commits are recorded and not carried (those that move only the copy's version or its pins on the system's own packages) and how any other change is carried (FR-018; research R11); the two version lines, told apart in words with **no version number written in the document** (Constitution VIII): HERE's is the versions the system releases the plugin at, this repository's is a line of its own above every one of those, commands are written with `<version>`, and a reader who needs a number is sent to `packages/packer-plugin/pyproject.toml` and to the index's project page; that a system released before HERE's own specification installs HERE's copy, so an operator does not install the plugin by itself; and what a fork changes to publish under a name of its own. Every link out of the repository is a URL

**Checkpoint**: the release's refusals are proven; nothing has been tagged.

---

## Phase 6: The documents and the statements the move makes false

**Purpose**: FR-014 to FR-016, and the plan's "Statements this change makes false", the part that is this repository's.

- [ ] T036 Generate the field table (FR-014 as clarified 2026-12-07; research R12; Constitution VIII). In `packages/packer-plugin/src/cs_image_system/packer_plugin/packer_models.py`, add an attribute docstring (a `#:` comment line directly above the field) giving the meaning of each field `PackerImageBuilderModel` declares itself (at the cut, `required_plugins`), and change nothing else in the file. Write `scripts/docs-fields`: it reads those fields' names, types and defaults from the dataclass and their meanings from the `#:` comments; for the entries of `required_plugins` it reads `PackerPluginConfig`'s fields from the installed Terraform library and takes their meanings from one mapping in the script, refusing a field the mapping does not name; with no argument it rewrites the table between two marker comments in `docs/CONFIGURATION.md`, with `check` it compares and exits 1 on any difference. Add `docs-fields mode=""` to the `Justfile` and put `just docs-fields check` into `test`, before `pytest`
- [ ] T037 Write `docs/CONFIGURATION.md` (FR-014): what a tree writes for the Packer image builder, taken from `S/here/docs/CONFIGURATION.md` section 6 (lines 1220 to 1342) for the parts that are the builder's: the word and its older keys, that the source block is the bound runtime's answer, the fixture's builder as its example (linked to `tests/fixture/cfg/image-builders.yml` here), the AWS family's and the Google Cloud family's examples by URL; the fields the kit gives every image builder linked by URL to HERE's reference, not repeated; and the two marker comments, between which `just docs-fields` writes the table. Run `just docs-fields`, then `just docs-fields check` (exit 0)
- [ ] T038 Correct `packages/packer-plugin/README.md` (FR-014 to FR-016; research R12; Constitution VIII and X; the line numbers are the cut's). **(a) Links**: each of the 44 relative links that leave the package becomes a URL on HERE's `develop` (`https://github.com/infrastructurebuilder/cs-image-system-3/blob/develop/...`, or `/tree/develop/...` for a folder), or a link to this repository's own file where it now holds the fact (`docs/CONFIGURATION.md`, `tests/fixture`, `tests/golden`); the 16 links inside the package stay. **(b) Constitution VIII: no hand-kept table of facts, no count, no version number**: under "Configuration reference" (line 524), the table of fields is replaced by one sentence linking `docs/CONFIGURATION.md` for the builder's own fields (generated there) and, by URL, HERE's reference for the fields the kit gives every image builder; the table of the builder's Packer variables (line 557) is replaced by a pointer to the README's own sentence about them (line 110) and to the golden's `*-vars.pkr.hcl`; the table of service keys (33 to 38) by one sentence (`type: packer` selects the builder, and the older keys `packer-ebs`, `packer-gce` and `packer-docker` select the same one) linking `main.py`; the table of the image fields the builder reads (130 to 142) by a link, by URL, to HERE's `docs/CONFIGURATION.md` for the `Image` and `BaseImage` fields and to this repository's `docs/CONFIGURATION.md` for the builder's own; the two tables of the AWS family's golden files (294 to 301, 312 to 319) each by one sentence linking that folder on that repository. The table of failures (881 to 907) stays, the numbers its messages quote (line 884) written `<version>` and `<requirement>`. Every count of something the code or the emission holds is dropped, or the things are named instead: "four service keys" (31), "Three older keys" (9, 41), "two Packer variables" (110, 553), "Three provisioners" (254), "three base images" (291), "the three upload provisioners" (621), "the three bundle provisioners" (825); a "two" that is part of a rule ("two images of one builder that declare the same name") is not a count and stays. Every version number stated as a fact becomes `<version>` or `<requirement>`, or a link to where the fact is held: Python `3.13` (31), `">=1.14, <1.15"` (445, 848), `1.14.3` (448), `packer-1.9.4` (442, 660), `packer 1.15.0` (884); a value inside an example configuration block (346, 403) is an example and stays. **(c) The statements the move makes false are rewritten**: "This repository's shared golden, under `tests/fixtures/golden/generated` ..." (283 to 287) and "this repository's fixture ... `tests/fixtures/config/cfg/image-builders.yml`" (329 to 331) name `tests/golden/generated` and `tests/fixture/cfg/image-builders.yml` and say what each holds here; "The repository's tests cover the emission itself: ..." (780 to 787) and "Tests: ..." (951) say what `tests/` proves here (the golden, the proofs of research R7, the surface), and for each of the assertion enforcement, the local bundle and the GCE parity either name by URL the repository whose tests prove it today (looked up in `S/here` at the cut) or drop the phrase, with the reason recorded; the fixture's `packer` requirement and "the floor CI's runners run inside" (442 to 446) and "CI bakes with the latest inside it" (846 to 850) say instead that this repository's CI runs no Packer, and link `tests/fixture/cfg/executables.yml` for the requirement; "CI symlinks into `/usr/local/bin`" (883) names by URL the CI that bakes (the system's or a family's), or the phrase is dropped with the reason recorded. **(d) One paragraph is added** on how the plugin is built, tested and released here (the five `just` targets; `docs/RELEASING.md`), with FR-015's words: an operator does not install it by itself, the system installs it; a system released before HERE's own specification installs the copy released with it. The README writes no version number. No sentence changes beyond (a) to (d). Record in `specs/001-relocate-packer-plugin/tasks.md` the count of links rewritten, each table removed, each count and version number changed, and each sentence changed or added
- [ ] T039 Correct the opening of `specs/README.md` (FR-016): the sentence "The repository starts empty: its first specification, 001, says what it holds" becomes one that is true once the plugin is here, and the paragraph under the table is brought in line with it
- [ ] T040 **YOUR DECISION** (FR-016; research R13): draft the constitution's wording amendment 1.0.0 to 1.0.1 for `.specify/memory/constitution.md` (the three statements of R13; a new entry at the top of the record of amendments; the version line; no principle changed), show the operator the exact old and new words, and ask. Default: make it as drafted. It is made only on the operator's approval; if the operator declines, the record in `specs/001-relocate-packer-plugin/tasks.md` says so and the statements stand as the operator's choice
- [ ] T041 Prove the move changed no behaviour (FR-001, FR-003): `diff -r S/here/packages/packer-plugin/src packages/packer-plugin/src` shows only the `#:` lines of T036; `diff S/here/packages/packer-plugin/pyproject.toml packages/packer-plugin/pyproject.toml` shows only T007's lines (the version, the two ranges, the URLs, and any floor T023 raised), with the name, the entry point and the build section untouched; the two carried test files are identical. Record the three diffs' line counts in `specs/001-relocate-packer-plugin/tasks.md`
- [ ] T042 Check the plan's list of what is owed elsewhere against `S/here` at HERE's `develop` (FR-017, FR-019): `git -C S/here grep -l -e packer-plugin -e packer_plugin origin/develop -- . ':!packages/packer-plugin' ':!ATTIC' ':!specs' ':!uv.lock'` names the same files as the plan's list (26 on 2026-12-07); bring the list in `specs/001-relocate-packer-plugin/plan.md` up to date if HERE has moved, and record in `specs/001-relocate-packer-plugin/tasks.md` that nothing in any other repository was changed and what each still owes

---

## Phase 7: Polish, the proofs on the branch, and the merge

- [ ] T043 Run `just test` and `just full-test` to logs in `S/`: none skipped, the type check at 0 errors, `docs-fields check` clean, the golden unmoved. Measure the right side of the plan's Budget as T003 measured the left and write an "Actual" column into the Budget table of `specs/001-relocate-packer-plugin/plan.md`, with a reason for any figure that grew beyond what the plan stated
- [ ] T044 **COMMIT and PUSH (the operator's word)**: commit the branch (one commit per phase, or as the operator says; imperative subject of 72 characters or fewer, a body that says why, the trailer last) and push `feature/001-relocate-packer-plugin`. Record in `specs/001-relocate-packer-plugin/tasks.md` the commits and the `CI` run on the pushed head: its id, `success`, and that `Acceptance tests` and `Public-safe` both ran (a green job is not proof its steps ran)
- [ ] T045 Walk `specs/001-relocate-packer-plugin/quickstart.md` Q1 to Q9 as written, in order, on the pushed branch (Q0 was walked at T002, before the work), and record each box's result in `specs/001-relocate-packer-plugin/tasks.md`: Q1's and Q2's exits, times and counts from the fresh clone (US1 scenarios 1 and 2); Q3's `files read: 24` and both `diff` exits (US2 scenario 3); Q4's three oldest lines, its count and its last line naming `origin/feature/001-relocate-packer-plugin` (SC-006); Q5's exit (US2 scenarios 1 and 2); Q6's exit and its `passed:` equal to the number T030 recorded (SC-003); Q7's commits, each judged already carried, version only, or a change (FR-018); Q8's line; Q9's four exits and `changed files: 0` (US3 scenario 2; scenario 3 is T031's case, which Q1's `just test` ran). A box that cannot pass as written is corrected to its next version with the reason, and walked again as written
- [ ] T046 Run `/speckit-converge 001-relocate-packer-plugin` by an independent reader (read-only; each finding put to a refuter; the checksum of `specs/001-relocate-packer-plugin/tasks.md` recorded before any append); complete any task it appends and record what it found; set row 1's **Converged** mark and **Last converge check** in `specs/README.md` from the result
- [ ] T047 Bring the specification's own files up to date: the status line of `specs/001-relocate-packer-plugin/spec.md` and the **State** and **Tasks** cells of row 1 of `specs/README.md`: `in progress (N of M tasks)` with the counts as they stand (every task before T048 done) and the date. The **State** cell holds only the state and its date, linked to row 1's history entry; the counts' evidence, commits and run ids go in that entry. "Implemented" is not a state the index knows
- [ ] T048 **MERGE (the operator's word)**: commit and push what T045 to T047 wrote; once the branch's CI passes, squash-merge it into `develop` with git-flow-next (`git flow feature finish 001-relocate-packer-plugin --squash --keep --push --squash-message ...`; the message is the outcome, `---`, the plan verbatim, the trailer last; the manual fallback if `git flow version` is not git-flow-next 2.x or the squash conflicts). `git diff develop feature/001-relocate-packer-plugin` is empty; the branch is kept on origin; `develop`'s CI passes on the merge; no `Publish` run started (no tag was pushed). Then walk quickstart Q4 once more: the carried history is the kept branch's (FR-002, SC-006), so its last line still names `origin/feature/001-relocate-packer-plugin` and never `origin/develop`. On the kept branch after it has taken `develop`: record the squash commit, the run ids and Q4's lines in `specs/001-relocate-packer-plugin/tasks.md`, and set the status line of `specs/001-relocate-packer-plugin/spec.md` and row 1's **State** in `specs/README.md` to `merged` and the date, linked to row 1's history entry, which records the squash commit

**Checkpoint**: a stop is possible here with nothing half done: the merged tree builds, tests, passes CI and has published nothing.

---

## Phase 8: After the merge, the release

**Purpose**: quickstart Q10 to Q13, in that order. Records are written
on the kept branch after it has taken `develop`, and reach `develop`
on the operator's word.

- [ ] T049 [US3] **YOUR DECISION** first (US3 scenario 4): ask the operator whether the scenario is to be seen happening once (the tag pushed at T051 before the TestPyPI publisher is set, the `Publish` run failing with nothing published, the failed job rerun once the publisher is set) or stays documented only. Default: documented only: both settings are made before the first tag, and the scenario's evidence is what `docs/RELEASING.md` says (T035), not a run. Record the answer. Then **THE OPERATOR'S**, quickstart Q10 (FR-011): the GitHub environment `testpypi` on this repository, then the trusted publisher on TestPyPI's project `cs-image-system-packer-plugin` (after T051's first push instead, if the operator chose to see scenario 4). Record in `specs/001-relocate-packer-plugin/tasks.md` what the operator reports and the read-only answer of box 11 (`["testpypi"]`). If the operator asks for the environment to be created for them, it is one `gh api --method PUT repos/infrastructurebuilder/cs-image-system-packer-plugin/environments/testpypi`, run on that word alone; the TestPyPI setting is the operator's browser's only
- [ ] T050 [US3] Walk quickstart Q7 once more, right before the release (FR-018), and record its answer in `specs/001-relocate-packer-plugin/tasks.md`, each listed commit judged as Q7 says. A commit that moved only the copy's version or its pins on the system's own packages is recorded and not carried. Any other commit not yet here stops the release: it is carried first (FR-018; research R11) on this specification's kept branch once it has taken `develop`, as tasks appended to this file, with `/speckit-converge` run again and the branch squash-merged again, each on the operator's word
- [ ] T051 [US3] **RELEASE (the operator's word)**, quickstart Q11 (FR-010 to FR-013, SC-004), not before T049 and T050, in quickstart Q11's three boxes (12 to 14): `develop` clean and origin's; `just release 0.2.0`; then, on the operator's word again, `git push origin HEAD v0.2.0`, the `Publish` run, and `just published 0.2.0`. Record in `specs/001-relocate-packer-plugin/tasks.md` the tagged commit (`develop`'s head as it was when the release changed no file, which is what 0.2.0 should do; the commit `release 0.2.0` if the lock moved), the tag, the `Publish` run's id and verdict, the line `published: v0.2.0 is published and installable`, and how long the cut took. US3 scenario 4 is recorded as T049's decision left it: documented only; or, if the operator chose to see it, the failed run's id, that nothing was published, and the rerun after the setting. A Publish run that fails for that reason without having been chosen is recorded the same way, and its failed job is rerun once T049's settings are made
- [ ] T052 [US3] Walk quickstart Q12 and record in `specs/001-relocate-packer-plugin/tasks.md`: no secret listed on the repository or its `testpypi` environment; the `Publish` run for `v0.2.0` and the `CI` run on the tagged commit both `success`, each named by its id, and that the tag's push started no `CI` run (SC-004)
- [ ] T053 Walk quickstart Q13 (SC-005), compare its six lines with the six T002 recorded, and record in `specs/001-relocate-packer-plugin/tasks.md` that no other repository moved, or, for a head that moved for that repository's own reason, the commit and that it was not this specification's
- [ ] T054 **MERGE (the operator's word)** at its end: mark specification 001 **complete** in the status line of `specs/001-relocate-packer-plugin/spec.md` and row 1 of `specs/README.md` (the **State** cell `complete` and the date, linked to row 1's history entry, which holds the evidence; **Released in** 0.2.0; the task count) once the six conditions of the constitution's definition of done hold, each named in the record with its evidence: every task checked and recorded; the converge run's tasks done; quickstart Q0 to Q13 walked and recorded; the squash-merge, the branch kept; 0.2.0 published with every run it started green; this status. The record names any statement the operator declined to correct (T040; FR-016, SC-007). The record also names what is still owed elsewhere, each that repository's own (the plan's list; cs-image-system's own specification for the plugin leaving it). Then commit the status on the kept branch, push it, and bring it onto `develop` as T048 did (squash, the branch kept)

---

## Dependencies & Execution Order

### Phase dependencies

- **Phase 1** first. T001 before everything; T002 and T003 after T001
  in either order; T004 after T001; T005 after T004 and on the
  operator's word; T006 to T009 after T005; T010 after T006 to T009.
- **Phase 2** after Phase 1, in order T011 to T016 (T013 writes what
  T014 pins and T015 and T016 read).
- **Phase 3 (US1)** after Phase 2. T017, T018, T019 and T021 are
  parallel; T020 needs T008's script in place; T022 after T017 to
  T021; T023 after T022; T024 and T025 at any point after T011 and
  T005.
- **Phase 4 (US2)** after Phase 2; independent of Phase 3 except that
  T030's run uses the same `just pytest`. T026 to T029 are parallel.
- **Phase 5 (US3)** after Phase 1 (it needs the workspace and
  `scripts/installable`); T031 and T032 are written only after T022,
  T023 and T030 have run, because their tests fail until T033 and
  T034; T031 after T019 (it takes the three cases
  T019 leaves); T031 and T032 before T033 and T034; T035 at any point.
- **Phase 6** after Phases 3 to 5: T036 before T037; T038, T039 and
  T040 independent of each other; T041 after T036 and T023; T042 at
  any point.
- **Phase 7** after Phase 6, in order.
- **Phase 8** after T048, in order.

### Story dependencies

- **US1** needs only the foundation. It is the MVP.
- **US2** needs only the foundation; its proofs are independent of
  US1's tooling.
- **US3**'s refusals (Phase 5) need only the workspace; its release
  (Phase 8) needs everything, merged.

## Parallel Opportunities

- T002 and T003 (both read-only records).
- T017, T018, T019, T021 (four new files, none depending on another).
- T026, T027, T028, T029 (five test files over the same fixture; T029
  writes two).
- T031 and T032 (two tooling test files).
- T038, T039 and the drafting of T040 (three documents).

Writing tasks run by agents use worktree isolation; reading agents
are told to run no script and delete nothing; a delegated test run is
wrapped in `/usr/local/bin/timeout 1500`.

## Parallel Example: User Story 2

```text
T026  tests/test_packer_variables.py     (R7 rows 1, 2)
T027  tests/test_bake_provisioners.py    (R7 rows 4, 10)
T028  tests/test_docker_builds.py        (R7 rows 3, 5, 6, 7)
T029  tests/test_words.py                (R7 rows 8, 9; the five forms)
      tests/test_version_check.py        (R7 row 11)
then  T030  one run, and the table of eleven rows
```

## Implementation Strategy

- **MVP**: Phases 1 to 3. At T025 the plugin is here with its history,
  its emission is pinned and read against HERE's, and `just test` and
  `just full-test` pass. Nothing has been pushed but the plan.
- **Then** Phase 4 (the eleven proofs), Phase 5 (the release's
  refusals), Phase 6 (the documents), each a stop where the tree is
  whole.
- **The operator's words**, in the order they are asked: the history's
  merge commit (T005); the constitution's amendment (T040); commit and
  push the branch (T044); the merge (T048); whether US3 scenario 4 is
  to be seen, then the two settings (T049); the release's cut, then
  its pushes (T051); the records onto `develop` (T054).
- No real bake and no live run is part of this specification. A full
  test of the system is not needed for it: nothing in cs-image-system-3
  changes.
