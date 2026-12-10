# Quickstart: proving the move

**Plan**: [plan.md](plan.md) | **Date**: 2026-12-07

The acceptance this specification ends in (Constitution II), walked
step by step at the end of the work, each result recorded in
`tasks.md`. Each box is numbered and versioned; the command whose
output is the check is the last line of its box. Boxes run in `zsh` on
the local machine, from any directory (each starts with its own `cd`,
or needs none).

There are sixteen boxes. There were fourteen until 2026-12-07, when
Q11 became three, so every box carries a new version; the line under
each box says what changed in it.

What each step proves, and where its rules are:
[contracts/lifecycle.md](contracts/lifecycle.md),
[contracts/plugin-surface.md](contracts/plugin-surface.md),
[data-model.md](data-model.md).

## Before you start

- Q0 is walked before any work starts (T002). For Q1 to Q9: this
  repository's `feature/001-relocate-packer-plugin` committed and
  pushed, with every task before the merge done. For Q10 to Q13: the
  branch squash-merged into `develop`.
- `just`, `uv` and `gh` on the `PATH`; `gh` signed in to GitHub with
  read access to both repositories; `git` reaching GitHub over SSH, as
  the operator's checkouts do.
- No other repository needs to be checked out. Q0 and Q13 ask GitHub
  for the siblings' heads by each repository's address, and read no
  local checkout.

## Q0. The other repositories, before (SC-005)

```zsh
# Q0 -- box 1 of 16 -- v2
for r in cs-image-system-3 cs-image-system-gcp-plugin cs-image-system-aws cs-image-system-okta cs-image-system-testconfig cs-image-system-starter-tree; do
  print -r -- "${r} $(git ls-remote "git@github.com:infrastructurebuilder/${r}.git" refs/heads/develop refs/heads/main | awk '{print substr($1,1,8), $2}' | tr '\n' ' ')"
done
```

Expected: one line per repository with its `develop` head and, where
it has one, its `main` head. T002 copies the six lines into
`tasks.md`'s record; Q13 is compared with that record.

v2: asks GitHub by each repository's address instead of through its
local checkout; names the Google Cloud family's repository as it is
now (`cs-image-system-gcp-plugin`); keeps no file under `TMPDIR`,
because the record holds the lines.

## Q1. A fresh clone passes its acceptance tests (US1 scenario 1, SC-001)

I don't know how long this will take here; the siblings' `just init`
and `just test` take about two minutes together. This repository's own
figure is recorded at this step.

```zsh
# Q1 -- box 2 of 16 -- v2
T=$(mktemp -d) && cd "${T}" && git clone --branch feature/001-relocate-packer-plugin https://github.com/infrastructurebuilder/cs-image-system-packer-plugin.git clone && cd "${T}/clone" && unset VIRTUAL_ENV
just init
just test 2>&1 | tee "${T}/test.log" | tail -5; print -r -- "just test: exit ${pipestatus[1]}"
```

Expected: the last line is `just test: exit 0`; the lines above it say
`passed` with no `skipped`, `xfailed` or `deselected`. Keep `T` for
Q2.

v2: the last line prints `just test`'s own exit status, which the pipe
into `tail` hid.

## Q2. Both ends of the ranges (US1 scenario 2, SC-001)

I don't know how long this will take here; the siblings' `just
full-test` takes about two and a half minutes.

```zsh
# Q2 -- box 3 of 16 -- v2
cd "${T}/clone" && unset VIRTUAL_ENV
just full-test 2>&1 | tee "${T}/full-test.log" | grep -E "^(full-test|leg)|passed|failed|skipped"; print -r -- "just full-test: exit ${pipestatus[1]}"
```

Expected: the low-end leg and the high-end leg each pass; the closing
line of `full-test` says every leg passed; the last line is `just
full-test: exit 0`.

v2: the last line prints `just full-test`'s own exit status, which the
pipe into `grep` hid.

## Q3. The golden read against the shared golden (US2 scenario 3, FR-008, SC-002)

Reads HERE's files at the cut from GitHub, never from a checkout. If
the cut moved ([research R1](research.md#r1-the-cut)), set `CUT` to
the tag recorded in `tasks.md`. I don't know how long this will take:
it makes one request to GitHub for each of the 24 files.

```zsh
# Q3 -- box 4 of 16 -- v3
export GH_PAGER=cat
CUT=v0.1.22.dev1
R=infrastructurebuilder/cs-image-system-3
S=$(mktemp -d)
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin
gh api "repos/${R}/git/trees/${CUT}?recursive=1" --jq '.tree[] | select(.type=="blob") | .path | select(test("^tests/fixtures/golden/generated/(base|instance)-image/pckr-docker/"))' > "${S}/paths.txt"
while read -r p; do
  mkdir -p "${S}/$(dirname "${p#tests/fixtures/golden/}")"
  gh api -H "Accept: application/vnd.github.raw" "repos/${R}/contents/${p}?ref=${CUT}" > "${S}/${p#tests/fixtures/golden/}"
done < "${S}/paths.txt"
print -r -- "files read: $(wc -l < "${S}/paths.txt" | tr -d ' ')"
diff -r "${S}/generated/base-image/pckr-docker" tests/golden/generated/base-image/pckr-docker; d1=$?
diff -r "${S}/generated/instance-image/pckr-docker" tests/golden/generated/instance-image/pckr-docker; d2=$?
print -r -- "diff exits: base ${d1}, instance ${d2}"
```

Expected: `files read: 24`, and either no difference (`diff exits:
base 0, instance 0`) or only differences each of which `tasks.md`
records with its cause. `diff` compares contents, not file modes.

v2: `files read:` prints the bare number (macOS pads the count `wc`
gives). v3: the cut moved to `v0.1.22.dev1` (research R1, 2026-12-10).

## Q4. The history reaches back, on the kept branch (US1 scenario 3, SC-006)

```zsh
# Q4 -- box 5 of 16 -- v3
export GIT_PAGER=cat
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin
B=feature/001-relocate-packer-plugin
P=packages/packer-plugin/src/cs_image_system/packer_plugin
for f in packer_image_builder.py bake_provisioners.py local_mods.py; do
  print -r -- "${f}: $(git log --follow --format='%h %ad %s' --date=short "${B}" -- "${P}/${f}" | tail -1)"
done
print -r -- "commits on the kept branch: $(git log --oneline "${B}" -- packages/packer-plugin | wc -l | tr -d ' ')"
old=$(git log --format='%H' "${B}" -- packages/packer-plugin | tail -1)
git fetch -q origin "${B}"
print -r -- "origin holds the first carried commit on: $(git branch -r --contains "${old}" | tr -d ' ' | tr '\n' ' ')"
```

Expected: each of the three files' oldest line is `74e8fd7c`'s
counterpart, dated 2026-09-16 (filter-repo rewrites the hashes; the
date and subject are HERE's): each file is followed back through its
rename ([research R2](research.md#r2-carrying-the-history)).
`commits on the kept branch:` says 100 or more; the fetch prints
nothing; and the last line names
`origin/feature/001-relocate-packer-plugin`. Walked before the
history's first push (T025), the last line names no branch, and that
is expected there and nowhere else.

The history is the kept branch's (clarified 2026-12-07). The branch
is finished by a squash-merge, so `develop` and the release's tag hold
the carried files as one commit, and the last line never names
`origin/develop`. That is why the branch is pushed and never deleted,
and why this box is walked once more after the merge (T048).

v3: follows all three files that were renamed inside the path
(`packer_image_builder.py`, `bake_provisioners.py`, `local_mods.py`),
not the first alone. v2 had moved the check to the kept branch.

## Q5. Configurations behave and emit as before (US2 scenarios 1 and 2)

A part of what Q1 ran, so it takes no longer than Q1's recorded time.

```zsh
# Q5 -- box 6 of 16 -- v2
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
just pytest tests/test_golden.py tests/test_words.py tests/test_docker_builds.py -v 2>&1 | tail -15; print -r -- "pytest: exit ${pipestatus[1]}"
```

Expected: `pytest: exit 0`, every case passed and none skipped. What
they show: the fixture's emission by a stubbed run of the released
system's test kit equals `tests/golden`; the released system's command
line validates the fixture, and its `generate` writes the builder's
roots as the golden holds them (scenario 1); the bare word, the
qualified word and each older key load as the one builder, and each
older key logs exactly one line, which the case counts without
asserting its words (scenario 2).

v2: the last line prints pytest's own exit status; the expected text
names the command-line case and says the older keys' line is counted,
not read.

## Q6. The proofs carried from HERE (FR-009, SC-003)

A part of what Q1 ran, so it takes no longer than Q1's recorded time.

```zsh
# Q6 -- box 7 of 16 -- v2
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
just pytest packages/packer-plugin/tests tests/test_packer_variables.py tests/test_bake_provisioners.py tests/test_docker_builds.py tests/test_words.py tests/test_version_check.py -v > "${TMPDIR}/packer-001-q6.log" 2>&1; e=$?
grep -E " (FAILED|ERROR|SKIPPED|XFAIL|XPASS)" "${TMPDIR}/packer-001-q6.log"
print -r -- "pytest: exit ${e}; passed: $(grep -cE " PASSED" "${TMPDIR}/packer-001-q6.log")"
```

Expected: no line before the last (the `grep` finds no case that
failed, errored or was skipped); `pytest: exit 0`; and `passed:` gives
the number T030's record states for these files. Every row of
[research R7](research.md#r7-every-proof-here-holds-of-the-plugin-fr-009)
has a passing case, named in `tasks.md`'s record next to its row.

v2: runs `tests/test_version_check.py` too (R7 row 11); prints any
case that did not pass and pytest's own exit status; the count is
compared with T030's record instead of being left unstated.

## Q7. A change HERE made after the cut (FR-018)

```zsh
# Q7 -- box 8 of 16 -- v3
export GH_PAGER=cat
R=infrastructurebuilder/cs-image-system-3
gh api "repos/${R}/commits?sha=develop&path=packages/packer-plugin&since=2026-12-10T11:30:57Z" --jq '.[] | "\(.sha) \(.commit.author.date) \(.commit.message | split("\n")[0])"' | while read -r sha rest; do
  print -r -- "${sha[1,8]} ${rest}"
  gh api "repos/${R}/commits/${sha}" --jq '.files[] | select(.filename | startswith("packages/packer-plugin/")) | "    \(.filename) +\(.additions) -\(.deletions)"'
done
```

`since` is the cut commit's date in UTC (`d3e539f1`, 2026-12-10
05:30:57 -06:00); if the cut moved, use the date `tasks.md` records.
`since` is inclusive, so the cut commit itself is listed: it is the
cut, already here.

Expected: under each commit, the files it changed in the path. Each
listed commit is one of three kinds, and `tasks.md` records which:

- **already carried here**: the cut itself, or a commit a later task
  carried;
- **version only**: its one file is
  `packages/packer-plugin/pyproject.toml`, and on GitHub its change
  there moves only `version` or a pin on one of the system's own
  packages. HERE's release commits are these. It is recorded and not
  carried: this repository's manifest states its own version and
  ranges;
- **a change**: anything else. It stops the release until it is
  carried (FR-018; [research R11](research.md#r11-a-change-here-makes-after-the-cut-fr-018)).

v2: lists, under each commit, the files it changed in the path, so a
version-only commit can be told from a change; the text says which
commits are recorded and which are carried. v3: the cut moved to
`v0.1.22.dev1` (research R1, 2026-12-10), and `since` with it.

## Q8. No link leaves the repository by a relative path (FR-014, SC-007)

```zsh
# Q8 -- box 9 of 16 -- v2
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin
uv run --no-project python - <<'EOF'
import re, pathlib
root = pathlib.Path.cwd().resolve()
bad = []
for md in root.rglob("*.md"):
    if any(part in {".venv", ".git", "specs", ".specify", ".claude", "node_modules"} for part in md.relative_to(root).parts):
        continue
    for target in re.findall(r"\]\(([^)#\s]+)", md.read_text()):
        if re.match(r"^[a-z]+:", target):
            continue
        dest = (md.parent / target).resolve()
        if not dest.is_relative_to(root) or not dest.exists():
            bad.append(f"{md.relative_to(root)} -> {target}")
print("\n".join(bad) or "every relative link resolves inside the repository")
EOF
```

Expected: `every relative link resolves inside the repository`.

v2: only the count in the first line changed (sixteen boxes); the
script is the same.

## Q9. The release refuses what it must (US3 scenario 2)

I don't know how long this will take here. The four dry forms change
nothing; one that gets as far as its probes asks the two indexes.

```zsh
# Q9 -- box 10 of 16 -- v2
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
just release 0.1.19.dev1 test yes; print -r -- "not a release version: exit $?"
just release 0.1.12 test yes; print -r -- "held version: exit $?"
just release 0.2.0 pypi yes; print -r -- "pypi: exit $?"
just release 0.2.0 test yes; print -r -- "plan: exit $?"
print -r -- "changed files: $(git status --short | wc -l | tr -d ' ')"
```

Expected: the first three refuse with a non-zero exit: the first
because `0.1.19.dev1` is not of the form `X.Y.Z`, the second because
an index holds 0.1.12, the third because PyPI is refused until 1.0.
The fourth says the plan for 0.2.0
and exits 0; `changed files: 0`. The checkout must be clean and
committed when the box starts (the real form refuses a dirty one; the
dry form is run on the same).

US3 scenario 3 (acceptance tests that do not pass leave nothing
committed, tagged or published) is not walked here: making `full-test`
fail in a real checkout would mean breaking it. Its proof is T031's
case, in a scratch repository, and it runs in Q1's `just test`.

v2: the first label says why that version is refused; `0.1.12` is
labelled as the held version; the heading and the text say where
scenario 3 is proven.

**Q1 to Q9 are walked on the pushed feature branch, before the merge
(Q0 before any work, at T002). Q10 to Q13 are walked after the merge,
on `develop`, and Q4 once more with them: it reads the kept branch
wherever it is walked.**

## Q10. The settings the index needs (FR-011) -- the operator's

**YOUR DECISION, operator, asked first (T049): is US3 scenario 4 to be
seen happening once?** That would mean pushing the tag in Q11 *before*
setting 2 below, watching the Publish run fail with nothing published,
then making setting 2 and rerunning the failed job. **Default, if you
say nothing: no.** Both settings are made before the first tag, and
scenario 4 stays documented in `docs/RELEASING.md`.

**YOUR DECISION, operator: these two settings are yours to make.** Done
once, before the first tag (unless you chose to see scenario 4).
Without them a pushed tag publishes nothing (US3 scenario 4).

1. On GitHub, this repository's **Settings → Environments → New
   environment**, named `testpypi`, with no secrets.
2. On TestPyPI, the project `cs-image-system-packer-plugin` →
   **Manage → Publishing → Add a new publisher**: owner
   `infrastructurebuilder`, repository `cs-image-system-packer-plugin`,
   workflow `publish.yml`, environment `testpypi`. Leave
   cs-image-system-3's publisher in place.

```zsh
# Q10 -- box 11 of 16 -- v2
export GH_PAGER=cat
gh api repos/infrastructurebuilder/cs-image-system-packer-plugin/environments --jq '[.environments[].name]'
```

Expected: `["testpypi"]`. The TestPyPI setting has no command to show
it; its proof is Q12's green Publish run.

v2: only the count in the first line changed (sixteen boxes); the
decision about scenario 4 is new, above the settings.

## Q11. Cut and publish 0.2.0 (US3 scenario 1, SC-004)

The release is cut from a clean `develop`, after the merge. **The cut
(box 13) and the pushes (box 14) are each on the operator's word.**
Run Q7 once more just before box 13 (FR-018; T050).

### Q11a. `develop` is clean and is origin's

```zsh
# Q11a -- box 12 of 16 -- v2
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
git fetch -q origin develop
git status --short --branch | head -3
```

Expected: one line, `## develop...origin/develop`, with no `ahead` or
`behind` in it and nothing under it.

v2: Q11 was one box of four commands; it is three boxes now, each
ending in its own check. This one adds the fetch, so the comparison is
with origin as it is.

### Q11b. The cut -- on the operator's word

About four and a half minutes on the siblings (the wait for the
floors, the lock, `full-test`, the build); this repository's own
figure is recorded here.

```zsh
# Q11b -- box 13 of 16 -- v1
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
just release 0.2.0; e=$?
print -r -- "release: exit ${e}; tags at HEAD: $(git tag --points-at HEAD | tr '\n' ' '); commits ahead of origin: $(git rev-list --count origin/develop..HEAD)"
```

Expected: `release: exit 0; tags at HEAD: v0.2.0`, and `commits ahead
of origin:` is `0` or `1`. It is `0` when the release changed no file,
which is what 0.2.0 should do: the manifests carry the version from
the move and the lock is current, so nothing is committed and the tag
marks `develop`'s head as it was. It is `1` when the lock moved and
the script committed `release 0.2.0`. Either way the tagged commit is
the release.

### Q11c. The pushes, then installable -- on the operator's word again

I don't know how long this will take here. On the siblings the Publish
run finished 37 to 66 seconds after the tag; `just published` waits
sixty minutes at most.

```zsh
# Q11c -- box 14 of 16 -- v1
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
git push origin HEAD v0.2.0
just published 0.2.0
```

Expected: `just published` closes with `published: v0.2.0 is published
and installable`. If the Publish run fails because the index does not
yet trust this repository's workflow (US3 scenario 4), nothing was
published: finish Q10, rerun the failed job, then run `just published
0.2.0` again.

## Q12. Every run the release started passed, with no token

```zsh
# Q12 -- box 15 of 16 -- v2
export GH_PAGER=cat
R=infrastructurebuilder/cs-image-system-packer-plugin
gh secret list --repo "${R}"; gh secret list --repo "${R}" --env testpypi
print -r -- "tagged commit: $(gh api "repos/${R}/commits/v0.2.0" --jq '.sha[0:8]')"
gh run list --repo "${R}" --limit 8 --json databaseId,workflowName,headBranch,headSha,event,conclusion --jq '.[] | "\(.databaseId) \(.workflowName) \(.headBranch) \(.headSha[0:8]) \(.event) \(.conclusion)"'
```

Expected: no secret listed in either place. In the list of runs, the
`Publish` run whose branch column is `v0.2.0` says `success`, and the
`CI` run on `develop` whose commit is the tagged commit says
`success`. That run belongs to whichever push put the commit on
`develop`: an earlier push when the release committed nothing, the
release commit's push otherwise. No `CI` run has `v0.2.0` in its
branch column: a tag's push starts `Publish` alone.

v2: prints the tagged commit and each run's commit, because at 0.2.0
there may be no release commit to name the `CI` run by.

## Q13. The other repositories, after (SC-005)

```zsh
# Q13 -- box 16 of 16 -- v2
for r in cs-image-system-3 cs-image-system-gcp-plugin cs-image-system-aws cs-image-system-okta cs-image-system-testconfig cs-image-system-starter-tree; do
  print -r -- "${r} $(git ls-remote "git@github.com:infrastructurebuilder/${r}.git" refs/heads/develop refs/heads/main | awk '{print substr($1,1,8), $2}' | tr '\n' ' ')"
done
```

Expected: the six lines equal, head for head, the six T002 recorded
from Q0: no other repository moved. A head that moved for a reason of
that repository's own (another specification's work) is recorded in
`tasks.md` with the commit, to show it was not this one's.

v2: the same loop as Q0's v2, compared with T002's record instead of
with a file under `TMPDIR`, which may be gone by the time the release
is cut.
