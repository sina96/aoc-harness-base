# Security policy

## Reporting a vulnerability

Report security issues privately through GitHub: **Security → Report a vulnerability** on this repository. Please include the steps to reproduce and the AoC Coach version (`.coach/manifest.json`). You'll get a reply within a week.

## What counts

- **The installer** (`install.sh`, `install.py`): it downloads code and writes files in the target repo and in harness configs.
- **The input fetcher** (`fetch.py`): it reads the learner's Advent of Code session cookie.
- **The hooks and launchers**: they run on every agent turn in an installed repo.

Old-school mode's guard keeps a learner honest; a determined agent can get around it, so a bypass of the guard is a regular bug rather than a vulnerability.

## Supported versions

Fixes go into the latest release. Plugin installs update through each harness; vendor installs update with `python3 .coach/bin/coach.py update`.
