# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""A docker bake's manifest and names, as the plugin reads and makes them
(research R7, rows 3, 5, 6 and 7), over this fixture with the docker
family's published stubs. Each case is carried or rewritten from
cs-image-system-3 at ``v0.1.22.dev1``:

* ``test_a_packer_manifest_of_a_docker_build_is_read_as_the_image_id``:
  ``tests/test_container_runtime.py`` line 126, on the fixture's own
  docker runtime in place of the one that file declares in a copy.
* ``test_a_manifest_at_the_builders_block_path_reads_as_the_builds_id``:
  the plugin's half of ``tests/test_docker_and_cloud_world_helpers.py``
  line 163; its half about the meta-state's build record is the engine's
  and the docker family's, and stays there.
* ``test_an_images_entry_names_its_builds_and_the_deferred_lookup``:
  ``tests/test_output_image_name.py`` line 165, its prefix this
  repository's own.
* ``test_packers_manifest_is_run_local``: ``tests/test_committed_files.py``
  line 143; the core's list of run-local files stays there, and the run's
  own ``generated/.gitignore`` is read here instead.
"""
from __future__ import annotations

from pathlib import Path

import yaml
from harness import (
    DOCKER,
    DOCKER_IMAGE_BUILDER,
    FIXED_TIMESTAMP,
    copy_config,
    docker_build,
    docker_manifest,
    load_context,
    stub_environment,
)

from cs_image_system.contract.constants import PACKER_MANIFEST_FILENAME
from cs_image_system.packer_plugin.packer_image_builder import (
    MANIFEST_FILENAME,
    PackerDockerImageBuilder,
    parse_packer_manifest,
)

DOCKER_BASE = "rh10-container"            # the fixture's docker base
DOCKER_INSTANCE = "imgfile-container"     # the fixture's docker instance image


def test_a_packer_manifest_of_a_docker_build_is_read_as_the_image_id(fixture_run, tmp_path):
    """The plugin reads a docker build's artifact through the runtime that
    made it: the build id is the image id."""
    run = fixture_run()
    manifest = tmp_path / "m.json"
    manifest.write_text('{"last_run_uuid": "r1", "builds": [{"name": "%s", "packer_run_uuid": "r1", '
                        '"artifact_id": "sha256:%s"}]}' % (DOCKER_BASE, "e" * 64))
    assert parse_packer_manifest(manifest, run.ctx.runtime_builders[DOCKER]) == {DOCKER_BASE: "sha256:" + "e" * 64}


def test_a_manifest_at_the_builders_block_path_reads_as_the_builds_id(fixture_run):
    run = fixture_run()
    build_id = docker_build(DOCKER_INSTANCE)["build_id"]
    path = docker_manifest(run, "instance-image", {DOCKER_INSTANCE: build_id})
    assert path.parent == run.generated / "instance-image" / DOCKER_IMAGE_BUILDER / "image-generation" / "block-000"
    assert parse_packer_manifest(path, run.ctx.runtime_builders[DOCKER]) == {DOCKER_INSTANCE: build_id}


def _declare(root: Path, image: str, builder: str, prefix: str) -> None:
    """Declare ``output_image_name`` on one image's entry, in whichever
    file of the copy's ``images/`` holds the image."""
    for f in sorted((root / "images").glob("*.yaml")):
        data = yaml.safe_load(f.read_text()) or {}
        for img in data.get("images", []):
            if img.get("name") == image:
                next(r for r in img["runtimes"] if r.get("image_builder") == builder)["output_image_name"] = prefix
                f.write_text(yaml.safe_dump(data, sort_keys=False))
                return
    raise AssertionError(f"no image {image} in {root / 'images'}")


def test_an_images_entry_names_its_builds_and_the_deferred_lookup(tmp_path: Path, monkeypatch):
    root = copy_config(tmp_path)
    _declare(root, DOCKER_INSTANCE, DOCKER_IMAGE_BUILDER, "fixture-{{ this.name }}")
    stub_environment(monkeypatch)
    ctx = load_context(root)
    sub = ctx.images_map[DOCKER_INSTANCE]._runtime_map[DOCKER]
    assert sub.get_image_output_name() == f"fixture-{DOCKER_IMAGE_BUILDER}"     # `this` is the entry
    assert PackerDockerImageBuilder._final_name(ctx, sub) == f"fixture-{DOCKER_IMAGE_BUILDER}-{FIXED_TIMESTAMP}"
    psi = ctx.runtime_builders[DOCKER].create_provider_specific_image_deferred(
        image=ctx.images_map[DOCKER_INSTANCE], subconfig=sub)
    assert psi.deferred_name_pattern == f"fixture-{DOCKER_IMAGE_BUILDER}"


def test_packers_manifest_is_run_local(fixture_run):
    assert MANIFEST_FILENAME == PACKER_MANIFEST_FILENAME
    run = fixture_run()
    assert run.run(["identity"], apply=False).ok
    assert MANIFEST_FILENAME in (run.generated / ".gitignore").read_text().splitlines()
