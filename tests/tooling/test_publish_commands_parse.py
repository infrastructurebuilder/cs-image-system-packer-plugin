# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""Every `uv publish` line of the Publish workflow is one uv accepts.

Carried from the Okta plugin's repository. Allowed under Constitution IX's
last clause: it runs one of the repository's own publish commands, as the
Publish workflow would, sending nothing anywhere.

A publish runs only when a release tag is pushed, so a command line uv
refuses would otherwise be found by the release itself, after the tag (as
the Okta repository's first tag found that `--index` cannot be combined with
`--check-url`). Each line is run here in uv's offline mode, over a stand-in
file: uv refuses to publish offline only after it has parsed its arguments,
so that refusal is the proof the line parses, and nothing reaches an index.

The refusal is recognised without reading uv's words (Constitution IX): uv
exits 2 both for a line it cannot parse and for the offline refusal, so each
line's exit code and error output are compared with those of a bare
`uv publish --offline` over the same stand-in. A line uv accepts is refused
exactly as the bare command is; a line it cannot parse is refused otherwise.
"""
from __future__ import annotations

import os
import shlex
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]
WORKFLOW = REPO / ".github" / "workflows" / "publish.yml"


def _publish_lines() -> list[str]:
    jobs = yaml.safe_load(WORKFLOW.read_text())["jobs"]
    return [step["run"] for job in jobs.values() for step in job.get("steps", [])
            if str(step.get("run", "")).startswith("uv publish")]


@pytest.mark.parametrize("line", _publish_lines())
def test_each_publish_line_parses(tmp_path: Path, line: str):
    uv = shutil.which("uv")
    assert uv, "uv is not on PATH"
    stand_in = tmp_path / "cs_image_system_packer_plugin-0.0.0-py3-none-any.whl"
    stand_in.write_bytes(b"")
    args = [str(stand_in) if a == "dist/*" else a for a in shlex.split(line)[2:]]
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}

    def publish(*extra: str) -> tuple[int, str]:
        done = subprocess.run([uv, "publish", "--offline", *extra], cwd=REPO, env=env,
                              capture_output=True, text=True)
        return done.returncode, done.stderr

    bare = publish(str(stand_in))
    assert bare[0] != 0, "uv published offline: the comparison proves nothing"
    assert publish(*args) == bare
