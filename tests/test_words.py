# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""Every word a tree may write for the Packer image builder loads as the one
builder (research R7, rows 8 and 9; US2 scenario 2; FR-001).

* ``test_the_packer_plugin_registers_packer_docker`` is carried from
  cs-image-system-3's ``tests/test_container_runtime.py`` at
  ``v0.1.22.dev1`` (line 260), its last assertion made to read the
  plugin's registrations rather than pass when they are absent.
* ``test_every_word_for_the_builder_loads_as_the_one_builder`` widens it,
  as US2 scenario 2 asks: the bare word, the qualified word and each of
  the three older keys, written as a copy of this fixture's image
  builder's ``type:``, load with no validation error as the
  ``PackerImageBuilder``; each older key leaves exactly one INFO record of
  the plugin's models' logger, the other two none. The record's words are
  not asserted (Constitution IX).
"""
from __future__ import annotations

import logging

import pytest
import yaml
from harness import DOCKER_IMAGE_BUILDER, copy_config, load_context, stub_environment

from cs_image_system.packer_plugin import packer_models
from cs_image_system.packer_plugin.main import initialize
from cs_image_system.packer_plugin.packer_image_builder import PackerImageBuilder
from cs_image_system.packer_plugin.packer_models import ALIAS_KEYS, PACKER_DOCKER, PackerDockerImageBuilderModel
from cs_image_system.system import testing as kit


def test_the_packer_plugin_registers_packer_docker():
    meta = initialize()
    assert PACKER_DOCKER == "packer-docker" and PackerDockerImageBuilderModel.csis_name() == PACKER_DOCKER
    assert PackerDockerImageBuilderModel in meta.services[PACKER_DOCKER]


@pytest.mark.parametrize("word", ["packer", "packer/packer", "packer-ebs", "packer-gce", "packer-docker"])
def test_every_word_for_the_builder_loads_as_the_one_builder(tmp_path, monkeypatch, caplog, word):
    root = copy_config(tmp_path)
    path = root / "cfg" / "image-builders.yml"
    data = yaml.safe_load(path.read_text())
    next(b for b in data["image_builders"] if b["name"] == DOCKER_IMAGE_BUILDER)["type"] = word
    path.write_text(yaml.safe_dump(data, sort_keys=False))
    stub_environment(monkeypatch)
    caplog.set_level(logging.INFO, logger=packer_models.__name__)
    ctx = load_context(root)
    assert kit.validation_errors(ctx) == []
    assert isinstance(ctx.image_builders[DOCKER_IMAGE_BUILDER], PackerImageBuilder)
    said = [r for r in caplog.records if r.name == packer_models.__name__ and r.levelno == logging.INFO]
    assert len(said) == (1 if word in ALIAS_KEYS else 0)
