# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""Pins the plugin's emission for the fixture (Constitution IV).

A failure of the first case means what the Packer image builder (or what
the system emits around it for this fixture) generates has changed. If the
change is intended, run ``just golden-regen`` and read the rewritten files
one by one.
"""
from __future__ import annotations

from pathlib import Path

from harness import copy_config, stub_environment
from typer.testing import CliRunner

from cs_image_system.system import testing as kit

#: the builder's two folders of the golden: what the Packer image builder writes
BUILDER_FOLDERS = ("generated/base-image/pckr-docker", "generated/instance-image/pckr-docker")


def test_the_emission_matches_the_golden(fixture_run, golden_dir):
    run = fixture_run()
    summary = run.run("all", apply=True)
    assert summary.ok, summary.error
    kit.assert_matches(golden_dir, kit.emitted(run.generated, run.meta_state),
                       regenerate_with="just golden-regen")


def test_the_fixture_bakes_with_packer_on_a_docker_runtime_and_nothing_else(fixture_run):
    """A safety invariant (Constitution III): every image builder the fixture
    loads is this plugin's and every runtime the docker family's, whose
    daemon the harness stubs, so no test here can reach a cloud."""
    ctx = fixture_run().ctx
    assert ctx.image_builders and ctx.runtime_builders
    assert {type(ib).__module__.split(".")[1] for ib in ctx.image_builders.values()} == {"packer_plugin"}
    assert {type(rb).__module__.split(".")[1] for rb in ctx.runtime_builders.values()} == {"docker"}


def _files(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes()
            for folder in BUILDER_FOLDERS for p in sorted((root / folder).rglob("*")) if p.is_file()}


def test_the_command_line_validates_and_generates_the_fixture(tmp_path, monkeypatch, golden_dir):
    """US2 scenario 1: the released system's command line, in process and
    under the same stubs, validates a copy of the fixture and generates the
    builder's files as the golden has them, byte for byte."""
    from cs_image_system.system.cli import app

    stub_environment(monkeypatch)
    root = copy_config(tmp_path)
    runner = CliRunner()
    monkeypatch.chdir(tmp_path)
    validate = runner.invoke(app, ["--root-dir", str(root), "validate"], catch_exceptions=False, input="")
    assert validate.exit_code == 0, validate.output
    generate = runner.invoke(app, ["--root-dir", str(root), "generate"], catch_exceptions=False, input="")
    assert generate.exit_code == 0, generate.output
    emitted = _files(root)
    assert emitted and emitted == _files(golden_dir)
