#!/usr/bin/env python3
"""Regression tests for scripts/blocklist_sync.py (stdlib only)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SYNC = ROOT / "scripts" / "blocklist_sync.py"
sys.path.insert(0, str(ROOT / "scripts"))

import blocklist_sync  # noqa: E402


def source_blocklist() -> dict:
    """A minimal stand-in for vortaforge-dev/core's blocklist."""
    return {
        "schema_version": 1,
        "updated_on": "2026-11-05",
        "$comment": "source copy",
        "managed": {"owners": ["tickwarden"], "accounts": ["github-actions"]},
        "policy": {},
        "blocked": [
            {"id": "zeta", "logins": ["Zeta"], "user_ids": [2],
             "enforcement": "block", "reason": "second"},
            {"id": "alpha", "logins": ["Alpha"], "user_ids": [1],
             "enforcement": "block", "reason": "first"},
        ],
    }


class Determinism(unittest.TestCase):
    """The mirror must be a pure function of the source."""

    def test_generated_on_comes_from_the_source_not_today(self):
        out = blocklist_sync.normalise(source_blocklist())
        self.assertEqual(out["generated_on"], "2026-11-05")

    def test_generated_on_is_stable_across_calls(self):
        self.assertEqual(blocklist_sync.normalise(source_blocklist()),
                         blocklist_sync.normalise(source_blocklist()))

    def test_normalise_does_not_mutate_the_source(self):
        src = source_blocklist()
        before = json.dumps(src, sort_keys=True)
        blocklist_sync.normalise(src)
        self.assertEqual(json.dumps(src, sort_keys=True), before)

    def test_entries_are_sorted_for_stable_output(self):
        out = blocklist_sync.normalise(source_blocklist())
        self.assertEqual([e["id"] for e in out["blocked"]], ["alpha", "zeta"])


class BothFilesAreChecked(unittest.TestCase):
    """The generated copy is published for tooling and must be verified too."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sync-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.target = self.tmp / "blocklist" / "blocklist.json"
        self.generated = self.tmp / "generated" / "blocklist.json"
        self.core = self.tmp / "core"
        (self.core / "blocklist").mkdir(parents=True)
        (self.core / "blocklist" / "blocklist.json").write_text(
            json.dumps(source_blocklist()), encoding="utf-8")
        self._saved = (blocklist_sync.TARGET, blocklist_sync.GENERATED)
        blocklist_sync.TARGET = self.target
        blocklist_sync.GENERATED = self.generated
        self.addCleanup(self._restore)

    def _restore(self):
        blocklist_sync.TARGET, blocklist_sync.GENERATED = self._saved

    def _run(self, write: bool) -> int:
        return blocklist_sync.mirror(self.core, fetch=False, write=write)

    def test_write_then_check_is_clean(self):
        self.assertEqual(self._run(write=True), 0)
        self.assertEqual(self._run(write=False), 0)

    def test_a_corrupt_generated_copy_is_drift(self):
        self.assertEqual(self._run(write=True), 0)
        self.generated.write_text('{"corrupted": true}\n', encoding="utf-8")
        self.assertEqual(self._run(write=False), 1)

    def test_a_missing_generated_copy_is_drift(self):
        self.assertEqual(self._run(write=True), 0)
        self.generated.unlink()
        self.assertEqual(self._run(write=False), 1)

    def test_write_repairs_a_corrupt_generated_copy(self):
        self.assertEqual(self._run(write=True), 0)
        self.generated.write_text("{}", encoding="utf-8")
        self.assertEqual(self._run(write=True), 0)
        self.assertEqual(self.target.read_text(), self.generated.read_text())

    def test_check_reports_without_writing(self):
        self.assertEqual(self._run(write=False), 1)
        self.assertFalse(self.target.exists(), "--check must not write")
        self.assertFalse(self.generated.exists(), "--check must not write")


class NoUnnecessaryCommits(unittest.TestCase):
    """Daily sync output must change only when the source changes."""

    def test_rendering_twice_produces_identical_bytes(self):
        src = source_blocklist()
        a = json.dumps(blocklist_sync.normalise(src), indent=2, ensure_ascii=False)
        b = json.dumps(blocklist_sync.normalise(src), indent=2, ensure_ascii=False)
        self.assertEqual(a, b)

    def test_a_source_change_does_show_up_as_drift(self):
        src = source_blocklist()
        first = json.dumps(blocklist_sync.normalise(src), indent=2, ensure_ascii=False)
        src["blocked"].append({"id": "zeta2", "logins": ["Zeta2"], "reason": "new"})
        second = json.dumps(blocklist_sync.normalise(src), indent=2, ensure_ascii=False)
        self.assertNotEqual(first, second)

    def test_a_new_source_date_is_reflected(self):
        src = source_blocklist()
        first = blocklist_sync.normalise(src)["generated_on"]
        src["updated_on"] = "2026-12-01"
        self.assertNotEqual(first, blocklist_sync.normalise(src)["generated_on"])


class ProfileScanningRemoved(unittest.TestCase):
    """Profile data collection was removed, not merely disabled by policy."""

    def test_policy_has_no_profile_scan_configuration(self):
        policy = json.loads((ROOT / "blocklist/blocklist.json").read_text(
            encoding="utf-8"))["policy"]
        for key in ("profile_scan", "profile_scan_action", "profile_tokens",
                    "profile_exempt_tokens"):
            self.assertNotIn(key, policy)

    def test_legacy_cli_switch_is_not_supported(self):
        proc = subprocess.run(
            [sys.executable, str(SYNC), "--scan-profiles", "--login", "someone"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("unrecognized arguments", proc.stderr)

    def test_missing_source_is_an_environment_error(self):
        with tempfile.TemporaryDirectory(prefix="sync-missing-") as tmp:
            proc = subprocess.run(
                [sys.executable, str(SYNC), "--check", "--core", tmp],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("unable to load or update", proc.stderr)

    def test_workflow_does_not_collect_profiles_or_upload_scan_reports(self):
        workflow = (ROOT / ".github/workflows/datapack-blocklist-sync.yml").read_text(
            encoding="utf-8")
        for obsolete in ("profile-scan", "--scan-profiles", "--json author",
                         "Collect accounts", "Upload scan report"):
            self.assertNotIn(obsolete, workflow)


class MirrorBranchProtection(unittest.TestCase):
    """The automation branch may be refreshed, but races must fail closed."""

    def test_mirror_push_uses_a_lease_for_the_fixed_branch(self):
        workflow = (ROOT / ".github" / "workflows" / "datapack-blocklist-sync.yml").read_text(
            encoding="utf-8")
        self.assertIn('branch="automation/blocklist-mirror"', workflow)
        self.assertIn('git ls-remote --exit-code --heads origin "refs/heads/${branch}"', workflow)
        self.assertIn(
            'git push --force-with-lease="refs/heads/${branch}:${expected}" origin "HEAD:${branch}"',
            workflow,
        )
        self.assertNotIn("git push --force origin", workflow)


if __name__ == "__main__":
    unittest.main()
