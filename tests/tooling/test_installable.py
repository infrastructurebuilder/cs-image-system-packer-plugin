# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""scripts/installable: can what a release just published be installed from TestPyPI now?

Carried from the Okta plugin's repository (its specification 002), its names
changed; where a case there held the words the script prints, it holds here
the exit code, what the script asked the index for, or what it returned
(Constitution IX).

A stand-in `uv` first on the PATH records its arguments and answers each
dry install as the test tells it, in turn; it runs `uv run ... python` with
this Python and records any other command (a sync, a lock). Nothing here
reaches an index. Held: the question is the installer's own, asked afresh
with the release's index form and installing nothing; its four answers are
told apart by exit code; the wait wants two yes answers in a row, stops at
its bound and at once on a refusal; the recipes that resolve or install from
TestPyPI wait first, and do not go on when the wait says no.
"""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "installable"
PLUGIN = "cs-image-system-packer-plugin"
ASKED = ["pip", "install", "--dry-run"]

STAND_IN = """
import json, os, sys
args = sys.argv[1:]
log_path = os.environ["UV_STUB_LOG"]
target = args[args.index("--target") + 1] if "--target" in args else None
with open(log_path, "a") as log:
    log.write(json.dumps({"argv": args, "target_existed": bool(target) and os.path.isdir(target)}) + "\\n")
if args[:1] == ["run"]:
    rest = args[args.index("python") + 1:]
    os.execv(sys.executable, [sys.executable, *rest])
if args[:3] == ["pip", "install", "--dry-run"]:
    with open(log_path) as log:
        asked = sum(1 for line in log if json.loads(line)["argv"][:3] == ["pip", "install", "--dry-run"])
    answers = json.loads(os.environ["UV_STUB_ANSWERS"])
    rc, says = answers[min(asked, len(answers)) - 1]
    sys.stderr.write(says)
    sys.exit(rc)
sys.exit(0)
"""

YES = (0, "Would install 1 package\n")
RESOLVER_NO = (1, """Using CPython 3.13.0 interpreter at: /x/python
error: No solution found when resolving dependencies
  cause: Because there is no version of cs-image-system-packer-plugin==0.2.4 and you require cs-image-system-packer-plugin==0.2.4, we can conclude that your requirements are unsatisfiable.
""")
OTHER_NO = (1, """Using CPython 3.13.0 interpreter at: /x/python
error: No solution found when resolving dependencies
  cause: Because there is no version of cs-image-system-contract==0.5.9 and cs-image-system-packer-plugin==0.2.4 depends on it, we can conclude that your requirements are unsatisfiable.
""")
LISTED_NOT_FETCHABLE = (1, """Using CPython 3.13.0 interpreter at: /x/python
error: Failed to fetch: `https://test-files.pythonhosted.org/packages/cs_image_system_packer_plugin-0.2.4-py3-none-any.whl`
  cause: HTTP status client error (404 Not Found) for url (https://test-files.pythonhosted.org/packages/cs_image_system_packer_plugin-0.2.4-py3-none-any.whl)
""")
UNREACHABLE = (2, """Using CPython 3.13.0 interpreter at: /x/python
error: Request failed after 3 retries in 11.0s
  cause: Failed to fetch: `https://test.pypi.org/simple/cs-image-system-packer-plugin/`
  cause: error sending request for url (https://test.pypi.org/simple/cs-image-system-packer-plugin/)
  cause: tcp connect error
""")
CANNOT_PARSE = (2, """error: Failed to parse: `cs-image-system-packer-plugin=0.2.4`
  cause: no such comparison operator "=", must be one of ~= == != <= >= < > ===
""")


def _stand_in(tmp_path: Path, answers: list[tuple[int, str]]) -> tuple[dict[str, str], Path]:
    """The environment that puts the stand-in `uv` first on the PATH, and its log."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    uv = bin_dir / "uv"
    uv.write_text(f"#!{sys.executable}\n{STAND_IN}")
    uv.chmod(0o755)
    log = tmp_path / "uv.log"
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    env.update({"PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", "UV_STUB_LOG": str(log),
                "UV_STUB_ANSWERS": json.dumps(answers), "INSTALLABLE_INTERVAL": "0"})
    return env, log


def _calls(log: Path) -> list[list[str]]:
    return [json.loads(line)["argv"] for line in log.read_text().splitlines()] if log.exists() else []


def _asks(log: Path) -> list[list[str]]:
    return [argv for argv in _calls(log) if argv[:3] == ASKED]


def _ask(tmp_path: Path, *args: str, answers: list[tuple[int, str]] | None = None) -> tuple[
        subprocess.CompletedProcess[str], Path]:
    """The script run with the stand-in `uv`; its answer and the stand-in's log."""
    env, log = _stand_in(tmp_path, answers or [YES])
    done = subprocess.run([sys.executable, str(SCRIPT), *args], env=env, capture_output=True, text=True,
                          cwd=tmp_path, timeout=120)
    return done, log


def _after(argv: list[str], flag: str) -> str:
    return argv[argv.index(flag) + 1]


def _script() -> Any:
    loader = importlib.machinery.SourceFileLoader("packer_installable", str(SCRIPT))
    spec = importlib.util.spec_from_loader("packer_installable", loader)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


# -- the question ---------------------------------------------------------------------------------------------


def test_the_question_asks_uv_afresh_with_the_release_index_form_and_installs_nothing(tmp_path):
    done, log = _ask(tmp_path, "x==1")
    assert done.returncode == 0, done.stderr
    [argv] = _asks(log)
    assert {"--refresh", "--no-cache"} <= set(argv)
    assert _after(argv, "--color") == "never"
    assert _after(argv, "--index-url") == "https://test.pypi.org/simple/"
    assert _after(argv, "--extra-index-url") == "https://pypi.org/simple/"
    assert _after(argv, "--index-strategy") == "unsafe-first-match"
    assert "--no-deps" not in argv
    target = Path(_after(argv, "--target"))
    [call] = [json.loads(line) for line in log.read_text().splitlines()]
    assert call["target_existed"] and not target.exists()           # a scratch target, gone afterwards
    assert REPO not in target.parents and tmp_path not in target.parents
    assert argv[-1] == "x==1"


def test_every_requirement_is_asked_in_one_question(tmp_path):
    done, log = _ask(tmp_path, "x==1", "y>=2")
    assert done.returncode == 0, done.stderr
    [argv] = _asks(log)
    assert argv[-2:] == ["x==1", "y>=2"]


@pytest.mark.parametrize("answer", [RESOLVER_NO, LISTED_NOT_FETCHABLE], ids=["resolver-no", "file-not-served"])
def test_not_yet_exits_1_and_asks_once(tmp_path, answer):
    done, log = _ask(tmp_path, f"{PLUGIN}==0.2.4", answers=[answer])
    assert done.returncode == 1
    assert [argv[-1] for argv in _asks(log)] == [f"{PLUGIN}==0.2.4"]   # asked once: a caller waits, not the question


def test_testpypi_not_answering_exits_2(tmp_path):
    done, log = _ask(tmp_path, f"{PLUGIN}==0.2.4", answers=[UNREACHABLE])
    assert done.returncode == 2
    assert len(_asks(log)) == 1


def test_a_question_uv_refuses_exits_3_never_1(tmp_path):
    done, log = _ask(tmp_path, f"{PLUGIN}=0.2.4", answers=[CANNOT_PARSE])
    assert done.returncode == 3
    assert len(_asks(log)) == 1


def test_no_requirement_is_refused_and_asks_nothing(tmp_path):
    for args in ((), ("--wait", "1")):
        done, log = _ask(tmp_path, *args)
        assert done.returncode == 3
        assert _asks(log) == []


# -- the wait -------------------------------------------------------------------------------------------------


def test_the_wait_ends_after_two_yes_answers_in_a_row(tmp_path):
    done, log = _ask(tmp_path, "--wait", "1", f"{PLUGIN}==0.2.4", answers=[RESOLVER_NO, YES, RESOLVER_NO, YES, YES])
    assert done.returncode == 0, done.stdout + done.stderr
    assert len(_asks(log)) == 5                                      # a yes after a no starts the count again
    assert all(argv[-1] == f"{PLUGIN}==0.2.4" for argv in _asks(log))   # each time, what it waits for


def test_the_wait_goes_on_while_the_reason_changes(tmp_path):
    answers = [RESOLVER_NO, RESOLVER_NO, RESOLVER_NO, OTHER_NO, OTHER_NO, YES, YES]
    done, log = _ask(tmp_path, "--wait", "1", f"{PLUGIN}==0.2.4", answers=answers)
    assert done.returncode == 0, done.stdout + done.stderr
    assert len(_asks(log)) == 7


def test_the_wait_stops_at_its_bound(tmp_path):
    done, log = _ask(tmp_path, "--wait", "0", f"{PLUGIN}==0.2.4", answers=[OTHER_NO])
    assert done.returncode == 1
    assert len(_asks(log)) == 1


def test_one_yes_is_not_enough_at_the_bound(tmp_path):
    done, log = _ask(tmp_path, "--wait", "0", f"{PLUGIN}==0.2.4", answers=[YES])
    assert done.returncode == 1
    assert len(_asks(log)) == 1


def test_the_wait_at_its_bound_after_silence_exits_1(tmp_path):
    done, log = _ask(tmp_path, "--wait", "0", f"{PLUGIN}==0.2.4", answers=[UNREACHABLE])
    assert done.returncode == 1                                      # silence is waited on, then the bound
    assert len(_asks(log)) == 1


def test_the_wait_counts_silence_as_not_yet(tmp_path):
    done, log = _ask(tmp_path, "--wait", "1", f"{PLUGIN}==0.2.4", answers=[UNREACHABLE, YES, YES])
    assert done.returncode == 0, done.stdout + done.stderr
    assert len(_asks(log)) == 3


def test_the_wait_stops_at_once_on_a_refusal(tmp_path):
    done, log = _ask(tmp_path, "--wait", "1", f"{PLUGIN}=0.2.4", answers=[CANNOT_PARSE, YES, YES])
    assert done.returncode == 3
    assert len(_asks(log)) == 1


@pytest.mark.parametrize("interval", ["soon", "-1", "1e3"])
def test_an_interval_that_is_not_a_plain_number_is_refused(tmp_path, interval):
    env, log = _stand_in(tmp_path, [YES])
    env["INSTALLABLE_INTERVAL"] = interval
    done = subprocess.run([sys.executable, str(SCRIPT), "--wait", "1", "x==1"], env=env, capture_output=True,
                          text=True, cwd=tmp_path, timeout=60)
    assert done.returncode == 3
    assert _asks(log) == []


# -- the floors, and the locks that wait for them ---------------------------------------------------------------

MANIFEST = """
[project]
name = "x"
dependencies = ["cs-image-system-contract>=0.5,<0.6", "requests>=2"]

[project.optional-dependencies]
test = ["cs-image-system-system[testing]>=0.1.11,<0.2"]

[dependency-groups]
dev = ["cs-image-system-packer-plugin", "cs-image-system-docker-plugin>=0.1.13.dev1,<0.2",
       "cs-image-system-capped<0.3", "pytest>=8.3", {include-group = "pins"}]
pins = ["cs-image-system-engine==0.1.13.dev1 ; python_version >= '3.13'"]
"""


def test_the_floors_are_the_lower_bounds_of_the_requirements_on_the_system(tmp_path):
    manifest = tmp_path / "pyproject.toml"
    manifest.write_text(MANIFEST)
    assert set(_script().floors(manifest)) == {"cs-image-system-contract==0.5", "cs-image-system-system==0.1.11",
                                               "cs-image-system-docker-plugin==0.1.13.dev1",
                                               "cs-image-system-engine==0.1.13.dev1"}


def test_the_floors_printed_are_this_repositorys_root_manifests_and_ask_nothing(tmp_path):
    done, log = _ask(tmp_path, "--floors")
    assert done.returncode == 0, done.stderr
    assert _calls(log) == []
    printed = done.stdout.split()
    assert printed
    text = (REPO / "pyproject.toml").read_text()
    for line in printed:
        name, floor = line.split("==")
        assert re.fullmatch(r"cs-image-system-[a-z0-9-]+", name), line
        assert re.search(rf"{re.escape(name)}(\[[^\]]*\])?>={re.escape(floor)}[,\"]", text), line
    assert not any(line.startswith(f"{PLUGIN}==") for line in printed)     # the workspace's own, no lower bound


def _just(tmp_path: Path, recipe: str, *args: str, answers: list[tuple[int, str]]) -> tuple[
        subprocess.CompletedProcess[str], Path]:
    """A recipe of this repository's Justfile run with the stand-in `uv`: nothing is resolved or installed."""
    just = shutil.which("just")
    assert just, "`just` is on the PATH (CI installs it before `just test`)"
    env, log = _stand_in(tmp_path, answers)
    done = subprocess.run([just, "--justfile", str(REPO / "Justfile"), recipe, *args], env=env, capture_output=True,
                          text=True, timeout=120)
    return done, log


def test_the_ranges_are_the_requirements_on_the_system_as_written(tmp_path):
    manifest = tmp_path / "pyproject.toml"
    manifest.write_text(MANIFEST)
    assert set(_script().ranges(manifest)) == {"cs-image-system-contract>=0.5,<0.6",
                                               "cs-image-system-system>=0.1.11,<0.2",
                                               "cs-image-system-docker-plugin>=0.1.13.dev1,<0.2",
                                               "cs-image-system-capped<0.3", "cs-image-system-engine==0.1.13.dev1"}


def test_the_ranges_printed_are_this_repositorys_root_manifests_and_ask_nothing(tmp_path):
    done, log = _ask(tmp_path, "--ranges")
    assert done.returncode == 0, done.stderr
    assert _calls(log) == []
    printed = done.stdout.split()
    assert printed and set(printed) == _ranges()
    text = (REPO / "pyproject.toml").read_text()
    assert all(line.startswith("cs-image-system-") and line.split(">=")[0] in text for line in printed)


def _ranges() -> set[str]:
    return set(_script().ranges(REPO / "pyproject.toml"))


def _floors() -> set[str]:
    return set(_script().floors(REPO / "pyproject.toml"))


@pytest.mark.parametrize(("recipe", "then"), [("lock", ["lock"])])
def test_a_lock_waits_for_the_floors_then_locks(tmp_path, recipe, then):
    done, log = _just(tmp_path, recipe, answers=[YES, YES, YES, YES])
    assert done.returncode == 0, done.stdout + done.stderr
    calls = [argv for argv in _calls(log) if argv[:1] != ["run"]]
    locks = [i for i, argv in enumerate(calls) if argv[:len(then)] == then]
    asks = [i for i, argv in enumerate(calls) if argv[:3] == ASKED and i < min(locks)]
    assert len(asks) == 2
    for i in asks:
        assert "--no-deps" in calls[i] and _floors() <= set(calls[i])     # the floors, each asked alone


@pytest.mark.parametrize("recipe", ["lock", "lock-upgrade"])
def test_a_lock_does_not_lock_when_the_wait_says_no(tmp_path, recipe):
    done, log = _just(tmp_path, recipe, answers=[CANNOT_PARSE])
    assert done.returncode != 0
    assert len(_asks(log)) == 1
    assert not [argv for argv in _calls(log) if argv[:1] in (["lock"], ["sync"])]


# -- CI's install waits for what the lock names -----------------------------------------------------------------

# the floors at 0.1.13.dev1, the lock at 0.1.17.dev1, which TestPyPI may have listed minutes before; the lock's own
# versions are what an install asks for
LOCK = """
version = 1

[[package]]
name = "cs-image-system-system"
version = "0.1.17.dev1"
source = { registry = "https://test.pypi.org/simple/" }

[[package]]
name = "cs-image-system-docker-plugin"
version = "0.1.17.dev1"
source = { registry = "https://test.pypi.org/simple/" }

[[package]]
name = "requests"
version = "2.32.3"
source = { registry = "https://pypi.org/simple" }

[[package]]
name = "cs-image-system-packer-plugin"
version = "0.2.0"
source = { editable = "packages/packer-plugin" }
"""


def test_the_locked_versions_are_the_locks_testpypi_packages_above_their_floors(tmp_path):
    manifest, lock = tmp_path / "pyproject.toml", tmp_path / "uv.lock"
    manifest.write_text('[dependency-groups]\ndev = ["cs-image-system-system[testing]>=0.1.13.dev1,<0.2",'
                        ' "cs-image-system-docker-plugin>=0.1.13.dev1,<0.2"]\n')
    lock.write_text(LOCK)
    script = _script()
    assert set(script.locked(lock)) == {"cs-image-system-system==0.1.17.dev1",
                                        "cs-image-system-docker-plugin==0.1.17.dev1"}
    assert set(script.floors(manifest)).isdisjoint(script.locked(lock))     # the lock asks above the floors


def _locked() -> set[str]:
    return set(_script().locked(REPO / "uv.lock"))


def test_the_locked_versions_printed_are_this_repositorys_lock_and_ask_nothing(tmp_path):
    done, log = _ask(tmp_path, "--locked")
    assert done.returncode == 0, done.stderr
    assert _calls(log) == []
    printed = done.stdout.split()
    assert printed and set(printed) == _locked()
    assert all(line.startswith("cs-image-system-") for line in printed)


def test_init_waits_for_the_locked_versions_then_installs_the_lock(tmp_path):
    done, log = _just(tmp_path, "init", answers=[YES, YES])
    assert done.returncode == 0, done.stdout + done.stderr
    calls = [argv for argv in _calls(log) if argv[:1] != ["run"]]
    asks = [i for i, argv in enumerate(calls) if argv[:3] == ASKED]
    assert len(asks) == 2
    assert all("--no-deps" in calls[i] and _locked() <= set(calls[i]) for i in asks)    # each alone, as locked
    syncs = [i for i, argv in enumerate(calls) if argv[:1] == ["sync"]]
    assert syncs and min(syncs) > max(asks)
    assert {"--locked", "--all-extras"} <= set(calls[syncs[0]])


def test_init_installs_nothing_when_the_wait_says_no(tmp_path):
    done, log = _just(tmp_path, "init", answers=[CANNOT_PARSE])
    assert done.returncode != 0
    assert len(_asks(log)) == 1
    assert not [argv for argv in _calls(log) if argv[:1] == ["sync"]]


def test_lock_upgrade_waits_for_the_ranges_then_locks_then_waits_for_the_lock_then_syncs(tmp_path):
    done, log = _just(tmp_path, "lock-upgrade", answers=[YES, YES, YES, YES])
    assert done.returncode == 0, done.stdout + done.stderr
    calls = [argv for argv in _calls(log) if argv[:1] != ["run"]]
    asks = [i for i, argv in enumerate(calls) if argv[:3] == ASKED]
    [lock] = [i for i, argv in enumerate(calls) if argv[:2] == ["lock", "--upgrade"]]
    [sync] = [i for i, argv in enumerate(calls) if argv[:1] == ["sync"]]
    before, after = [i for i in asks if i < lock], [i for i in asks if lock < i < sync]
    assert len(before) == 2 and all("--no-deps" in calls[i] and _ranges() <= set(calls[i]) for i in before)
    assert len(after) == 2 and all(_locked() <= set(calls[i]) for i in after)


def test_lock_upgrade_does_not_sync_when_the_lock_is_not_yet_installable(tmp_path):
    done, log = _just(tmp_path, "lock-upgrade", answers=[YES, YES, CANNOT_PARSE])
    assert done.returncode != 0
    assert [argv for argv in _calls(log) if argv[:2] == ["lock", "--upgrade"]]
    assert not [argv for argv in _calls(log) if argv[:1] == ["sync"]]


# -- a wait after something was already changed -----------------------------------------------------------------


def test_the_file_the_caller_already_wrote_is_never_passed_to_uv(tmp_path):
    done, log = _ask(tmp_path, "--wait", "0", "--wrote", "uv.lock", f"{PLUGIN}==0.2.4", answers=[RESOLVER_NO])
    assert done.returncode == 1
    [argv] = _asks(log)
    assert "--wrote" not in argv and "uv.lock" not in argv


@pytest.mark.parametrize("args", [("--wait", "1", "--wrote"), ("--wait", "1", "--wrote", "uv.lock"),
                                  ("--wait", "1", "--wrote", "--floors"), ("--wrote", "uv.lock", "x==1")])
def test_wrote_without_a_file_or_a_requirement_or_a_wait_is_refused_and_asks_nothing(tmp_path, args):
    done, log = _ask(tmp_path, *args)
    assert done.returncode == 3
    assert _asks(log) == []


def _just_bounded(tmp_path: Path, recipe: str, answers: list[tuple[int, str]]) -> tuple[
        subprocess.CompletedProcess[str], Path]:
    """A recipe run with its waits' bound shortened to about a second (`just --set wait`)."""
    just = shutil.which("just")
    assert just
    env, log = _stand_in(tmp_path, answers)
    wait = "uv run --no-sync python scripts/installable --wait 0.02"
    done = subprocess.run([just, "--justfile", str(REPO / "Justfile"), "--set", "wait", wait, recipe], env=env,
                          capture_output=True, text=True, timeout=120)
    return done, log


def test_lock_upgrade_at_the_bound_after_its_lock_does_not_sync(tmp_path):
    done, log = _just_bounded(tmp_path, "lock-upgrade", answers=[YES, YES, RESOLVER_NO])
    assert done.returncode != 0
    assert [argv for argv in _calls(log) if argv[:2] == ["lock", "--upgrade"]]
    assert not [argv for argv in _calls(log) if argv[:1] == ["sync"]]


def test_init_at_the_bound_does_not_sync(tmp_path):
    done, log = _just_bounded(tmp_path, "init", answers=[RESOLVER_NO])
    assert done.returncode != 0
    assert not [argv for argv in _calls(log) if argv[:1] == ["sync"]]


# -- `just published` waits for what was published -----------------------------------------------------------


def test_published_waits_sixty_minutes_for_the_plugin_at_the_version(tmp_path):
    done, log = _just(tmp_path, "published", "0.2.4", answers=[RESOLVER_NO, YES, YES])
    assert done.returncode == 0, done.stdout + done.stderr
    [run] = [argv for argv in _calls(log) if argv[:1] == ["run"]]
    assert _after(run, "--wait") == "60"
    asks = _asks(log)
    assert len(asks) == 3
    assert all(argv[-1] == f"{PLUGIN}==0.2.4" and "--no-deps" not in argv for argv in asks)


def test_published_at_its_bound_exits_1(tmp_path):
    done, log = _just(tmp_path, "published", "0.2.4", "0", answers=[RESOLVER_NO])
    assert done.returncode == 1
    assert [argv[-1] for argv in _asks(log)] == [f"{PLUGIN}==0.2.4"]
