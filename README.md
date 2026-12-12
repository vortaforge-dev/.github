# VortaForge organization defaults

This repository contains shared community-health guidance for the
[VortaForge](https://github.com/vortaforge-dev) organization and the README shown on
its public organization profile. It complements, rather than replaces, the
project-specific instructions in [vortaforge-dev/core](https://github.com/vortaforge-dev/core).

## Datapack policy

`vortaforge-dev/core` currently supports an explicit allowlist of datapack
roots. The list and the archived snapshots are maintained there; see its
[archival policy](https://github.com/vortaforge-dev/core/blob/main/docs/ARCHIVAL.md).
This repository carries the organisation-wide blocklist mirror:

- `blocklist/blocklist.json` — account blocklist mirror. **Generated**; do not
  edit by hand.
- `generated/blocklist.json` — the same data in a stable path for tooling.
- `scripts/blocklist_sync.py` — checks or updates both copies from the core
  repository's source file.
- `.github/workflows/datapack-blocklist-sync.yml` — daily mirror check. If the
  mirror drifts, it prepares an automation branch and opens an issue linking to
  a pull request for human review.

This repository distributes the list; it does not enforce it. The active guard
is in [`vortaforge-dev/core`](https://github.com/vortaforge-dev/core/blob/main/scripts/repo/datapack_guard.py).
This workflow does not inspect GitHub profiles, infer account categories, or
change the list's enforcement reach.

Read [`blocklist/README.md`](blocklist/README.md) before changing an entry.

GitHub uses these files for any repository in the organization that does not
provide its own copy. `LICENSE`, `CODEOWNERS`, `.gitignore`, `.gitattributes` and
workflows are **not** inherited and must live in each repository.
