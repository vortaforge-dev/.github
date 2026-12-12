# blocklist/ (organisation-wide)

**Generated. Do not edit by hand.** The source of truth is
`vortaforge-dev/core`'s `blocklist/blocklist.json`; this copy is written by
`scripts/blocklist_sync.py` and mirrored in
`generated/blocklist.json`.

| File | Meaning |
|---|---|
| `blocklist.json` | The mirror, normalised (sorted entries, `generated_on`, `generated_from`). |
| `../generated/blocklist.json` | The same data for tooling that should not read the editable path. |

## How enforcement works

**Distribution and enforcement are different things.** This repository
publishes the policy; it does not enforce it. Concretely:

1. `vortaforge-dev/core`'s guard (`scripts/repo/datapack_guard.py`) is the only
   component that enforces the list. It checks blocked logins and numeric user
   ids on the core repository's guarded paths; `datapack-approved` is the
   documented maintainer override for review-level entries.
2. This repository's workflow mirrors the core file. If it detects drift, it
   prepares an automation branch and opens an issue with a pull-request link
   for a human to review. It does not modify any other repository or enforce
   the list.
3. Entries are explicit policy decisions maintained in core. This repository
   does not inspect public profiles or infer account categories.

### What "organisation-wide" does and does not mean here

The list is organisation-*wide* in scope, not in reach:

- One canonical list, mirrored here so it is visible and reviewable where
  organisation policy usually lives.
- Enforcement reach is **`vortaforge-dev/core` only**. A blocked account can
  still open a pull request on another repository in the organisation; nothing
  there checks it by default.
- GitHub's organisation default community files do not propagate workflows, so
  this repository cannot make other repositories run the guard.

Making the reach match the scope would mean either enabling organisation-wide
rulesets (a GitHub setting, not a file in this repository) or having every
repository run the guard. Until one of those exists, this README does not
claim more than the first point.

## Changing the list

```bash
# in a vortaforge-dev/core checkout
$EDITOR blocklist/blocklist.json
python3 scripts/repo/datapack_guard.py --audit-refs --blocklist

# in this repository, to preview/refresh the mirror locally
python3 scripts/blocklist_sync.py --check --core ../core   # exit 1 = drift
python3 scripts/blocklist_sync.py --write --core ../core
```

Every entry needs a `reason`, an `added_on` and an `added_by`. Exact logins
only — no wildcards; use `ref_patterns` for branch/tag names and `user_ids` for
rename-proof numeric ids. This file is public and will be read by the blocked
person, so the reason must be a policy decision, not an insult.
