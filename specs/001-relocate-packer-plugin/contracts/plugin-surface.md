# Contract: what the plugin keeps, and what it may reach

**Plan**: [../plan.md](../plan.md) | **Date**: 2026-12-07

What a configuration, the system's loader and the package index see of
the plugin is the same after the move as at the cut (FR-001, FR-003).

## Names kept

| What | Name |
| --- | --- |
| distribution | `cs-image-system-packer-plugin` |
| import package | `cs_image_system.packer_plugin` |
| entry point | `[project.entry-points."cs_image_system.plugins.image"]` `packer_plugin = "cs_image_system.packer_plugin.main:initialize"` |
| image builder word | `packer`, bare or qualified by the plugin's namespace |
| older keys | `packer-ebs`, `packer-gce`, `packer-docker`: each loads as the `packer` builder and logs one INFO line naming `packer` |
| executable check | the version checker of the `packer` executable |
| emitted files | the Packer root of each block (`*-build.pkr.hcl`, `*-plugins.pkr.hcl`, `*-vars.pkr.hcl`, `*-ebs-ansible-setup.pkr.hcl`, the source file), the staged `csis-mods` bundle and the playbooks beside it, byte for byte as at the cut |

## What it may import

| Of the system | Allowed |
| --- | --- |
| `cs_image_system.contract` | yes, by the range `>=0.5.8,<0.6` (the floor raised at T023: the test kit imports `cs_image_system.contract.image_provider`, first in 0.5.8) |
| `cs_image_system.base` (the kit) | yes, within its declared surfaces, by `>=0.2.11,<0.3` |
| `cs_image_system.hashicorp_utils` | yes, within its declared surfaces, by `>=0.2.8,<0.3` |
| `cs_image_system.engine` | no |
| any other plugin, a runtime included | no |

`just surface-check` and
`packages/packer-plugin/tests/test_keeps_to_the_surface.py` hold the
sources (and the plugin's own tests) to this (Constitution VI).

## What the tests may take besides

The `dev` and `index-pins` groups of the root manifest only, never the
plugin's own manifest ([research R5](../research.md#r5-what-the-tests-take-from-the-index)):
the command line and its test kit, the docker runtime, and the core
plugins the fixture declares, each by the range `>=0.1.22.dev1,<0.2`;
and, in `index-pins`, the Terraform roots library the docker runtime
takes, which is on the SDK's own line (`>=0.2.8,<0.3`).
