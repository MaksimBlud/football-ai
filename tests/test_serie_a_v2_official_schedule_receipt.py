import hashlib
import sys
import types
import unittest
from unittest.mock import patch

from serie_a_v2_official_schedule_receipt import (
    EXPECTED_FIXTURES,
    ScheduleReceiptError,
    build_schedule_receipt,
    parse_match_program_text,
)

SCHEDULE_TEXT = """
MATCH PROGRAM
SERIE A ENILIVE 2026-2027
Giornata 16
ROMA VS JUVENTUS 19/12/2026 20:45
IL PROSSIMO TURNO
Squadra casa VS Squadra ospite Data e ora
CAGLIARI VS GENOA 02/01/2027 12:30
FIORENTINA VS LAZIO 02/01/2027 15:00
TORINO VS VENEZIA 02/01/2027 15:00
ROMA VS FROSINONE 02/01/2027 18:00
MONZA VS MILAN 02/01/2027 20:45
INTER VS SASSUOLO 03/01/2027 12:30
COMO VS LECCE 03/01/2027 15:00
UDINESE VS ATALANTA 03/01/2027 15:00
PARMA VS NAPOLI 03/01/2027 18:00
BOLOGNA VS JUVENTUS 03/01/2027 20:45
Footer
Stampato il: 16/12/2026 alle 16:01:50
"""


class FakePage:
    def extract_text(self):
        return SCHEDULE_TEXT


class FakeReader:
    def __init__(self, stream, strict=True):
        self.pages = [FakePage() for _ in range(10)]


class OfficialScheduleReceiptTests(unittest.TestCase):
    def test_parser_extracts_exact_matchday_17_fixture_set_and_print_time(self):
        result = parse_match_program_text(SCHEDULE_TEXT)
        self.assertEqual(result["current_matchday"], 16)
        self.assertEqual(result["target_matchday"], 17)
        self.assertEqual(len(result["fixtures"]), 10)
        self.assertEqual(
            {(row["home"], row["away"]) for row in result["fixtures"]},
            set(EXPECTED_FIXTURES),
        )
        self.assertEqual(result["document_printed_at_local"], "2026-12-16T16:01:50+01:00")

    def test_build_receipt_hashes_exact_pdf_bytes_and_converts_local_kickoff_to_utc(self):
        fake_pdf = b"%PDF-1.7 synthetic official schedule"
        fake_module = types.SimpleNamespace(PdfReader=FakeReader)
        with patch.dict(sys.modules, {"pypdf": fake_module}):
            receipt = build_schedule_receipt(
                fake_pdf,
                expected_pdf_sha256=hashlib.sha256(fake_pdf).hexdigest(),
            )
        self.assertEqual(receipt["pdf_sha256"], hashlib.sha256(fake_pdf).hexdigest())
        self.assertEqual(receipt["fixture_count"], 10)
        self.assertEqual(receipt["target_fixture"]["home"], "CAGLIARI")
        self.assertEqual(receipt["target_fixture"]["away"], "GENOA")
        self.assertEqual(receipt["target_fixture"]["kickoff_utc"], "2027-01-02T11:30:00+00:00")
        self.assertFalse(receipt["server_time_attested"])
        self.assertFalse(receipt["schedule_receipt_eligible_for_quote"])
        self.assertFalse(receipt["target_outcomes_read"])
        self.assertFalse(any(key in receipt for key in ("odds", "score", "result", "settlement")))


    def test_rejects_pdf_bytes_that_do_not_match_preregistered_sha(self):
        fake_pdf = b"%PDF-1.7 synthetic official schedule"
        fake_module = types.SimpleNamespace(PdfReader=FakeReader)
        with patch.dict(sys.modules, {"pypdf": fake_module}):
            with self.assertRaisesRegex(ScheduleReceiptError, "preregistered SHA-256"):
                build_schedule_receipt(fake_pdf, expected_pdf_sha256="0" * 64)

    def test_rejects_missing_or_duplicate_matchday_fixtures(self):
        missing = SCHEDULE_TEXT.replace("BOLOGNA VS JUVENTUS 03/01/2027 20:45", "")
        with self.assertRaisesRegex(ScheduleReceiptError, "exactly ten"):
            parse_match_program_text(missing)
        duplicate = SCHEDULE_TEXT.replace(
            "BOLOGNA VS JUVENTUS 03/01/2027 20:45",
            "CAGLIARI VS GENOA 02/01/2027 12:30",
        )
        with self.assertRaisesRegex(ScheduleReceiptError, "exactly ten"):
            parse_match_program_text(duplicate)

    def test_rejects_wrong_current_matchday_or_missing_print_timestamp(self):
        with self.assertRaisesRegex(ScheduleReceiptError, "current matchday"):
            parse_match_program_text(SCHEDULE_TEXT.replace("Giornata 16", "Giornata 15"))
        with self.assertRaisesRegex(ScheduleReceiptError, "print timestamp"):
            parse_match_program_text(SCHEDULE_TEXT.replace("Stampato il:", "Stampato:"))

    def test_rejects_wrong_target_fixture_and_non_pre_kickoff_document_print_time(self):
        fake_module = types.SimpleNamespace(PdfReader=FakeReader)
        with patch.dict(sys.modules, {"pypdf": fake_module}):
            with self.assertRaisesRegex(ScheduleReceiptError, "requested target fixture"):
                build_schedule_receipt(
                    b"%PDF", target_home="MILAN", target_away="INTER",
                    expected_pdf_sha256=hashlib.sha256(b"%PDF").hexdigest(),
                )
        late_text = SCHEDULE_TEXT.replace(
            "Stampato il: 16/12/2026 alle 16:01:50",
            "Stampato il: 03/01/2027 alle 16:01:50",
        )
        class LatePage:
            def extract_text(self):
                return late_text
        class LateReader:
            def __init__(self, stream, strict=True):
                self.pages = [LatePage() for _ in range(10)]
        with patch.dict(sys.modules, {"pypdf": types.SimpleNamespace(PdfReader=LateReader)}):
            with self.assertRaisesRegex(ScheduleReceiptError, "not before target kickoff"):
                build_schedule_receipt(
                b"%PDF", expected_pdf_sha256=hashlib.sha256(b"%PDF").hexdigest()
            )


if __name__ == "__main__":
    unittest.main()
