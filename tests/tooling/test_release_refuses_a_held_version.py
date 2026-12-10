# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""scripts/release: a release of the plugin never reuses a version an index
has listed for it (its 0.1.x were released from cs-image-system-3), never
guesses when the index cannot be asked, waits for the floors before it
locks, uploads nothing, and leaves no commit and no tag when it fails.

Carried from the Okta plugin's repository: its
``tests/tooling/test_release_refuses_a_held_version.py``, and the three
cases of its ``tests/tooling/test_installable.py`` that load
``scripts/release`` (with their helpers ``_release`` and ``_index_of``,
and a copy of ``_after``). No case asserts the words the script prints
(Constitution IX): each asserts the exit code or the exception's type,
which calls were made and in what order (the stand-ins record them), and
that nothing changed. The index and every command are answered by
stand-ins, but for git in the last case, which runs in a scratch
repository; nothing reaches the network.
"""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "release"
PLUGIN = "cs-image-system-packer-plugin"
TOKENS = ("UV_PUBLISH_TOKEN", "TEST_PYPI_TOKEN", "PYPI_TOKEN")


def _load() -> Any:
    loader = importlib.machinery.SourceFileLoader("packer_release", str(SCRIPT))
    spec = importlib.util.spec_from_loader("packer_release", loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def _index(listed: dict[str, list[str]]):
    def fetch(url: str) -> bytes | None:
        name = url.split("/pypi/")[1].split("/")[0]
        if name not in listed:
            return None                                   # a name the index does not know
        return json.dumps({"releases": {v: [] for v in listed[name]}}).encode()
    return fetch


def _after(argv: list[str], flag: str) -> str:
    return argv[argv.index(flag) + 1]


def _index_of(ran: list[list[str]], *words: str) -> int:
    return next(i for i, cmd in enumerate(ran) if all(w in cmd for w in words))


def _changes(ran: list[list[str]]) -> list[list[str]]:
    """The recorded commands that change something: a bump, a lock, a build, a commit, a tag, an upload."""
    return [cmd for cmd in ran if "bump" in cmd or cmd[:2] in (["uv", "lock"], ["uv", "build"], ["uv", "publish"])
            or cmd[:2] == ["git", "commit"] or (cmd[:2] == ["git", "tag"] and "--list" not in cmd)]


# -- the indexes --------------------------------------------------------------------------------------------------


def test_a_version_the_plugin_ever_held_is_found():
    release = _load()
    fetch = _index({PLUGIN: ["0.1.10", "0.1.11", "0.1.12"]})
    for version in ("0.1.10", "0.1.11", "0.1.12"):
        for index in ("test", "pypi"):
            assert release.held(version, index, fetch) == [PLUGIN]


def test_a_version_none_holds_is_free():
    release = _load()
    assert release.held("0.2.0", "test", _index({PLUGIN: ["0.1.12"]})) == []
    assert release.held("0.2.0", "pypi", _index({})) == []          # a name the index does not know


def test_an_index_that_cannot_be_asked_refuses_rather_than_guess():
    release = _load()

    def down(url: str) -> bytes | None:
        raise release.Refused("the index could not be asked")
    with pytest.raises(release.Refused):
        release.held("0.2.1", "pypi", down)


# -- the release, its commands recorded ---------------------------------------------------------------------------


def _release(monkeypatch, tmp_path: Path, wait_says_no: bool = False,
             listed: dict[str, list[str]] | None = None) -> tuple[Any, list[list[str]]]:
    """scripts/release with every command it runs recorded and answered here, and the indexes answered as
    ``listed`` says ({index: versions it lists for the plugin}); nothing is bumped, built or tagged."""
    release = _load()
    ran: list[list[str]] = []

    def sh(*cmd: str, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess[str]:
        ran.append(list(cmd))
        if wait_says_no and "scripts/installable" in cmd:
            raise release.Refused(f"`{' '.join(cmd)}` failed (exit 1)")
        return subprocess.CompletedProcess(list(cmd), 0, "0.2.0\n" if cmd[-1] == "current_version" else "", "")
    monkeypatch.setattr(release, "sh", sh)
    monkeypatch.setattr(release, "held", lambda version, index, fetch=None: [
        PLUGIN for v in (listed or {}).get(index, []) if v == version])
    monkeypatch.setattr(release, "ROOT", tmp_path)
    for name in TOKENS:
        monkeypatch.delenv(name, raising=False)
    return release, ran


@pytest.mark.parametrize("listed", [{"test": ["0.2.0"]}, {"pypi": ["0.2.0"]}], ids=["testpypi", "pypi"])
@pytest.mark.parametrize("dry", [True, False], ids=["dry", "real"])
def test_a_version_either_index_ever_held_refuses_the_release(monkeypatch, tmp_path, listed, dry):
    """A version either index ever listed is refused before anything changes
    (PyPI's from before the decision that keeps releases on TestPyPI among them)."""
    release, ran = _release(monkeypatch, tmp_path, listed=listed)
    with pytest.raises(release.Refused):
        release.release("0.2.0", "test", dry=dry)
    assert _changes(ran) == [] and not any("scripts/installable" in cmd for cmd in ran)


@pytest.mark.parametrize("tokens", [False, True], ids=["no-token", "tokens-set"])
def test_the_dry_form_plans_the_tag_and_starts_no_upload(monkeypatch, tmp_path, tokens):
    """With or without an upload token in the environment, the dry form asks
    the version and the local tags, and runs nothing else: the script
    reads no token (FR-011)."""
    release, ran = _release(monkeypatch, tmp_path)
    if tokens:
        for name in TOKENS:
            monkeypatch.setenv(name, "pypi-stand-in-token")
    assert release.main(["0.2.0", "test", "yes"]) == 0
    assert ran == [["uv", "run", "--no-sync", "bump-my-version", "show", "current_version"],
                   ["git", "tag", "--list", "v0.2.0"]]


def test_pypi_is_refused_before_anything_is_asked(monkeypatch):
    """Until 1.0 a release goes to TestPyPI alone (cs-image-system-3 specification 013): exit 2."""
    release = _load()

    def nothing(*a, **kw):
        raise AssertionError("asked or changed something")
    monkeypatch.setattr(release, "held", nothing)
    monkeypatch.setattr(release, "sh", nothing)
    for dry in ("yes", "no"):
        assert release.main(["patch", "pypi", dry]) == 2


def test_the_release_waits_for_the_floors_before_its_lock(monkeypatch, tmp_path):
    release, ran = _release(monkeypatch, tmp_path)
    assert release.main(["0.2.4", "test", "no"]) == 0
    wait = ran[_index_of(ran, "scripts/installable")]
    assert _after(wait, "--wait") == "10" and "--floors" in wait
    order = [_index_of(ran, "scripts/installable"), _index_of(ran, "bump-my-version", "bump"),
             _index_of(ran, "uv", "lock"), _index_of(ran, "just", "full-test"), _index_of(ran, "uv", "build"),
             _index_of(ran, "git", "tag", "-a")]
    assert order == sorted(order)
    assert not any(cmd[:2] == ["uv", "publish"] for cmd in ran)     # the tag's push publishes, never this script


def test_the_release_stops_before_anything_changes_when_the_wait_says_no(monkeypatch, tmp_path):
    release, ran = _release(monkeypatch, tmp_path, wait_says_no=True)
    assert release.main(["0.2.4", "test", "no"]) == 1
    assert any("scripts/installable" in cmd for cmd in ran)
    assert _changes(ran) == [] and not any("full-test" in cmd for cmd in ran)


def test_the_release_dry_form_waits_for_nothing_and_asks_nothing(monkeypatch, tmp_path):
    release, ran = _release(monkeypatch, tmp_path)
    assert release.main(["0.2.4", "test", "yes"]) == 0
    assert not any("scripts/installable" in cmd for cmd in ran) and _changes(ran) == []


# -- a failed full-test, in a scratch repository -----------------------------------------------------------------


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout


def test_a_full_test_that_fails_leaves_no_commit_and_no_tag(monkeypatch, tmp_path):
    """FR-012, US3 scenario 3: git runs for real in a scratch repository;
    the bump writes a tracked file there, as bump-my-version would, and
    `just full-test` fails. The release exits 1, and the repository has
    the one commit it had and no tag."""
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "develop")
    _git(repo, "config", "user.name", "Taylor Tango")
    _git(repo, "config", "user.email", "taylor.tango@example.invalid")
    (repo / "pyproject.toml").write_text('version = "0.2.0"\n')
    _git(repo, "add", "pyproject.toml")
    _git(repo, "commit", "-q", "-m", "the scratch repository's one commit")
    release = _load()
    real_sh = release.sh

    def sh(*cmd: str, check: bool = True, capture: bool = False) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "git":
            return real_sh(*cmd, check=check, capture=capture)
        if cmd[-1] == "current_version":
            return subprocess.CompletedProcess(list(cmd), 0, "0.2.0\n", "")
        if "bump" in cmd:
            (repo / "pyproject.toml").write_text('version = "0.2.1"\n')
        if "full-test" in cmd:
            return real_sh("false", check=check, capture=capture)
        return subprocess.CompletedProcess(list(cmd), 0, "", "")
    monkeypatch.setattr(release, "sh", sh)
    monkeypatch.setattr(release, "held", lambda version, index, fetch=None: [])
    monkeypatch.setattr(release, "ROOT", repo)
    assert release.main(["0.2.1", "test", "no"]) == 1
    assert _git(repo, "rev-list", "--count", "HEAD").strip() == "1"
    assert _git(repo, "tag", "--list").strip() == ""
