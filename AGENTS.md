# Agent guidance for the VortaForge organization-defaults repository

- The canonical blocklist is `vortaforge-dev/core`'s `blocklist/blocklist.json`.
  Never edit this repository's generated mirror files by hand; use
  `scripts/blocklist_sync.py --write --core ../core` and verify with `--check`.
- This repository distributes policy; it does not enforce the blocklist. Do
  not add profile inspection, account classification, or enforcement claims.
- Keep the sync workflow least-privilege. Pin third-party Actions by full commit
  SHA, and do not enable workflow-created approvals or merges for this policy
  repository.
- Run `python3 -m unittest discover -s tests -v`, the local blocklist mirror
  check, and `git diff --check` before proposing changes.
- Keep README and `blocklist/README.md` consistent with the workflow and the
  core repository's current policy; never describe a feature that is absent.
