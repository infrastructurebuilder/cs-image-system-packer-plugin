# Contract: the repository's lifecycle commands

**Plan**: [../plan.md](../plan.md) | **Date**: 2026-12-07

What a plugin author, the operator who releases, and CI may rely on.
Every command runs from the repository's root; every Python tool runs
through `uv run`. The Okta plugin's repository holds the same commands
and is the model (research [R3](../research.md#r3-the-repositorys-shape),
[R8](../research.md#r8-the-lifecycle-and-ci)).

## The five lifecycle targets

| Command | Does | Fails when | Changes |
| --- | --- | --- | --- |
| `just init` | waits until every version `uv.lock` takes from TestPyPI installs, then `uv sync --locked --all-extras` | the lock is stale, or a locked version never becomes installable within ten minutes | `.venv` only |
| `just build` | `uv build --all-packages`: the plugin's wheel and sdist in `dist/` (the workspace root is never built) | the build fails | `dist/` |
| `just test` | `lint` (ruff, `reuse lint`), `typecheck` (pyright, zero errors), `surface-check`, `docs-fields check`, `pytest` under the kit's strict session | anything fails, any test is skipped, nothing is collected, or `docs/CONFIGURATION.md`'s field table differs from the models | nothing |
| `just full-test` | `test`, then `scripts/full-test-legs`: the plugin's own tests and its surface check at the low end of its ranges (one `lowest-direct` install from both indexes of the plugin, its own requirements on the system, and the root's `dev` and `index-pins` groups: research [R8](../research.md#r8-the-lifecycle-and-ci)), and at the high end resolved afresh in a scratch copy | any leg fails or skips | nothing in the checkout (`uv.lock` is never rewritten) |
| `just release <part\|version> [test\|pypi] [yes]` | [below](#release) | [below](#release) | [below](#release) |

## The helpers

| Command | Does |
| --- | --- |
| `just lock` | waits until the root manifest's floors install, then `uv lock` |
| `just lock-upgrade` | moves the lock to the newest releases the ranges allow, waiting for them to install, and syncs |
| `just published <version> [minutes]` | waits (sixty minutes by default) until `cs-image-system-packer-plugin==<version>` installs from TestPyPI twice in a row; says so; changes nothing |
| `just lint`, `just typecheck`, `just surface-check`, `just pytest [args]` | the parts of `test`, alone |
| `just lint-fix` | sorts imports and applies ruff's safe fixes over `packages`, `tests` and `scripts`; whoever runs it reviews the diff. It is no part of `test` |
| `just docs-fields [check]` | writes `docs/CONFIGURATION.md`'s field table from the plugin's models (between its two marker comments); with `check`, compares instead and fails on any difference, or on an entry field the generator has no meaning for |
| `just golden-regen` | rewrites `tests/golden` from a stubbed run of `tests/fixture`; every rewritten file is then read |
| `just public-safe` | the system's own scanner over the tree, with the fixture's configuration |

## Release

`just release <part|version> [index] [dry]`, through `scripts/release`.

- **Index**: `test` (TestPyPI) is the default and the only one taken;
  `pypi` is refused, naming the reason, with exit 2, before anything
  is asked or changed (until cs-image-system's 1.0).
- **Dry**: `yes` as the third argument says the plan and changes
  nothing.
- **Refusals, before anything changes**: a dirty checkout; a local tag
  `v<version>`; any version that TestPyPI or PyPI ever listed for
  `cs-image-system-packer-plugin`; a version not of the form
  `X.Y.Z`.
- **In order**: the wait until the floors install; the bump of the two
  manifests (none when they already carry the version, as 0.2.0's
  release does); `uv lock`; `just full-test`; `uv build`; the commit
  `release <version>`, made only when the bump or the lock changed a
  file; the annotated tag `v<version>`, at that commit or, when
  nothing changed, at the head as it was.
- **Never**: an upload. The script has no upload path and reads no
  upload token. Publishing is the Publish workflow's, from the pushed
  tag.
- **On failure after the bump**: nothing is committed or tagged, and
  the closing line says how to put the manifests and the lock back.
- **The pushes** of the branch and the tag are the operator's; the
  closing line names them, then `just published <version>`.

## CI

| Workflow | When | Does |
| --- | --- | --- |
| `CI` (`.github/workflows/ci.yml`) | every push to a branch (`branches: ['**']`; a tag's push starts `Publish` alone), every pull request, by hand | `just init`, `just test`, `just public-safe` on `ubuntu-24.04` |
| `Publish` (`.github/workflows/publish.yml`) | a pushed `v*` tag, in `infrastructurebuilder/cs-image-system-packer-plugin` only | checks the tag is the plugin's version; builds; `uv publish --index testpypi` by trusted publishing in the GitHub environment `testpypi`; a file the index already holds is skipped |

Neither workflow holds or reads an upload token. Neither runs Packer
or reaches a daemon or a cloud.
