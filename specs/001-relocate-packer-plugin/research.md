# Research: The Packer image builder is built, tested and released from this repository

**Plan**: [plan.md](plan.md) | **Spec**: [spec.md](spec.md) | **Date**: 2026-12-07

Every figure below was measured on 2026-12-07 in cs-image-system-3 at
`develop` `df272dba` unless it says otherwise. "HERE" is
cs-image-system-3; "this repository" is
`infrastructurebuilder/cs-image-system-packer-plugin`. The models this
plan follows are the moves already made: the Google Cloud family's
(cs-image-system's specification 005), the AWS family's (007) and the
Okta plugin's (008), whose repositories are the shapes copied here.

No question was left open. Each decision below says what was chosen,
why, and what else was weighed.

## R1. The cut

**Decision**: the cut is HERE's release commit `f2afea56`
(`release 0.1.19.dev1`, tag `v0.1.19.dev1`), provided that, when the
cut is taken, `packages/packer-plugin` and the shared golden's
`pckr-docker` folders are still the same at HERE's `develop` as at
that tag. On 2026-12-07 they are: `git diff v0.1.19.dev1 develop` over
those paths is empty. If HERE changes either before the cut is taken,
the cut moves to HERE's newest release tag whose copy equals
`develop`'s; if no release carries `develop`'s copy, the work stops
and asks the operator.

**Rationale**: a release commit is a copy that was published (0.1.19.dev1
is on TestPyPI), so the golden read (R6) compares this repository's
emission with what a released system writes, and the test dependencies
(R5) can take exactly that release as their floor. The AWS family's
move was cut the same way (`v0.1.18.dev1`).

**Alternatives considered**: `develop`'s tip (no released system to
compare against; rejected); the last final release, 0.1.12 (three
months behind the copy that is in use; rejected).

## R2. Carrying the history

**Decision**: in a fresh clone of HERE at the cut, run
`git filter-repo --path packages/packer-plugin` (through `uvx`, as the
AWS move did; `git-filter-repo` is not installed here), then merge the
result into this repository's `feature/001-relocate-packer-plugin`
with `--allow-unrelated-histories`. The package keeps its path,
`packages/packer-plugin/`, so no rename is needed and `git log
--follow` and `git blame` answer from the first commit.

Measured: 94 commits touch `packages/packer-plugin`, the first being
`74e8fd7c` (2026-09-16, HERE's initial public commit), and the one
rename inside it (`packer_ebs_builder.py` to `packer_image_builder.py`,
`043df125`, stage 121) happened within the path, so `--path` alone
keeps it whole.

The cases rewritten from HERE's suite (R7) are new files here; their
docstrings name the file and commit they were carried from, as the
Google Cloud family's carried tests do. Their history stays HERE's.

**Rationale**: FR-002 and SC-006 ask for every carried file's history
back to its first commit; the families' moves showed this one pass
gives it.

**Alternatives considered**: `git subtree split` (the same result,
slower, and no precedent here); a plain copy (loses the history,
failing FR-002).

## R3. The repository's shape

**Decision**: the Okta plugin's shape, the one single-plugin
repository already built (cs-image-system's specification 008):

- a workspace root, `cs-image-system-packer-workspace`, never built or
  published (`Private :: Do Not Upload`), with one member,
  `packages/packer-plugin`;
- the `Justfile` with the five lifecycle targets and the Okta
  repository's helpers (`lock`, `lock-upgrade`, `published`, `lint`,
  `typecheck`, `surface-check`, `pytest`, `golden-regen`,
  `public-safe`) — [contracts/lifecycle.md](contracts/lifecycle.md);
- `scripts/installable`, `scripts/release` and `scripts/full-test-legs`
  (no `opa-lookup`, which is Okta's);
- `.github/workflows/ci.yml` and `.github/workflows/publish.yml`;
- `tests/` holding the harness, the fixture, the golden and the cases
  that need a run, and `tests/tooling/` holding the release tooling's
  own tests;
- `docs/CONFIGURATION.md` and `docs/RELEASING.md`;
- `uv.lock`, committed.

The fixture and golden sit at `tests/fixture` and `tests/golden`, the
paths the constitution (IV) and this repository's `REUSE.toml` already
name, rather than Okta's `tests/instance/...` (that repository has a
second, instance suite; this one has one suite).

**Rationale**: a shape already proven by a release (Okta 0.2.0 and
0.2.1) needs no new design; the differences are only what a Packer
image builder lacks (no instance suite, no OPA lookup, no starter leg:
R8).

**Alternatives considered**: the Google Cloud family's shape (three
packages and a family test harness; more than one plugin needs).

## R4. The plugin's own dependencies

**Decision**: the plugin's manifest keeps its distribution name,
import package, entry point and third-party ranges, and changes only
its pins on the system's SDK, from exact to ranges whose floors are
the versions it is proven with at the cut:

| Name | At the cut | Here |
| --- | --- | --- |
| `cs-image-system-contract` | `>=0.5,<0.6` | `>=0.5,<0.6` (unchanged) |
| `cs-image-system-base` | `==0.2.8` | `>=0.2.8,<0.3` |
| `cs-image-system-hashicorp-utils` | `==0.2.7` | `>=0.2.7,<0.3` |
| `Jinja2`, `python-hcl2`, `pydantic`, `PyYAML` | ranges | unchanged |

Its version becomes 0.2.0 (R9) and its `[project.urls]` name this
repository. Its description is carried as it is (it names the
`amazon-ebs` and `googlecompute` roots and not the docker one: an
incompleteness that predates the move and is not made false by it, so
it waits until the manifest is touched for a reason of its own, as the
constitution's last workflow rule says).

The plugin imports, at the cut, the contract (15 import lines), the kit
(`cs_image_system.base`, 12) and the Terraform library
(`cs_image_system.hashicorp_utils`, 4), and nothing else of the
system: no engine, no other plugin. `just surface-check` and
`packages/packer-plugin/tests/test_keeps_to_the_surface.py` hold it so
(Constitution VI, FR-004).

**Rationale**: FR-004 asks for ranges, none exact. A floor below the
cut's pins would admit releases the plugin was never run with; the
low end of `full-test` proves the floors chosen. Lowering a floor
later is a change no user has asked for.

**Alternatives considered**: the docker family's floors
(`base>=0.2.4`, `hashicorp-utils>=0.2.3`), lower but unproven for this
plugin; rejected.

## R5. What the tests take from the index

**Decision**: the root's `dev` group names, by the range of the
system's line with the cut's release as its floor
(`>=0.1.19.dev1,<0.2`): `cs-image-system-system[testing]` (the command
line and its test kit), `cs-image-system-docker-plugin` (the runtime
the fixture bakes on), and the core plugins the fixture declares
(`ansible`, `bash-mod`, `default-os`, `local-state`,
`posix-identity`); with `pytest`, `ruff`, `pyright`, `reuse` and
`bump-my-version`. An `index-pins` group names, by the same range, the
system's names reached only through another (`cs-image-system-engine`,
and `cs-image-system-tofu-roots`, which the docker family takes), so
the TestPyPI sources apply to them. Every name of the system comes
from TestPyPI and every third-party name from PyPI, both indexes
explicit; `tests/tooling/test_index_pins.py` holds the lock to it.

The docker family is named **without** its `test` extra: that extra
pins `cs-image-system-packer-plugin` exactly at the system's version
(`packages/docker-plugin/pyproject.toml`, line 41 at the cut), which
would fight the workspace's own copy. Nothing else in the group names
this plugin: `cs-image-system-system` does not depend on it (only the
`cs-image-system` meta-package does, and it is not installed here).

The docker family is the one place a runtime is named, and only in
the `dev` group (FR-007), so the runtime can be replaced without
touching the plugin.

**Rationale**: FR-006 and FR-007 ask for a fresh clone that tests with
nothing but the index; the Okta repository's groups did exactly this.
The `.dev` floor is what admits the system's `.dev` line for these
names alone (without it uv prefers 0.1.12, the last final, as the Okta
repository's manifest explains).

**Alternatives considered**: the docker family's `test` extra (pins
this plugin; rejected); a stand-in runtime written here (more code to
prove the same; rejected; the docker family already ships its daemon
stubs, `cs_image_system.docker_runtime.testing`, since 0.1.11).

## R6. The fixture, the golden and the read against the shared golden

**Decision**: `tests/fixture` is a small tree, taken from HERE's shared
fixture (`tests/fixtures/config`) at the cut, holding what the
builder's own folders of the shared golden come from and what the
loader needs to accept it:

- the docker runtime the shared fixture names (`docker-fixture`);
- the image builder `pckr-docker` as the shared fixture writes it
  (`type: packer-docker`, the older key, with its `required_plugins`
  for docker and ansible), so its emission compares byte for byte;
- the container OS builder and the base image `rh10-container`;
- the instance images `imgfile-container` and
  `imgfile-container-chained`, with their two modifications (the shell
  one and the ansible one, `setup_dask.yml`);
- the mod builders (`ansible`, `bash-mod`), a local state backend, and
  the core's POSIX identity with one group and one user, both fixture
  personas on `example.invalid`;
- the fixture's own age identity, as HERE's and the families' fixtures
  carry one.

Anything the loader turns out not to need is left out; anything it
refuses without is added and recorded.

`tests/golden` is the whole emission of a stubbed run of that fixture
(the test kit's `emitted`), written by `just golden-regen`, as the
Okta repository's golden is. `tests/test_golden.py` pins it.

The read against the shared golden (FR-008) covers the files under
`generated/base-image/pckr-docker/` and
`generated/instance-image/pckr-docker/` in HERE's
`tests/fixtures/golden` at the cut: **24 files**, the 15 Packer files
the spec counts plus the 9 the builder stages beside them (the
instance image's `csis-mods` bundle, 8 files, written by
`local_mods.py`, and its copy of `setup_dask.yml`). Each is compared
with its counterpart here; each difference is recorded, file by file,
with its cause (a fixture name, or an explanation). The comparison is a
quickstart step run once by whoever walks it (Q3), reading HERE's
files from the GitHub API at the cut's tag, not a test: Constitution
"Nothing here reads another repository's checkout".

The rest of the golden (what the engine and the other plugins emit for
this fixture: the release roots, the identity roots, the meta-state)
is pinned like the rest, but is not read against the shared golden:
it is not the builder's.

**Rationale**: copying the shared fixture's own entries makes "no file
differs except by the fixture's own names" (US2, scenario 3) something
a diff can show, ideally with no difference at all. A whole-emission
golden is the families' and Okta's form, and the kit already writes
it.

**Alternatives considered**: a golden of the builder's folders alone
(Constitution IV speaks of the fixture's whole output; rejected); a new
fixture with names of its own (every file would then differ; rejected);
a test that fetches HERE's golden (a test reaching the network and
another repository; rejected).

## R7. Every proof HERE holds of the plugin (FR-009)

**Decision**: every one is proven here; none is removed. The plugin's
two test files come with the package and its history. The ten imports
in HERE's seven test files are carried, or rewritten over this
repository's fixture, case by case:

| # | HERE (at the cut) | Case | Here | How |
| ---: | --- | --- | --- | --- |
| 1 | `tests/test_bake_sources.py:195` | `test_an_image_variable_packer_cannot_take_is_refused` | `tests/test_packer_variables.py` | carried as it is (a unit of `packer_builder.image_packer_variable`) |
| 2 | `tests/test_bake_sources.py:241` | `test_a_packer_string_default_is_quoted_and_the_version_variable_says_what_it_emits` | `tests/test_packer_variables.py` | carried as it is (a unit of `packer_builder`) |
| 3 | `tests/test_docker_and_cloud_world_helpers.py:26` | `test_a_docker_builds_record_and_manifest_read_as_dockers` | `tests/test_docker_builds.py` | rewritten: its part that is the plugin's (a Packer manifest at the builder's block path reads, through the docker runtime, as the build's image id) over this fixture; its part about the meta-state's build record is the engine's and the docker family's, and stays HERE's |
| 4 | `tests/test_encrypt_anywhere.py:168` | `test_the_admin_key_provisioner_carries_the_ciphertext` | `tests/test_bake_provisioners.py` | carried (a unit of `bake_provisioners.admin_user_commands`), its ciphertext made with the kit's helpers |
| 5 | `tests/test_output_image_name.py:176` | `test_an_images_entry_names_its_builds_and_the_deferred_lookup` | `tests/test_docker_builds.py` | rewritten over this fixture: an images entry's `output_image_name` template gives `PackerDockerImageBuilder._final_name` and the runtime's deferred lookup pattern |
| 6 | `tests/test_committed_files.py:116` | `test_packers_manifest_is_run_local` | `tests/test_docker_builds.py` | carried over this fixture: the plugin's `MANIFEST_FILENAME` equals the contract's `PACKER_MANIFEST_FILENAME`, and the run's `generated/.gitignore` lists it |
| 7 | `tests/test_container_runtime.py:131` | `test_a_packer_manifest_of_a_docker_build_is_read_as_the_image_id` | `tests/test_docker_builds.py` | carried over this fixture with the docker family's published stubs |
| 8, 9 | `tests/test_container_runtime.py:260`, `:261` | `test_the_packer_plugin_registers_packer_docker` | `tests/test_words.py` | carried, and widened by US2 scenario 2: the bare word, the qualified word and each of the three older keys load as the one builder, each older key with its one line naming `packer` |
| 10 | `tests/test_package_sources.py:197` | the helper `_settle_with`, used by four cases (`test_a_retired_debian_base_settles_onto_the_archive_first_even_with_no_update_policy`, `..._before_its_update_policy`, `test_a_retired_debian_instance_settles_onto_the_archive_before_its_modifications`, `test_a_retired_debian_container_has_its_archive_before_the_runtime_installs_sudo_and_python3`) | `tests/test_bake_provisioners.py` | rewritten as a unit of `bake_provisioners.settle_provisioner`: an OS builder's package-source lines run after the first-boot wait and before the runtime's own settle, bracketed by `SOURCES_WITHOUT_SUDO` and `SOURCES_SUDO_RESTORED`, and nothing after the settle step moves. Which Debian versions are retired, and what lines they get, is the default-os plugin's and stays HERE's |

So SC-003's count is ten of ten proven here, zero removed. HERE's own
cases stay where they are until cs-image-system's own specification
decides what its suite keeps (FR-017).

The other 24 of HERE's 31 test files that mention Packer drive whole
runs whose bakes go through the plugin; what they prove is the engine's,
the runtimes' or the other plugins', and the plugin's part of it is
this repository's golden. Each carried or rewritten case's docstring
names its origin.

**Rationale**: FR-009 asks for each proof, one by one; splitting a case
along the line between the plugin and what stays HERE keeps each half
with its owner.

**Alternatives considered**: carrying the four retired-Debian cases
whole (they need a Debian base and the default-os plugin's archive
rules in this fixture, proving the default-os plugin rather than this
one; rejected).

## R8. The lifecycle and CI

**Decision**: the `Justfile` and the CI as
[contracts/lifecycle.md](contracts/lifecycle.md) says: `just test` is
lint (ruff and `reuse lint`), the type check (pyright, zero errors),
the surface check and pytest under the kit's strict session (a run
that collects nothing or skips anything fails). `just full-test` is
`test`, then the low end of the ranges and the high end resolved
afresh in a scratch copy (`scripts/full-test-legs`, the Okta
repository's legs minus its starter leg).

CI (`ci.yml`) runs `just init`, `just test` and `just public-safe` on
every push to any branch and on every pull request (FR-005), on
`ubuntu-24.04` with uv and just. It installs no Packer: the version
check and every bake are stubbed, and nothing in `test` or
`full-test` runs `packer build` (Constitution III). It installs
OpenTofu only if a test turns out to run the real `tofu` (as the Okta
repository's does), so that the strict session never skips one; the
first green run says which.

**Rationale**: the Okta repository's targets are the system's contract
(the user's rules: the five verbs on every repository) and are known
to work from a fresh clone.

**Alternatives considered**: a starter leg in `full-test` (the Okta
repository renders a starter with its plugin; no starter is this
plugin's, and the system's own legs render the starters; rejected);
`push` to `develop` only (FR-005 says every push; rejected).

## R9. Releasing

**Decision**:

- **Version line**: 0.2.0 first, then patch releases only (the third
  number moves), finals on TestPyPI, as the Okta plugin's line is. The
  manifests carry 0.2.0 from the move, so the first release bumps
  nothing.
- **`scripts/release`**: the Okta repository's script with its names
  changed and its token upload path removed: it never uploads, and it
  reads no upload token. It refuses `pypi` until 1.0; refuses a dirty
  checkout and an existing tag; refuses any version either index ever
  listed for `cs-image-system-packer-plugin` (on 2026-12-07 TestPyPI
  lists 51, the highest 0.1.19.dev1; PyPI 12, up to 0.1.12); waits
  until the floors install; locks; runs `just full-test`; builds;
  commits `release <version>` and tags `v<version>`. Nothing is
  committed or tagged unless `full-test` passed (FR-012). The pushes
  are the operator's.
- **`publish.yml`**: on a pushed `v*` tag in this repository only,
  checks the tag is the plugin's version, builds, and runs
  `uv publish --index testpypi` by trusted publishing from the GitHub
  environment `testpypi`. A file the index already holds is skipped.
- **`just published <version>`** waits (sixty minutes at most) until
  the release installs from TestPyPI, twice in a row (FR-013).
- **What the operator sets first** (FR-011; `docs/RELEASING.md` says
  it, in order): the GitHub environment `testpypi` on this repository
  (it has none on 2026-12-07); then, on TestPyPI's existing project
  `cs-image-system-packer-plugin`, a trusted publisher naming
  `infrastructurebuilder/cs-image-system-packer-plugin`, workflow
  `publish.yml`, environment `testpypi`. No token upload is needed:
  the project exists. HERE's publisher stays until cs-image-system's
  own specification removes it.

**Rationale**: FR-010 to FR-013. A release script that has no upload
path cannot use a token by mistake, which is the strongest form of
"no token anywhere" (SC-004).

**Alternatives considered**: keeping the Okta script's token upload
for an emergency (a path no release here needs; subtraction preferred,
Constitution VII); a `.dev` first release, 0.2.0.dev1 (the Google Cloud
family's habit, useful when the system takes the release at once; here
nothing takes it until cs-image-system's own specification; rejected).

## R10. Two repositories, one name

**Decision**: nothing to build; the rules already separate the lines.
HERE releases the plugin at its own `0.1.x.devN` and pins it exactly
in the `cs-image-system` meta-package, so no system release installs
0.2.x. This repository's releases are `>=0.2.0`, and its release
script refuses every version either index listed. The families' and
Okta's test dependencies (`>=0.1.1x.dev1,<0.2`) keep taking HERE's
copy until each repository widens its range (FR-019).
`docs/RELEASING.md` and the README say so (FR-015).

## R11. A change HERE makes after the cut (FR-018)

**Decision**: before each release here, whoever releases checks
HERE's history of `packages/packer-plugin` after the cut, from GitHub
(`gh api` on the commits of that path on HERE's `develop` since the
cut's date), not from a checkout. An empty answer is recorded with the
release. A change is carried here by the same filter as R2, over the
range since the last carried commit, merged into a feature branch, and
its golden read as R6 reads it. `docs/RELEASING.md` holds the step;
the quickstart walks it once (Q7).

**Rationale**: the release script may not read another repository
(constitution); a documented step with a recorded answer is the
executable form that remains (Constitution II: the record shows it
ran).

**Alternatives considered**: a test that asks GitHub (a test that
reaches the network; rejected); a check inside `scripts/release` over
the network (it already reads the indexes over the network, but asking
it to know HERE's paths ties the release of this repository to the
layout of another; rejected).

## R12. The documents

**Decision**:

- **README** (`packages/packer-plugin/README.md`, carried with its
  history, 951 lines at the cut): its 44 relative links that leave the
  package (`../...`: to the kit's models, HERE's `docs/`, HERE's shared fixture
  and golden, other plugins' READMEs, HERE's tests) become URLs on
  HERE's `develop`, or links to this repository's own documents where
  they now hold the fact (the configuration reference, the fixture,
  the golden). Its 16 links inside the package stay relative. Its install and
  release words are rewritten to FR-015's: an operator does not install
  the plugin by itself; the system installs it; a system released
  before cs-image-system's own specification lands installs the copy
  released with it. Nothing else in it changes.
- **`docs/CONFIGURATION.md`**: the Packer builder's own fields. Its
  prose and examples are taken from HERE's `docs/CONFIGURATION.md`
  section 6 (`cfg/image-builders.yml`, lines 1220 to 1342 at the cut)
  for the parts that are the builder's, with the kit's shared fields
  (`name`, `type`, `is_default`, `executable`, `runtime`,
  `default_machine_type`: `ImageBuilderModel`'s) linked by URL to
  HERE's section 4.1 and section 6. Its **field table is generated**
  (the operator's answer of 2026-12-07; Constitution VIII):
  - `scripts/docs-fields` reads the fields `PackerImageBuilderModel`
    declares itself (at the cut, `required_plugins` alone, not those
    it inherits from the kit), and, for the entries of a list of
    models, that model's fields (`PackerPluginConfig`'s `name`,
    `version`, `source`, `config`, from the Terraform library);
  - each row's name, type and default come from the dataclass fields;
    each meaning from the model's own source: an attribute docstring
    (`#:` comment) on each field the plugin declares, added to
    `packer_models.py` (FR-003 allows these; they change no behaviour).
    The entries' meanings, whose model is the Terraform library's and
    is not this repository's to change, are given by one mapping in
    `scripts/docs-fields`, and the check refuses a field the mapping
    does not name, so a field added upstream cannot go undescribed;
  - the table sits between two marker comments in the page;
    `just docs-fields` rewrites it, `just docs-fields check` compares
    and fails on any difference, and `just test` runs the check (the
    form of HERE's `just quickstart-table [check]`).
  It becomes the one source for these fields; HERE's section 6
  shrinking to a link is cs-image-system's own specification's work
  (FR-017). Until it lands, the fields are described in two places;
  the plan's list of statements made false says so.

  *Alternatives considered*: the table moved by hand, as the families'
  and Okta's were (an exception to Principle VIII; the first draft of
  this plan; the operator chose against it); the table left out (no
  reference for the fields once HERE's section 6 becomes a link);
  meanings for every field in one mapping (the plugin's own meanings
  would then live outside its models, a second source for them).
- **`docs/RELEASING.md`**: how a release is cut, the order of the
  operator's settings (R9), the check of R11, and what a fork changes
  (the `if: github.repository ==` line, the distribution name, its own
  publisher). The Okta repository's document is the model.
- No link in these documents leaves this repository by a relative
  path (SC-007). That is shown by a quickstart step (Q8: every
  relative link in the repository's markdown resolves to a file in the
  checkout), recorded with its result, and not by a test: a test of a
  document's links is a test of form, which Constitution IX does not
  allow.

**Rationale**: FR-014 and FR-015; the Okta repository's documents
show the form.

## R13. The constitution's wording amendment (FR-016)

**Decision**: the amendment 1.0.0 to 1.0.1 is drafted in the tasks and
made only on the operator's approval, asked as its own decision. It
changes three statements and no principle:

1. the Sync Impact Report's "It holds nothing yet; ..." (the record of
   ratification stays as written; the 1.0.1 entry above it says what
   changed);
2. Additional Constraints: "The repository has no code yet; the first
   specification that adds some adds the `Justfile`." becomes a
   statement that the `Justfile` exists;
3. Development Workflow: "The repository starts empty, so its first
   specification describes what it holds." becomes the statement that
   a specification describes changes only.

`specs/README.md`'s opening ("The repository starts empty: its first
specification, 001, says what it holds") is corrected with it.

**Rationale**: the constitution's governance makes amendments the
operator's; the specification asks for the approval and does not
assume it.

## R14. How long things take

Measured on this machine for the sibling repositories: the Okta and
Google Cloud families' `just test` takes about two minutes, `full-test`
about two and a half, a release about four and a half, CI about a
minute and a half, a publish 37 to 66 seconds after the tag. This
repository's own figures are recorded at its first runs.
