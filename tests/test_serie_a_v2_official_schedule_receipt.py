import hashlib
import sys
import types
import unittest
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch

from serie_a_v2_official_schedule_receipt import (
    EXPECTED_FIXTURES,
    SOURCE_URL,
    ScheduleReceiptError,
    build_schedule_receipt,
    download_official_schedule_pdf,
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


class FakeDownloadResponse:
    def __init__(self, body, *, status=200, url=SOURCE_URL, headers=None):
        self.body = body
        self.status = status
        self.url = url
        self.headers = headers or {
            "Content-Type": "application/pdf",
            "Content-Length": str(len(body)),
            "Content-Encoding": "identity",
        }
        self.offset = 0
        self.read_sizes = []
        self.closed = False

    def getcode(self):
        return self.status

    def geturl(self):
        return self.url

    def read(self, size=-1):
        self.read_sizes.append(size)
        if size < 0:
            size = len(self.body) - self.offset
        end = min(self.offset + size, len(self.body))
        chunk = self.body[self.offset:end]
        self.offset = end
        return chunk

    def close(self):
        self.closed = True


class FakeDownloadOpener:
    def __init__(self, response=None, error=None):
        self.response = response
        self.error = error
        self.request = None
        self.timeout = None

    def open(self, request, timeout):
        self.request = request
        self.timeout = timeout
        if self.error is not None:
            raise self.error
        return self.response


class OfficialScheduleDownloadTests(unittest.TestCase):
    def response(self, body=b"%PDF-1.7 bytes", **kwargs):
        return FakeDownloadResponse(body, **kwargs)

    def test_download_uses_pinned_https_url_identity_encoding_and_bounded_stream(self):
        body = b"%PDF-1.7 official schedule bytes"
        response = self.response(body)
        opener = FakeDownloadOpener(response=response)
        actual = download_official_schedule_pdf(opener=opener, max_bytes=1024)
        request_headers = {key.casefold(): value for key, value in opener.request.header_items()}
        self.assertEqual(actual, body)
        self.assertEqual(opener.request.full_url, SOURCE_URL)
        self.assertEqual(request_headers["accept"], "application/pdf")
        self.assertEqual(request_headers["accept-encoding"], "identity")
        self.assertEqual(opener.timeout, 60)
        self.assertTrue(response.closed)
        self.assertTrue(all(0 < size <= 64 * 1024 + 1 for size in response.read_sizes))

    def test_download_accepts_missing_content_length_but_still_enforces_stream_cap(self):
        body = b"%PDF-1.7"
        response = self.response(body, headers={
            "Content-Type": "application/pdf",
            "Content-Encoding": "identity",
        })
        self.assertEqual(
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response), max_bytes=64),
            body,
        )
        self.assertTrue(response.closed)

    def test_download_rejects_http_redirect_without_following_it(self):
        error = HTTPError(SOURCE_URL, 302, "Found", {}, None)
        opener = FakeDownloadOpener(error=error)
        with self.assertRaisesRegex(ScheduleReceiptError, "redirects are not permitted"):
            download_official_schedule_pdf(opener=opener)
        self.assertEqual(opener.request.full_url, SOURCE_URL)

    def test_download_rejects_changed_final_url(self):
        response = self.response(url="https://cdn.example.invalid/changed.pdf")
        with self.assertRaisesRegex(ScheduleReceiptError, "response URL"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response))
        self.assertTrue(response.closed)

    def test_download_rejects_non_200_status(self):
        response = self.response(status=503)
        with self.assertRaisesRegex(ScheduleReceiptError, "HTTP 200"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response))
        self.assertTrue(response.closed)

    def test_download_rejects_non_pdf_content_type(self):
        response = self.response(headers={
            "Content-Type": "text/html",
            "Content-Length": "14",
        })
        with self.assertRaisesRegex(ScheduleReceiptError, "Content-Type"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response))
        self.assertTrue(response.closed)

    def test_download_rejects_compressed_response(self):
        response = self.response(headers={
            "Content-Type": "application/pdf",
            "Content-Encoding": "gzip",
            "Content-Length": "14",
        })
        with self.assertRaisesRegex(ScheduleReceiptError, "identity Content-Encoding"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response))
        self.assertTrue(response.closed)

    def test_download_rejects_invalid_content_length(self):
        response = self.response(headers={
            "Content-Type": "application/pdf",
            "Content-Length": "14x",
        })
        with self.assertRaisesRegex(ScheduleReceiptError, "Content-Length is invalid"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response))
        self.assertTrue(response.closed)
        self.assertEqual(response.read_sizes, [])

    def test_download_rejects_declared_size_over_limit_before_reading(self):
        response = self.response(headers={
            "Content-Type": "application/pdf",
            "Content-Length": "100",
        })
        with self.assertRaisesRegex(ScheduleReceiptError, "Content-Length exceeds"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response), max_bytes=32)
        self.assertTrue(response.closed)
        self.assertEqual(response.read_sizes, [])

    def test_download_rejects_actual_stream_overrun_without_content_length(self):
        response = self.response(
            b"123456",
            headers={"Content-Type": "application/pdf", "Content-Encoding": "identity"},
        )
        with self.assertRaisesRegex(ScheduleReceiptError, "exceeds the byte limit"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response), max_bytes=5)
        self.assertTrue(response.closed)

    def test_download_rejects_content_length_mismatch(self):
        response = self.response(b"123456", headers={
            "Content-Type": "application/pdf",
            "Content-Length": "5",
        })
        with self.assertRaisesRegex(ScheduleReceiptError, "differs from Content-Length"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response), max_bytes=32)
        self.assertTrue(response.closed)

    def test_download_rejects_empty_body(self):
        response = self.response(b"")
        with self.assertRaisesRegex(ScheduleReceiptError, "body is empty"):
            download_official_schedule_pdf(opener=FakeDownloadOpener(response=response))
        self.assertTrue(response.closed)

    def test_download_rejects_unbounded_limit_arguments(self):
        for invalid in (True, 0, -1, 10_000_001, "100"):
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ScheduleReceiptError, "byte limit"):
                    download_official_schedule_pdf(opener=FakeDownloadOpener(), max_bytes=invalid)

    def test_workflow_uses_bounded_downloader_and_never_uploads_pdf_artifacts(self):
        workflow = Path(".github/workflows/serie-a-v2-official-schedule-receipt-validation.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn("--download", workflow)
        self.assertNotIn("curl -fL", workflow)
        self.assertNotIn("upload-artifact@", workflow)


if __name__ == "__main__":
    unittest.main()
