# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""The repository's tests: what needs the fixture or a whole run.

Each drives a stubbed run over a private copy of the fixture
(``tests/fixture``) through the published test kit, with the docker
family's stubs standing in for the daemon (``harness.py``), and the golden
test compares what the run emits with the golden (``tests/golden``).
"""
from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from harness import FIXTURE_CONFIG, FixtureRun, copy_config

from cs_image_system.system.testing import isolation

# every test finds the root logger as the session started it
root_logger_restored = pytest.fixture(autouse=True)(isolation.root_logger_restored)

TESTS = Path(__file__).resolve().parent
GOLDEN = TESTS / "golden"


@pytest.fixture
def fixture_dir() -> Path:
    """The fixture configuration."""
    return FIXTURE_CONFIG


@pytest.fixture
def golden_dir() -> Path:
    """The golden: the fixture's pinned emission."""
    return GOLDEN


@pytest.fixture
def fixture_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Callable[..., FixtureRun]]:
    """A factory for stubbed runs over a private copy of the fixture;
    keyword arguments reach ``FixtureRun``. The working directory is
    restored when the test ends."""
    made: list[FixtureRun] = []

    def make(**kwargs) -> FixtureRun:
        run = FixtureRun(tmp_path, monkeypatch, **kwargs)
        made.append(run)
        return run

    yield make
    for run in made:
        run.restore_cwd()


@pytest.fixture
def fixture_root(tmp_path: Path) -> Path:
    """A private copy of the fixture, for a test to edit before it loads it."""
    return copy_config(tmp_path)
