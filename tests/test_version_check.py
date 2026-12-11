# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""The plugin's Packer version checker, as a run finds and uses it (research
R7, row 11; US1 scenario 1's version check).

Carried from the ``packer`` entries of cs-image-system-3's
``tests/test_version_checks.py`` at ``v0.1.22.dev1``:
``test_a_checker_is_found_by_name_then_type_then_the_generic_default``
(line 68) and ``test_each_checker_reads_its_tools_version_and_judges_the_requirement``
(line 92), with that file's ``plugins`` fixture and ``_fake`` helper. The
checker is compared by identity with the class the plugin defines, not by
its name; the error's words are not matched (Constitution IX). No real
``packer`` runs (Constitution III): a fake one on the test's own path
prints what Packer prints. The lookup order, the other tools' checkers and
the fixture's requirements are the core's and stay in cs-image-system-3.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from cs_image_system.base.models.executable import ExecutableModel
from cs_image_system.engine.commands.validate import check_single_version, version_checker_for
from cs_image_system.packer_plugin.packer_builder import PackerVersionChecker

#: what `packer version -machine-readable` prints, the requirement it meets, and the version read
OUTPUT, REQUIREMENT, VERSION = "1789674564,,version,1.14.3", ">=1.14, <1.15", "1.14.3"


@pytest.fixture
def plugins():
    """The installed plugins in a registry of the test's own: where a
    checker is looked up, as a run looks it up in ``ctx.reg``."""
    from cs_image_system.engine.loader import installed_registry
    return installed_registry()


def _fake(tmp_path: Path, name: str, output: str) -> str:
    script = tmp_path / f"fake-{name}"
    body = "\n".join(output.splitlines())
    script.write_text("#!/bin/sh\ncat <<'CSIS_EOF'\n" + body + "\nCSIS_EOF\n")
    script.chmod(0o755)
    return str(script)


@pytest.mark.parametrize(("name", "type_"), [("packer", "executable"), ("packer-1.9.4", "packer")],
                         ids=["by-name", "by-type"])
def test_the_packer_checker_is_found_by_name_and_by_type(plugins, name, type_):
    assert version_checker_for(ExecutableModel(name=name, type_=type_), plugins) is PackerVersionChecker


def test_the_packer_checker_reads_its_version_and_judges_the_requirement(plugins, tmp_path):
    binary = _fake(tmp_path, "packer", OUTPUT)
    checked: list[str] = []
    met = ExecutableModel(name="packer", type_="packer", binary=binary, version=REQUIREMENT)
    assert check_single_version(met, plugins, checked=checked) == []
    assert len(checked) == 1 and VERSION in checked[0]
    unmet = ExecutableModel(name="packer", type_="packer", binary=binary, version=f">{VERSION}")
    assert len(check_single_version(unmet, plugins)) == 1
