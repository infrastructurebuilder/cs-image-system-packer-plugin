# SPDX-FileCopyrightText: 2026 Mykel Alvis <mykelalvis@infrastructurebuilder.org>
#
# SPDX-License-Identifier: Apache-2.0

# The Packer image builder plugin's lifecycle: init, build, test, full-test, release.
# Modelled on the Okta plugin's Justfile, cut down to what an empty repository can do:
# the repository holds only its specification and licensing so far, so the one check
# is the licensing check. Specification 001's T009 replaces this file with the Okta
# plugin's whole Justfile, carried, once the package and its workspace are here.

set shell := ["bash", "-uc"]

# reuse, from the index, with the extra that detects a file's encoding without a system
# library (no workspace exists yet to hold it as a dev dependency)
reuse := "uvx --from 'reuse[charset-normalizer]>=6.2.0' reuse"

default:
	@just --list

# One-time setup, idempotent: nothing yet (no workspace; T006 and T009 add it)
init:
	@echo "init: nothing to set up yet (specification 001 adds the workspace)"

# Nothing to build yet: the package arrives with specification 001
build:
	@echo "build: nothing to build yet (specification 001 brings the package)"

# The local acceptance tests: today the licensing check alone
test: lint

# `test`, and nothing more yet
full-test: test

# Nothing to release until the package is here; refuses after a green full-test
release: full-test
	@echo "release: nothing to release yet (specification 001 brings the package and its release)"; exit 1

# The licensing check: an SPDX header or a REUSE.toml declaration on every file
lint:
	{{reuse}} lint
