# Quickstart: proving the move

**Plan**: [plan.md](plan.md) | **Date**: 2026-12-07

The acceptance this specification ends in (Constitution II), walked
step by step at the end of the work, each result recorded in
`tasks.md`. Each box is numbered and versioned; the command whose
output is the check is the last line of its box. Boxes run in `zsh` on
the local machine, from any directory (each starts with its own `cd`).

What each step proves, and where its rules are:
[contracts/lifecycle.md](contracts/lifecycle.md),
[contracts/plugin-surface.md](contracts/plugin-surface.md),
[data-model.md](data-model.md).

## Before you start

- For Q0 to Q9: this repository's `feature/001-relocate-packer-plugin`
  committed and pushed, with every task before the merge done. For Q10
  to Q13: the branch squash-merged into `develop`.
- `just`, `uv` and `gh` on the `PATH`; `gh` signed in to GitHub with
  read access to both repositories.
- No other repository needs to be checked out, except in Q0 and Q13,
  which only ask the siblings' remotes for their heads.

## Q0. The other repositories, before (SC-005)

```zsh
# Q0 -- box 1 of 14 -- v1
export GH_PAGER=cat GIT_PAGER=cat
L=/Volumes/MiniSSD/git/Work/Lynker
for r in cs-image-system-3 cs-image-system-google-cloud cs-image-system-aws cs-image-system-okta cs-image-system-testconfig cs-image-system-starter-tree; do
  print -r -- "${r} $(git -C "${L}/${r}" ls-remote origin refs/heads/develop refs/heads/main | awk '{print substr($1,1,8), $2}' | tr '\n' ' ')"
done | tee "${TMPDIR}/packer-001-siblings-before.txt"
```

Expected: one line per repository with its `develop` and `main` heads,
kept in `${TMPDIR}/packer-001-siblings-before.txt` for Q13.

## Q1. A fresh clone passes its acceptance tests (US1 scenario 1, SC-001)

I don't know how long this will take here; the siblings' `just init`
and `just test` take about two minutes together. This repository's own
figure is recorded at this step.

```zsh
# Q1 -- box 2 of 14 -- v1
T=$(mktemp -d) && cd "${T}" && git clone --branch feature/001-relocate-packer-plugin https://github.com/infrastructurebuilder/cs-image-system-packer-plugin.git clone && cd "${T}/clone" && unset VIRTUAL_ENV
just init
just test 2>&1 | tee "${T}/test.log" | tail -5
```

Expected: `just test` exits 0; its last lines say `passed` with no
`skipped`, `xfailed` or `deselected`. Keep `T` for Q2.

## Q2. Both ends of the ranges (US1 scenario 2, SC-001)

```zsh
# Q2 -- box 3 of 14 -- v1
cd "${T}/clone" && unset VIRTUAL_ENV
just full-test 2>&1 | tee "${T}/full-test.log" | grep -E "^(full-test|leg)|passed|failed|skipped"
```

Expected: the low-end leg and the high-end leg each pass; the closing
line says every leg passed. I don't know how long this will take here.

## Q3. The golden read against the shared golden (US2 scenario 3, FR-008, SC-002)

Reads HERE's files at the cut from GitHub, never from a checkout. If
the cut moved ([research R1](research.md#r1-the-cut)), set `CUT` to
the tag recorded in `tasks.md`.

```zsh
# Q3 -- box 4 of 14 -- v1
export GH_PAGER=cat
CUT=v0.1.19.dev1
R=infrastructurebuilder/cs-image-system-3
S=$(mktemp -d)
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin
gh api "repos/${R}/git/trees/${CUT}?recursive=1" --jq '.tree[] | select(.type=="blob") | .path | select(test("^tests/fixtures/golden/generated/(base|instance)-image/pckr-docker/"))' > "${S}/paths.txt"
while read -r p; do
  mkdir -p "${S}/$(dirname "${p#tests/fixtures/golden/}")"
  gh api -H "Accept: application/vnd.github.raw" "repos/${R}/contents/${p}?ref=${CUT}" > "${S}/${p#tests/fixtures/golden/}"
done < "${S}/paths.txt"
print -r -- "files read: $(wc -l < "${S}/paths.txt")"
diff -r "${S}/generated/base-image/pckr-docker" tests/golden/generated/base-image/pckr-docker; d1=$?
diff -r "${S}/generated/instance-image/pckr-docker" tests/golden/generated/instance-image/pckr-docker; d2=$?
print -r -- "diff exits: base ${d1}, instance ${d2}"
```

Expected: `files read: 24`, and either no difference (`diff exits:
base 0, instance 0`) or only differences each of which `tasks.md`
records with its cause. `diff` compares contents, not file modes.

## Q4. The history reaches back (US1 scenario 3, SC-006)

```zsh
# Q4 -- box 5 of 14 -- v1
export GIT_PAGER=cat
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin
git log --oneline -- packages/packer-plugin | wc -l
git log --follow --format='%h %ad %s' --date=short -- packages/packer-plugin/src/cs_image_system/packer_plugin/packer_image_builder.py | tail -1
```

Expected: at least 94 commits; the oldest line is `74e8fd7c`'s
counterpart, dated 2026-09-16 (filter-repo rewrites the hashes; the
date and subject are HERE's).

## Q5. Configurations behave and emit as before (US2 scenarios 1 and 2)

```zsh
# Q5 -- box 6 of 14 -- v1
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
just pytest tests/test_golden.py tests/test_words.py tests/test_docker_builds.py -v 2>&1 | tail -15
```

Expected: every case passes, none skipped: the fixture validates,
plans and writes its roots through the released system's command line
and core plugins, and its emission equals `tests/golden`; the bare
word, the qualified word and each older key load as the one builder,
each older key with its line naming `packer`.

## Q6. The proofs carried from HERE (FR-009, SC-003)

```zsh
# Q6 -- box 7 of 14 -- v1
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
just pytest packages/packer-plugin/tests tests/test_packer_variables.py tests/test_bake_provisioners.py tests/test_docker_builds.py tests/test_words.py -v 2>&1 | grep -cE " PASSED"
```

Expected: every row of [research R7](research.md#r7-every-proof-here-holds-of-the-plugin-fr-009)
has a passing case, named in `tasks.md`'s record next to its row;
the count printed is the number of cases those files hold.

## Q7. A change HERE made after the cut (FR-018)

```zsh
# Q7 -- box 8 of 14 -- v1
export GH_PAGER=cat
gh api "repos/infrastructurebuilder/cs-image-system-3/commits?sha=develop&path=packages/packer-plugin&since=2026-12-06T20:06:30Z" --jq '.[] | "\(.sha[0:8]) \(.commit.author.date) \(.commit.message | split("\n")[0])"'
```

`since` is the cut commit's date in UTC (`f2afea56`, 2026-12-06
14:06:30 -06:00); if the cut moved, use the date `tasks.md` records.
`since` is inclusive, so the cut commit itself (a release commit, which
moves the plugin's version) may be listed; it is carried. Expected: no line, or only commits already carried here (each named in
`tasks.md`). Any other line stops the release until it is carried.

## Q8. No link leaves the repository by a relative path (FR-014, SC-007)

```zsh
# Q8 -- box 9 of 14 -- v1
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

## Q9. The release refuses what it must (US3 scenarios 2 and 3)

```zsh
# Q9 -- box 10 of 14 -- v1
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
just release 0.1.19.dev1 test yes; print -r -- "held version: exit $?"
just release 0.1.12 test yes; print -r -- "held final: exit $?"
just release 0.2.0 pypi yes; print -r -- "pypi: exit $?"
just release 0.2.0 test yes; print -r -- "plan: exit $?"
print -r -- "changed files: $(git status --short | wc -l | tr -d ' ')"
```

Expected: the first three refuse, naming why, with a non-zero exit;
the fourth says the plan for 0.2.0 and exits 0; `changed files: 0`.
The checkout must be clean and committed when the box starts (the
real form refuses a dirty one; the dry form is run on the same).

**Q0 to Q9 are walked on the pushed feature branch, before the merge.
Q10 to Q13 are walked after the merge, on `develop`.**

## Q10. The settings the index needs (FR-011) -- the operator's

**YOUR DECISION, operator: these two settings are yours to make.** Done
once, before the first tag. Without them a pushed tag publishes
nothing (US3 scenario 4).

1. On GitHub, this repository's **Settings → Environments → New
   environment**, named `testpypi`, with no secrets.
2. On TestPyPI, the project `cs-image-system-packer-plugin` →
   **Manage → Publishing → Add a new publisher**: owner
   `infrastructurebuilder`, repository `cs-image-system-packer-plugin`,
   workflow `publish.yml`, environment `testpypi`. Leave
   cs-image-system-3's publisher in place.

```zsh
# Q10 -- box 11 of 14 -- v1
export GH_PAGER=cat
gh api repos/infrastructurebuilder/cs-image-system-packer-plugin/environments --jq '[.environments[].name]'
```

Expected: `["testpypi"]`. The TestPyPI setting has no command to show
it; its proof is Q12's green Publish run.

## Q11. Cut and publish 0.2.0 (US3 scenario 1, SC-004)

About four and a half minutes for the cut on the siblings; this
repository's own figure is recorded here. The release is cut from a
clean `develop`, after the merge. **The cut and the pushes are each on
the operator's word.** Run Q7 once more just before it (FR-018).

```zsh
# Q11 -- box 12 of 14 -- v1
cd /Volumes/MiniSSD/git/Work/Lynker/cs-image-system-packer-plugin && unset VIRTUAL_ENV
git status --short --branch | head -3
just release 0.2.0
git push origin HEAD v0.2.0
just published 0.2.0
```

Expected: the first line says `## develop...origin/develop` with
nothing under it; the release closes with `release 0.2.0` committed
and `v0.2.0` tagged; after the push, `just published` closes with
`published: v0.2.0 is published and installable`. If the Publish run
fails because the index does not yet trust this repository's workflow
(US3 scenario 4), nothing was published: finish Q10, rerun the failed
job, then run `just published 0.2.0` again.

## Q12. Every run the release started passed, with no token

```zsh
# Q12 -- box 13 of 14 -- v1
export GH_PAGER=cat
R=infrastructurebuilder/cs-image-system-packer-plugin
gh secret list --repo "${R}"; gh secret list --repo "${R}" --env testpypi
gh run list --repo "${R}" --limit 5 --json databaseId,workflowName,headBranch,event,conclusion --jq '.[] | "\(.databaseId) \(.workflowName) \(.headBranch) \(.event) \(.conclusion)"'
```

Expected: no secret listed in either place; the `Publish` run for
`v0.2.0` and the `CI` runs for the release commit's push all
`success`.

## Q13. The other repositories, after (SC-005)

```zsh
# Q13 -- box 14 of 14 -- v1
L=/Volumes/MiniSSD/git/Work/Lynker
for r in cs-image-system-3 cs-image-system-google-cloud cs-image-system-aws cs-image-system-okta cs-image-system-testconfig cs-image-system-starter-tree; do
  print -r -- "${r} $(git -C "${L}/${r}" ls-remote origin refs/heads/develop refs/heads/main | awk '{print substr($1,1,8), $2}' | tr '\n' ' ')"
done > "${TMPDIR}/packer-001-siblings-after.txt"
diff "${TMPDIR}/packer-001-siblings-before.txt" "${TMPDIR}/packer-001-siblings-after.txt" && print -r -- "no other repository moved"
```

Expected: `no other repository moved`. A head that moved for a reason
of that repository's own (another specification's work) is recorded
in `tasks.md` with the commit, to show it was not this one's.
