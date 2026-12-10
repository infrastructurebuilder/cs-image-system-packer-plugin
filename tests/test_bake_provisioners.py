# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

"""What the bake's provisioners carry (research R7, rows 4 and 10).

* ``test_the_admin_key_provisioner_carries_the_ciphertext`` is carried from
  cs-image-system-3's ``tests/test_encrypt_anywhere.py`` at
  ``v0.1.22.dev1`` (line 167), its ciphertext made with the test kit's
  ``encrypted`` and opened with the fixture's own test identity.
* The settle cases are rewritten from the helper ``_settle_with`` of
  ``tests/test_package_sources.py`` (line 194) and the four cases that use
  it, as cases of ``bake_provisioners.settle_provisioner`` over a run of
  this fixture whose OS builder is made to answer package-source lines:
  those lines run after the first-boot wait and before the runtime's own
  settle, between ``SOURCES_WITHOUT_SUDO`` and ``SOURCES_SUDO_RESTORED``;
  with none the step is the golden's; nothing after the settle step moves.
  Which Debian versions are retired, and what lines they get, is the
  default-os plugin's and stays in cs-image-system-3.
"""
from __future__ import annotations

from pathlib import Path

import hcl2
import pytest
from harness import DOCKER_IMAGE_BUILDER, FIXTURE_CONFIG, FixtureRun

from cs_image_system.base.encryption import decrypt_tree, reset_decrypted_plaintexts
from cs_image_system.packer_plugin.bake_provisioners import (
    SOURCES_SUDO_RESTORED,
    SOURCES_WITHOUT_SUDO,
    admin_user_commands,
)
from cs_image_system.system import testing as kit

DOCKER_BASE = "rh10-container"            # the fixture's docker base
DOCKER_INSTANCE = "imgfile-container"     # its chain root is rh10-container
BOOT_WAIT = 2                             # the settle's first lines: the first-boot wait and its comment
#: the lines the OS builder is made to answer, as a retired version's archive would
SOURCES = ["echo 'deb http://archive.example.invalid/one main' | sudo tee /etc/apt/sources.list >/dev/null",
           "sudo touch /etc/apt/archive.example.invalid"]


# ------------------------------------------------------------ the admin key

def test_the_admin_key_provisioner_carries_the_ciphertext(monkeypatch):
    monkeypatch.setenv("CSIS_CONFIG_IDENTITY", str(FIXTURE_CONFIG / kit.IDENTITY_FILE))
    reset_decrypted_plaintexts()
    try:
        marker = kit.encrypted(FIXTURE_CONFIG, "ssh-ed25519 AAAAsecretbody operator@host.example.invalid")
        opened = decrypt_tree({"k": marker})["k"]
        lines = "\n".join(admin_user_commands("csisadmin", [opened]))
        assert marker in lines
        assert "AAAAsecretbody" not in lines
    finally:
        reset_decrypted_plaintexts()


# ------------------------------------------------------------ the settle step

def _unquote(value: str) -> str:
    """One emitted HCL string as the shell line it carries."""
    s = value[1:-1] if value.startswith('"') and value.endswith('"') else value
    return s.replace('\\"', '"').replace("$${", "${").replace("%%{", "%{")


def _provisioners(generated: Path, lifecycle: str, label: str) -> list[tuple[str, list[str]]]:
    """The provisioners of the source ``label`` in the order the bake runs
    them, from every build file the builder wrote for the lifecycle: each
    its kind and the lines it runs."""
    out: list[tuple[str, list[str]]] = []
    for path in sorted((generated / lifecycle / DOCKER_IMAGE_BUILDER).rglob("*-build.pkr.hcl")):
        for build in hcl2.loads(path.read_text()).get("build", []):
            for prov in build.get("provisioner", []):
                (kind, body), = prov.items()
                if f'"{label}"' in (body.get("only") or []):
                    out.append((kind.strip('"'), [_unquote(c) for c in (body.get("inline") or [])]))
    return out


def _commands(lines: list[str]) -> list[str]:
    return [line for line in lines if not line.lstrip().startswith("#")]


def _bake(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, lifecycle: str, label: str,
          sources: list[str]) -> list[tuple[str, list[str]]]:
    """Emit the base and instance images with the fixture's OS builder
    answering ``sources`` as its package-source lines; the label's
    provisioners in the lifecycle."""
    where = tmp_path / ("with" if sources else "without")
    where.mkdir()
    run = FixtureRun(where, monkeypatch)
    try:
        model = run.ctx.os_builders[DOCKER_BASE].model
        monkeypatch.setattr(type(model), "package_sources_commands", lambda self: list(sources))
        assert run.run(["base-image", "instance-image"], apply=False).ok
        return _provisioners(run.generated, lifecycle, label)
    finally:
        run.restore_cwd()


CASES = [("base-image", f"docker.{DOCKER_BASE}"), ("instance-image", f"docker.{DOCKER_INSTANCE}")]


@pytest.mark.parametrize(("lifecycle", "label"), CASES, ids=["base-image", "instance-image"])
def test_with_no_package_sources_the_settle_step_is_the_goldens(tmp_path, monkeypatch, golden_dir, lifecycle, label):
    current = _bake(tmp_path, monkeypatch, lifecycle, label, [])
    assert current and current == _provisioners(golden_dir / "generated", lifecycle, label)
    assert not any(line in (SOURCES_WITHOUT_SUDO, SOURCES_SUDO_RESTORED) for _, lines in current for line in lines)


@pytest.mark.parametrize(("lifecycle", "label"), CASES, ids=["base-image", "instance-image"])
def test_package_sources_run_after_the_first_boot_and_before_the_runtimes_settle(tmp_path, monkeypatch, lifecycle,
                                                                                 label):
    current = _bake(tmp_path, monkeypatch, lifecycle, label, [])
    answered = _bake(tmp_path, monkeypatch, lifecycle, label, SOURCES)
    (kind_c, settle_c), (kind_a, settle_a) = current[0], answered[0]
    assert kind_c == kind_a == "shell"
    expected = settle_c[:BOOT_WAIT] + [SOURCES_WITHOUT_SUDO, *SOURCES, SOURCES_SUDO_RESTORED] + settle_c[BOOT_WAIT:]
    assert _commands(settle_a) == _commands(expected)
    assert answered[1:] == current[1:]            # nothing after the settle step moves
    first_install = next(i for i, line in enumerate(settle_a) if "dnf" in line or "apt-get" in line)
    assert settle_a.index(SOURCES_SUDO_RESTORED) < first_install     # before the runtime installs sudo and python3
