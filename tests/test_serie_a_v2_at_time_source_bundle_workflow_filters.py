"""Pin exact PR-event branch coverage for the original V2 at-time source-bundle CI."""
from __future__ import annotations

import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = (
    ROOT / ".github/workflows/serie-a-v2-strikerapi-at-time-source-bundle-exact-head.yml",
    ROOT / ".github/workflows/serie-a-v2-strikerapi-at-time-source-bundle-validation.yml",
)
PARENT_BASE_BRANCH = "research/v2-rate-limiter-regression-tests-20261228-run11"
CURRENT_HEAD_BRANCH = "research/v2-list-games-private-schedule-capture-20261228-run11"
PUSH_HEAD_BRANCH = "research/v2-list-games-schedule-witness-publisher-20261228-run11"


def branch_values(text: str, event: str) -> list[str]:
    lines = text.splitlines()
    try:
        start = lines.index(f"  {event}:")
    except ValueError as exc:
        raise AssertionError(f"missing {event} trigger") from exc
    if start + 1 >= len(lines) or lines[start + 1] != "    branches:":
        raise AssertionError(f"missing explicit {event}.branches filter")
    values = []
    for line in lines[start + 2:]:
        if line.startswith("      - "):
            values.append(line[len("      - "):])
        elif line.startswith("    "):
            break
    return values


class AtTimeSourceBundleWorkflowFilterTests(unittest.TestCase):
    def test_exact_head_workflows_cover_current_parent_and_head_for_pr_events(self):
        for path in WORKFLOWS:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                pr_branches = branch_values(text, "pull_request")
                self.assertIn(PARENT_BASE_BRANCH, pr_branches)
                self.assertIn(CURRENT_HEAD_BRANCH, pr_branches)

    def test_push_filters_are_unique_and_cover_current_head(self):
        for path in WORKFLOWS:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                push_branches = branch_values(text, "push")
                self.assertIn(PUSH_HEAD_BRANCH, push_branches)
                self.assertEqual(len(push_branches), len(set(push_branches)))

    def test_private_capture_pr_validation_pins_the_head_sha_not_the_merge_ref(self):
        path = ROOT / ".github/workflows/serie-a-v2-strikerapi-private-capture-validation.yml"
        text = path.read_text(encoding="utf-8")
        checkout = text.split("      - name: Checkout exact branch head", 1)[1].split("      - name:", 1)[0]
        self.assertIn("ref: ${{ github.event.pull_request.head.sha || github.sha }}", checkout)
        self.assertIn("EXPECTED_HEAD: ${{ github.event.pull_request.head.sha || github.sha }}", text)
        self.assertNotIn("EXPECTED_HEAD: ${{ github.sha }}", text)

    def test_pr_filters_are_unique(self):
        for path in WORKFLOWS:
            with self.subTest(path=path.name):
                text = path.read_text(encoding="utf-8")
                pr_branches = branch_values(text, "pull_request")
                self.assertEqual(len(pr_branches), len(set(pr_branches)))


if __name__ == "__main__":
    unittest.main()
