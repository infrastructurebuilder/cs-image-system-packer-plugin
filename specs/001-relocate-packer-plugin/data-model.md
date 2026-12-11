# Data model: The Packer image builder is built, tested and released from this repository

**Plan**: [plan.md](plan.md) | **Date**: 2026-12-07

The move adds no data the plugin reads or writes: its fields and its
emission are as at the cut, and its models gain only the written
meaning of each field they declare (FR-003, FR-014). What this page
models is the move itself: the things it names, what each holds, and
the states the release passes through.

## The plugin

| Field | Value | Rule |
| --- | --- | --- |
| distribution | `cs-image-system-packer-plugin` | unchanged (FR-001) |
| import package | `cs_image_system.packer_plugin` | unchanged |
| entry point | group `cs_image_system.plugins.image`, name `packer_plugin`, value `cs_image_system.packer_plugin.main:initialize` | unchanged |
| registered words | `packer`; older keys `packer-ebs`, `packer-gce`, `packer-docker`; the version checker of the `packer` executable | unchanged; each older key still logs its one line naming `packer` |
| version | `0.2.0` from the move | never one either index listed (FR-010) |
| system dependencies | contract `>=0.5.8,<0.6` (floor raised at T023), base `>=0.2.11,<0.3`, hashicorp-utils `>=0.2.8,<0.3` | ranges only (FR-004; [research R4](research.md#r4-the-plugins-own-dependencies)) |
| sources | 7 modules, 1,482 lines at the cut | byte-identical to the cut, except a meaning written on each field the builder declares itself, which the reference's table is generated from (FR-003, FR-014) |

## The cut

| Field | Value |
| --- | --- |
| repository | cs-image-system-3 |
| commit | `d3e539f1`, tag `v0.1.22.dev1` (or as [research R1](research.md#r1-the-cut) moves it) |
| paths carried | `packages/packer-plugin` (100 commits) |
| history kept on | the kept branch `feature/001-relocate-packer-plugin`, pushed and never deleted; `develop` holds the carried files as the squash commit (FR-002, SC-006) |
| recorded in | this specification's `tasks.md` |

## A carried proof

One row per proof FR-009 lists ([research R7](research.md#r7-every-proof-here-holds-of-the-plugin-fr-009)).

| Field | Meaning |
| --- | --- |
| origin | HERE's file and line at the cut, and the case's name |
| here | the file and case that prove it here |
| how | carried as it is; rewritten over this fixture; rewritten to assert the behaviour where HERE's case asserts words (Constitution IX); or split, naming the half that stays HERE's and why |
| state | proven here (a passing case) or removed (with its reason); never unaccounted (SC-003) |

## A golden file read

One row per file under the builder's folders of HERE's shared golden
(24 at the cut; [research R6](research.md#r6-the-fixture-the-golden-and-the-read-against-the-shared-golden)).

| Field | Meaning |
| --- | --- |
| shared path | its path under HERE's `tests/fixtures/golden/` at the cut |
| here path | its path under `tests/golden/` |
| result | identical; or differs, with each difference named (a fixture name, or an explanation) |

Zero unexplained differences is SC-002.

## A release

States, in order; each moves only when the one before it holds.

1. **probed**: `just release <part> test yes` says the plan; nothing
   changed.
2. **cut**: `just release <part>` passed `full-test`, committed
   `release <version>` if the bump or the lock changed a file, and
   tagged `v<version>` at that commit, or at the head as it was when
   nothing changed (0.2.0's case: the manifests carry it from the
   move). A failure before this leaves nothing committed or tagged
   (FR-012).
3. **pushed**: the operator pushed the branch and the tag.
4. **published**: the Publish run uploaded the distribution to
   TestPyPI by trusted publishing; no token was used.
5. **installable**: `just published <version>` saw it install twice in
   a row (FR-013).

A release that stops between 3 and 4 because the index does not yet
trust this repository's workflow (US3 scenario 4) has published
nothing; it is resumed by rerunning the failed Publish job once the
operator has set the publisher ([research R9](research.md#r9-releasing)).
Whether that is run on purpose once, or stays documented, is the
operator's decision at T049; the default is documented only.

## The other repositories' changes

Not this specification's to make (FR-017, FR-019); named in the plan's
[statements made false](plan.md#statements-this-change-makes-false-principle-x).
