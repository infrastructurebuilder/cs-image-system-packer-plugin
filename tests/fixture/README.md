# The frozen test fixture

This tree is **owned by the tests** and is not a live configuration. Its
layout is that of a real configuration root; no run ever commits into it,
and `tests/harness.py` copies it into a temporary directory for every
test.

It is taken from cs-image-system-3's shared fixture
(`tests/fixtures/config`) at the cut, the release `v0.1.22.dev1`, with
its names unchanged, so this repository's golden (`tests/golden`) and that
repository's pin the same Packer emission. It holds what the Packer image
builder needs to bake on the docker runtime, and nothing else:

- the Packer image builder `pckr-docker` (`cfg/image-builders.yml`), on the
  docker runtime `docker-fixture` (`cfg/runtime-builders.yml`), which names
  a daemon that exists nowhere (`context: csis-fixture-daemon`): the
  harness stubs every daemon call with the docker family's own stubs, so no
  test reaches a daemon;
- the container base `rh10-container` (`cfg/os-builders.yml`) and the two
  images baked on it, `imgfile-container` and `imgfile-container-chained`
  (`images/image5.yaml`), the second built from the first, with one bash
  and one ansible modification (`cfg/mod-builders.yml`, `setup_dask.yml`);
- the POSIX group `pxgroup` that owns both images and its two personas
  (`groups/`; synthetic, their keys open nothing), on the POSIX group and
  user builders (`cfg/group-builders.yml`);
- the local state backend `local-dev` (`cfg/state-backends-3.yml`), the
  docker volume storage builder the base's `storage_types` asks for
  (`cfg/storage-builders.yml`), and the executables the tree names
  (`cfg/executables.yml`);
- the fixture's TEST age identity (`.age-identity`, `.age-recipient`),
  which opens the encrypted admin key in `cfg/_config.yml`.

It declares no instance and no storage (`instances/` and `storages/` hold
no YAML), and no other runtime.
