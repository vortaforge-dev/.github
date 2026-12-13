# patches/

This directory retains a historical `git format-patch` snapshot of the
organisation-wide blocklist rollout for provenance. It is not the maintained
source of truth.

> [!WARNING]
> **Do not apply the historical patch as-is.** It predates the current policy
> and includes the retired profile-scanning workflow, helper code, and docs.
> Applying it would reintroduce behavior removed from the maintained
> repository. The patch file is intentionally preserved verbatim; the active
> blocklist mirror and sync workflow are the versions in the current tree.
> For recovery, review the current core blocklist and current implementation,
> then selectively restore only the required mirror changes. Do not run
> `git am` on this patch.

| File | Historical contents |
|---|---|
| `0001-feat-blocklist-organisation-wide-datapack-blocklist-.patch` | Original blocklist rollout mailbox, including the subsequently retired profile-scan path. |

Base commit recorded in the mailbox: `bc8fca4`.

## Verify the maintained mirror

```bash
python3 scripts/blocklist_sync.py --check --core ../core    # exit 0 = in step
```

> [!NOTE]
> `blocklist/blocklist.json` and `generated/blocklist.json` are maintained
> mirrors. Run `--write --core ../core` instead of editing them by hand; the
> sync check will report drift if they differ from core.
