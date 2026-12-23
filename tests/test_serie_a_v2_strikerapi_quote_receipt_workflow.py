from __future__ import annotations

from pathlib import Path
import unittest


class StrikerApiQuoteReceiptWorkflowTests(unittest.TestCase):
    def test_pull_request_checks_out_and_verifies_the_source_head(self):
        workflow = Path(
            ".github/workflows/serie-a-v2-strikerapi-quote-receipt-validation.yml"
        ).read_text(encoding="utf-8")
        expected = "${{ github.event.pull_request.head.sha || github.sha }}"
        self.assertIn(f"ref: {expected}", workflow)
        self.assertIn(f"EXPECTED_HEAD: {expected}", workflow)
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("git rev-parse HEAD", workflow)


if __name__ == "__main__":
    unittest.main()
