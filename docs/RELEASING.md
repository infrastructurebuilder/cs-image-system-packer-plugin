# Releasing the Packer image builder plugin

A release of `cs-image-system-packer-plugin` takes three commands and no
secret:

```sh
just release <part|version>         # full-test, then a commit if a file changed, and the tag v<version>
git push origin HEAD v<version>     # the tag's push publishes it
just published <version>            # waits until the package can be installed from TestPyPI
```

The first runs on the operator's machine. The second hands the tag to
GitHub, and the `Publish` workflow
([.github/workflows/publish.yml](../.github/workflows/publish.yml)) uploads
the build to TestPyPI. The third waits, sixty minutes at most, until the
package at the new version installs from TestPyPI twice in a row, and says
so.

`just release <version> test yes` is the dry form: it says what it would do
and changes nothing.

Before the first release, the operator sets up the trust the `Publish`
workflow publishes by ([below](#what-the-operator-sets-up-first)); before
every release, the operator checks that cs-image-system has not changed its
own copy of the plugin ([below](#before-every-release-has-cs-image-system-changed-its-copy)).

## What `just release` does, and what it refuses

[scripts/release](../scripts/release) works in this order, and changes
nothing before the first step that changes something:

1. **It refuses**, with nothing changed:
   - `pypi` as the index, with exit 2: every release goes to TestPyPI
     alone until the system's first stable release, by the operator's
     standing decision (the system's operations guide says why, in
     [its section on releasing](https://github.com/infrastructurebuilder/cs-image-system-3/blob/develop/docs/OPERATIONS.md#releasing-until-10));
   - a checkout with uncommitted changes to tracked files, or anything
     untracked inside `packages/`;
   - a version already tagged here;
   - a version **either index** (TestPyPI or PyPI) has ever listed for
     `cs-image-system-packer-plugin`. An index never takes a second build
     under a version it held, even a deleted one, and the plugin's earlier
     versions were released from cs-image-system, so many low numbers are
     taken;
   - an index that cannot be asked: it says so rather than guess.
2. With `yes` as the third argument, it stops here and says the plan.
3. It waits, ten minutes at most, until the root manifest's floors on the
   system's packages can be installed from TestPyPI
   ([scripts/installable](../scripts/installable)).
4. It moves the plugin's number in both manifests (none when they already
   carry the version), runs `uv lock`, then `just full-test`, then builds.
5. It commits `release <version>` when the bump or the lock changed a file,
   and makes the annotated tag `v<version>`, at that commit or, when
   nothing changed, at the head as it was.

**Nothing is committed or tagged unless `full-test` passed.** A failure
after the bump leaves the bump uncommitted, with no tag, and the closing
line says how to put the manifests and the lock back.

**The script uploads nothing and reads no upload token.** It has no upload
path at all: a release is published only by its tag's push. The pushes are
the operator's; the closing line names them, then `just published
<version>`.

TestPyPI lists a release minutes before every one of its cache nodes serves
it, so a command that asks for a release just published can fail and need a
rerun. [scripts/installable](../scripts/installable) asks `uv` itself,
afresh and installing nothing, whether given versions can be installed,
every thirty seconds until two yes answers in a row. The release's own wait
for the floors and `just published` are two of its uses; `just lock`,
`just lock-upgrade` and `just init` (which CI runs) are the others. A wait
changes nothing. `full-test`'s legs resolve afresh from the index without a
wait, so a release cut minutes after one of the system's may need its
`full-test` run again.

## What the operator sets up first

The `Publish` workflow uses **trusted publishing**: TestPyPI accepts uploads
for the project from one GitHub repository, one workflow file and one GitHub
environment, and the workflow proves it is them with a short-lived token
GitHub issues to the job. No upload token exists to store, leak or rotate.

The project `cs-image-system-packer-plugin` already exists on TestPyPI: the
plugin's earlier versions were published to it from cs-image-system. So the
publisher is added to the existing project, by one of its owners, and no
token upload is needed to create it. Set up, in this order:

1. **On GitHub**, in this repository: **Settings**, then **Environments**,
   then **New environment**, named `testpypi`, then **Configure
   environment**. It needs no secret. Optionally, under **Deployment
   branches and tags**, choose **Selected branches and tags** and add the
   tag rule `v*`, so only a release tag can use it.
2. **On TestPyPI**, signed in to [test.pypi.org](https://test.pypi.org/) as
   an owner of the project: **Your projects**, then
   `cs-image-system-packer-plugin`, then **Manage**, then **Publishing**.
   Under **Add a new publisher**, the **GitHub** tab:

   | Field | Value |
   | --- | --- |
   | Owner | `infrastructurebuilder` |
   | Repository name | `cs-image-system-packer-plugin` |
   | Workflow name | `publish.yml` |
   | Environment name | `testpypi` |

   Choose **Add**. The project and the repository have the same name here;
   the project is where the publisher is added, the repository is what the
   form asks for.

cs-image-system's own publisher for this project stays listed beside the new
one until cs-image-system's own specification removes it; both may publish,
and a version either has published is refused here.

**A tag pushed before both steps are done** starts a `Publish` run whose
`testpypi` job fails (TestPyPI does not recognise the publisher, or GitHub
has no `testpypi` environment). Nothing is published. Once both steps are
done, rerun the failed job from the run's page on GitHub, or:

```sh
GH_PAGER=cat gh run list --repo infrastructurebuilder/cs-image-system-packer-plugin --workflow publish.yml --limit 1
gh run rerun <run id> --failed --repo infrastructurebuilder/cs-image-system-packer-plugin
```

A job that fails with `invalid-publisher` names the claim TestPyPI did not
recognise; compare it with the four fields above. A repository, workflow
file or environment that is renamed needs its publisher entry changed to
match.

## Before every release: has cs-image-system changed its copy?

The plugin moved here from cs-image-system, which keeps a copy of it in
`packages/packer-plugin` until its own specification removes it. Before each
release, check that nothing has changed there since the last commit carried
here. It reads GitHub, not a checkout:

```zsh
export GH_PAGER=cat
R=infrastructurebuilder/cs-image-system-3
SINCE=2026-12-10T11:30:57Z     # the date, in UTC, of the last commit carried here
gh api "repos/${R}/commits?sha=develop&path=packages/packer-plugin&since=${SINCE}" --jq '.[] | "\(.sha) \(.commit.author.date) \(.commit.message | split("\n")[0])"' | while read -r sha rest; do
  print -r -- "${sha[1,8]} ${rest}"
  gh api "repos/${R}/commits/${sha}" --jq '.files[] | select(.filename | startswith("packages/packer-plugin/")) | "    \(.filename) +\(.additions) -\(.deletions)"'
done
```

`since` is inclusive, so the last carried commit is listed itself. Each
commit listed is one of three kinds:

- **already carried here**: the last carried commit, or one carried since.
- **version only**: its one file is `packages/packer-plugin/pyproject.toml`,
  and its change there moves only `version` or a pin on one of the system's
  own packages. cs-image-system's release commits are these. It is recorded
  with the release and **not carried**: this repository's manifest states
  its own version and ranges.
- **a change**: anything else. It stops the release until it is carried.
  It is carried as the plugin first was: `git-filter-repo --path
  packages/packer-plugin` over cs-image-system's history since the last
  carried commit, merged here with its history, and the golden regenerated
  and read file by file. Then `SINCE` above moves to that commit's date.

An empty answer, or one holding only the first two kinds, is recorded with
the release.

## Two version lines

The plugin has two version lines, and they never meet:

- **cs-image-system's line** is the versions the system releases its own
  copy at, the same number as the system itself. The system's meta-package
  pins its copy exactly, so **every system released before cs-image-system's
  own specification removes the copy installs that copy, not this
  repository's release**. An operator does not install this plugin by
  itself beside the system: the system brings its own.
- **This repository's line** is a line of its own, above every version
  cs-image-system has released: its first release is higher than any number
  either index lists, and `just release` refuses every number either index
  ever listed. Only the third number moves from one release to the next.

Commands here are written with `<version>`. The version the plugin is at is
in [packages/packer-plugin/pyproject.toml](../packages/packer-plugin/pyproject.toml);
what the index holds is on the project's page,
[test.pypi.org/project/cs-image-system-packer-plugin](https://test.pypi.org/project/cs-image-system-packer-plugin/).

## If you fork this repository

A fork can build and test everything as it is: CI needs no secret. It cannot
publish under this project's name, which belongs to its owners on the
index. The `Publish` workflow therefore runs only in this repository (the
`if: github.repository == ...` line of its `build` job), so a fork's tag
push does nothing until the fork makes it its own. To release a fork under
a name of its own:

1. **Choose a new distribution name**, and write it in
   `packages/packer-plugin/pyproject.toml` (`[project] name`) and in
   `NAMES` in [scripts/release](../scripts/release). The name decides the
   plugin's namespace, the qualified form of its builder words: this name
   gives `packer`, so a tree may write `packer/packer`. A new name gives a
   new namespace, and a tree that wrote the old qualified word writes the
   new one; the bare words (`packer`, and the older `packer-ebs`,
   `packer-gce`, `packer-docker`) are unaffected.
2. **Point the workflow at the fork**: change the repository named in the
   `if:` line of `.github/workflows/publish.yml` to `<you>/<your-repo>`.
3. **Register a pending publisher** on TestPyPI: a project that does not
   exist yet is set up from your account, under **Your account**, then
   **Publishing**, then **Add a new pending publisher**, with your new
   project name, your GitHub owner and repository, `publish.yml` and
   `testpypi`. The first upload creates the project, with you as its
   owner.
4. **Create the `testpypi` environment** in your repository, as above.
5. **Release**: `just release <version>`, push the tag, then
   `just published <version>`.
