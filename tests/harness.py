# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""The suite's harness: a stubbed run over a private copy of this
repository's fixture (``tests/fixture``), through the published test kit
(``cs_image_system.system.testing``), with the docker family's own stubs
(``cs_image_system.docker.testing``) standing in for the daemon the
fixture's runtime names.

It keeps the names the cases used in cs-image-system-3's shared harness, from
which the plugin moved, so each carried case reads as it did there:
``FixtureRun``, ``copy_config``, ``stub_environment``, ``load_context`` and the
rest. Nothing here reaches a daemon or a cloud.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from cs_image_system.docker import testing as docker_testing
from cs_image_system.system import testing as kit
from cs_image_system.system.testing import (
    FIXED_CHECKED_AT,
    FIXED_NOW,
    FIXED_RUN_ID,
    FIXED_TIMESTAMP,
    cli_context,
    command_lines,
    drive_lifecycles,
    load_context,
    module_path,
    modules_beside,
    modules_inside,
    os_type_for_family,
    passing_session,
    tree,
)

__all__ = [
    "DOCKER",
    "DOCKER_CAPABILITIES",
    "DOCKER_IMAGE_BUILDER",
    "FIXED_CHECKED_AT",
    "FIXED_NOW",
    "FIXED_RUN_ID",
    "FIXED_TIMESTAMP",
    "FIXTURE_CONFIG",
    "REPO",
    "FixtureRun",
    "cli_context",
    "command_lines",
    "copy_config",
    "docker_build",
    "docker_id",
    "docker_manifest",
    "drive_lifecycles",
    "load_context",
    "module_path",
    "modules_beside",
    "modules_inside",
    "os_type_for_family",
    "passing_session",
    "plain",
    "stub_environment",
    "tree",
]

REPO = Path(__file__).resolve().parents[1]
FIXTURE_CONFIG = REPO / "tests" / "fixture"     # frozen; no run ever applies it

#: the fixture's docker runtime and its Packer image builder
DOCKER = "docker-fixture"
DOCKER_IMAGE_BUILDER = "pckr-docker"
#: the capability stamp of a build of the fixture's docker base (posix identity, docker volumes)
DOCKER_CAPABILITIES = {"identity_types": ["posix"], "storage_types": ["volume"]}
#: a full docker image id derived from a word (the same word, the same id)
docker_id = docker_testing.image_id


def copy_config(tmp_path: Path, name: str = "config") -> Path:
    """A private copy of the fixture, its apply flags off and its runtimes
    non-ephemeral (the kit's copy)."""
    return kit.copy_fixture(FIXTURE_CONFIG, tmp_path, name)


def plain(value: Any) -> Any:
    """The plaintext of a fixture value that may be an ``ENC[age:...]``
    marker, opened with the fixture's TEST identity."""
    return kit.plain(value, FIXTURE_CONFIG / kit.IDENTITY_FILE)


def stub_environment(monkeypatch) -> list[str]:
    """The core's stubs (tools journaled, never run; the clock and ``USER``
    pinned) and the docker family's (the daemon's pull, image listing,
    retagging and session answered in process); the command journal is
    returned, the relabels the stubs made are on ``stub_environment.retags``."""
    retags: list[tuple[str, dict[str, str]]] = []
    journal = kit.stub_core(monkeypatch, FIXTURE_CONFIG / kit.IDENTITY_FILE, stubs=(
        lambda mp: docker_testing.stub(mp, retags),
    ))
    stub_environment.retags = retags  # type: ignore[attr-defined]
    return journal


class FixtureRun:
    """One prepared copy of the fixture and its loaded context; ``run()``
    drives lifecycles."""

    def __init__(self, tmp_path: Path, monkeypatch, dry_run: bool = True, config_root: Path | None = None,
                 overlays: list[Path] | None = None, undeclare: list[str] | None = None):
        self.journal = stub_environment(monkeypatch)
        self.retags: list[tuple[str, dict[str, str]]] = getattr(stub_environment, "retags", [])
        self.config_root = config_root or copy_config(tmp_path)
        self._cwd = os.getcwd()
        self.ctx = load_context(self.config_root, dry_run=dry_run, overlays=overlays, undeclare=undeclare)
        self.generated = self.config_root / "generated"
        self.meta_state = self.config_root / "meta-state"

    def run(self, lifecycles: list[str] | str = "all", *, apply: bool = True, commit: bool = False,
            state_query: bool = False, only: list[str] | None = None,
            force_bake: list[str] | None = None):
        return drive_lifecycles(self.ctx, lifecycles, apply=apply, commit=commit, state_query=state_query,
                                only=only, force_bake=force_bake)

    def restore_cwd(self) -> None:
        os.chdir(self._cwd)


def docker_build(series: str, build_id: str | None = None, *, runtime: str = DOCKER, parent: str = "vendor",
                 run: str = "r0", **over: Any) -> dict[str, Any]:
    """A lineage record of a docker build of ``series`` on ``runtime`` (its
    id derived from the series and runtime unless given), stamped with the
    docker base's capabilities, for ``meta_state.add_build``; ``over``
    changes any field.

    Carried from cs-image-system-3's ``tests/harness.py`` at
    ``v0.1.22.dev1`` (line 427)."""
    bid = build_id or docker_id(f"build {series} {runtime} {run}")
    return {"build_id": bid, "series": series, "name": f"{series}-{runtime}-20260910-000000", "runtime": runtime,
            "parent": parent, "run": run, "chain": [], "mods": [], "local_mods": False, "update": None,
            "input_fingerprint": "0" * 64, "tests": {"assertions": 0, "in_bake": True},
            "capabilities": {k: list(v) for k, v in DOCKER_CAPABILITIES.items()}, **over}


def docker_manifest(run: FixtureRun, lifecycle: str, builds: dict[str, str], *, builder: str = DOCKER_IMAGE_BUILDER,
                    block: str = "block-000", run_uuid: str = "u1") -> Path:
    """Write the packer manifest a docker bake leaves in
    ``generated/<lifecycle>/<builder>/image-generation/<block>``: one build
    per ``{image name: image id}``, its artifact the committed image id as
    packer's docker builder reports it. The path is returned.

    Carried from cs-image-system-3's ``tests/harness.py`` at
    ``v0.1.22.dev1`` (line 440)."""
    import json

    from cs_image_system.docker.names import full_id
    d = run.generated / lifecycle / builder / "image-generation" / block
    d.mkdir(parents=True, exist_ok=True)
    path = d / "manifest.json"
    path.write_text(json.dumps({"last_run_uuid": run_uuid, "builds": [
        {"name": name, "packer_run_uuid": run_uuid, "artifact_id": full_id(bid)} for name, bid in builds.items()]}))
    return path
