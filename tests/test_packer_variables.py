# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""An image's variables as Packer variables, and the base image version
variable every bake declares (research R7, rows 1 and 2).

* ``test_an_image_variable_packer_cannot_take_is_refused`` and
  ``test_an_image_variable_packer_can_take_is_not_refused`` are rewritten
  from cs-image-system-3's ``tests/test_bake_sources.py`` at
  ``v0.1.22.dev1``, ``test_an_image_variable_packer_cannot_take_is_refused``
  (line 194): HERE's two refused inputs raise ``ValueError``; the words of
  the message and the image's name in it are not matched here
  (Constitution IX), and one input Packer can take is not refused.
* ``test_every_bake_reads_the_base_image_version_from_the_environment`` is
  rewritten from the same file's
  ``test_a_packer_string_default_is_quoted_and_the_version_variable_says_what_it_emits``
  (line 228) over this fixture's emission: HERE's case read the module's
  source text; this one parses what the builder wrote. That case's three
  assertions on ``hashicorp_utils.packer_variable``'s rendering are the
  Terraform library's and stay in cs-image-system-3.
"""
from __future__ import annotations

import hcl2
import pytest
from harness import DOCKER_IMAGE_BUILDER

from cs_image_system.packer_plugin.packer_builder import image_packer_variable

IMAGE = "imgfile-container"      # the fixture's instance image


@pytest.mark.parametrize(("key", "value"), [("tiers", ["a", "b"]), ("9lives", "x")],
                         ids=["a-list-value", "a-name-packer-cannot-take"])
def test_an_image_variable_packer_cannot_take_is_refused(key, value):
    with pytest.raises(ValueError):
        image_packer_variable(IMAGE, key, value)


def test_an_image_variable_packer_can_take_is_not_refused():
    image_packer_variable(IMAGE, "flavour", "standard")


def test_every_bake_reads_the_base_image_version_from_the_environment(fixture_run):
    run = fixture_run()
    assert run.run(["base-image", "instance-image"], apply=False).ok
    files = sorted(p for lifecycle in ("base-image", "instance-image")
                   for p in (run.generated / lifecycle / DOCKER_IMAGE_BUILDER).rglob("*-vars.pkr.hcl"))
    assert files
    for path in files:
        declared = {name.strip('"'): body for block in hcl2.loads(path.read_text())["variable"]
                    for name, body in block.items()}
        assert declared["base_image_version"]["default"] == '${env("BASE_IMAGE_VERSION")}', path
