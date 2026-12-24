"""Private hash/fixture receipt for the official Serie A 2026/27 match-program PDF.

Only the final-page next-round fixture table is parsed. The downloaded PDF is never
uploaded as a workflow artifact; the receipt contains its SHA-256 and schedule fields.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener

SOURCE_URL = (
    "https://images.legaseriea.it/image/private/fl_attachment/prd/"
    "wftn5ctagrv8erbwglgv.pdf"
)
ROME = ZoneInfo("Europe/Rome")
EXPECTED_MATCHDAY = 17
EXPECTED_CURRENT_MATCHDAY = 16
EXPECTED_PDF_SHA256 = "6d0fbd6722cad9e6f71da74818a4215ec5f2628c934a173fd8f2d1bbdd7a3fd7"
MAX_PDF_BYTES = 10_000_000
READ_CHUNK_BYTES = 64 * 1024
DOWNLOAD_TIMEOUT_SECONDS = 60
DOWNLOAD_USER_AGENT = "MARKET_ANCHOR_V2 official schedule verifier"
EXPECTED_FIXTURES = {
    ("CAGLIARI", "GENOA"): ("02/01/2027", "12:30"),
    ("FIORENTINA", "LAZIO"): ("02/01/2027", "15:00"),
    ("TORINO", "VENEZIA"): ("02/01/2027", "15:00"),
    ("ROMA", "FROSINONE"): ("02/01/2027", "18:00"),
    ("MONZA", "MILAN"): ("02/01/2027", "20:45"),
    ("INTER", "SASSUOLO"): ("03/01/2027", "12:30"),
    ("COMO", "LECCE"): ("03/01/2027", "15:00"),
    ("UDINESE", "ATALANTA"): ("03/01/2027", "15:00"),
    ("PARMA", "NAPOLI"): ("03/01/2027", "18:00"),
    ("BOLOGNA", "JUVENTUS"): ("03/01/2027", "20:45"),
}
_TEAM_PATTERN = "|".join(sorted((re.escape(team) for pair in EXPECTED_FIXTURES for team in pair), key=len, reverse=True))
_ROW_PATTERN = re.compile(
    rf"\b(?P<home>{_TEAM_PATTERN})\s+VS\s+"
    rf"(?P<away>{_TEAM_PATTERN})\s+"
    r"(?P<date>\d{2}/\d{2}/\d{4})\s+(?P<time>\d{2}:\d{2})\b",
    re.IGNORECASE,
)
_PRINTED_PATTERN = re.compile(
    r"Stampato\s+il\s*:\s*(\d{2}/\d{2}/\d{4})\s+alle\s+(\d{2}:\d{2}:\d{2})",
    re.IGNORECASE,
)


class ScheduleReceiptError(ValueError):
    """Raised when the official schedule document cannot be validated."""


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download_official_schedule_pdf(
    *, opener: Any | None = None, max_bytes: int = MAX_PDF_BYTES
) -> bytes:
    """Download only the pinned public PDF with bounded, no-redirect streaming."""
    if type(max_bytes) is not int or max_bytes <= 0 or max_bytes > MAX_PDF_BYTES:
        raise ScheduleReceiptError("PDF byte limit must be a positive bounded integer")
    request = Request(
        SOURCE_URL,
        headers={
            "Accept": "application/pdf",
            "Accept-Encoding": "identity",
            "User-Agent": DOWNLOAD_USER_AGENT,
        },
        method="GET",
    )
    client = opener if opener is not None else build_opener(_NoRedirectHandler())
    try:
        response = client.open(request, timeout=DOWNLOAD_TIMEOUT_SECONDS)
    except HTTPError as exc:
        try:
            exc.close()
        except Exception:
            pass
        if 300 <= exc.code < 400:
            raise ScheduleReceiptError("official PDF redirects are not permitted") from exc
        raise ScheduleReceiptError("official PDF request returned a non-success HTTP status") from exc
    except Exception as exc:
        raise ScheduleReceiptError("official PDF request failed") from exc

    try:
        status = getattr(response, "status", None)
        if status is None:
            status = response.getcode()
        if status != 200:
            raise ScheduleReceiptError("official PDF response must be HTTP 200")
        if response.geturl() != SOURCE_URL:
            raise ScheduleReceiptError("official PDF response URL differs from the pinned source URL")
        headers = getattr(response, "headers", None)
        if headers is None or not hasattr(headers, "get"):
            raise ScheduleReceiptError("official PDF response headers are unavailable")
        content_type = str(headers.get("Content-Type", "")).split(";", 1)[0].strip().casefold()
        if content_type != "application/pdf":
            raise ScheduleReceiptError("official schedule response Content-Type must be application/pdf")
        content_encoding = str(headers.get("Content-Encoding", "identity")).strip().casefold()
        if content_encoding not in {"", "identity"}:
            raise ScheduleReceiptError("official schedule response must use identity Content-Encoding")

        expected_length = None
        raw_length = headers.get("Content-Length")
        if raw_length is not None:
            raw_length = str(raw_length).strip()
            if not raw_length.isdigit():
                raise ScheduleReceiptError("official PDF Content-Length is invalid")
            expected_length = int(raw_length)
            if expected_length > max_bytes:
                raise ScheduleReceiptError("official PDF Content-Length exceeds the byte limit")

        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = response.read(min(READ_CHUNK_BYTES, max_bytes - total + 1))
            if not chunk:
                break
            if not isinstance(chunk, bytes):
                raise ScheduleReceiptError("official PDF response body is not bytes")
            total += len(chunk)
            if total > max_bytes:
                raise ScheduleReceiptError("official PDF response exceeds the byte limit")
            chunks.append(chunk)
        if total == 0:
            raise ScheduleReceiptError("official PDF response body is empty")
        if expected_length is not None and total != expected_length:
            raise ScheduleReceiptError("official PDF body length differs from Content-Length")
        return b"".join(chunks)
    except ScheduleReceiptError:
        raise
    except Exception as exc:
        raise ScheduleReceiptError("official PDF response could not be read safely") from exc
    finally:
        response.close()


def parse_match_program_text(text: str) -> dict[str, Any]:
    if not isinstance(text, str) or not text.strip():
        raise ScheduleReceiptError("official match-program page text is empty")
    normalized = re.sub(r"\s+", " ", text.replace("|", " ")).strip()
    if not re.search(r"SERIE A ENILIVE 2026[-/]2027", normalized, re.IGNORECASE):
        raise ScheduleReceiptError("document is not the official Serie A 2026/27 match program")
    current_matchday = re.search(r"Giornata\s+(\d+)", normalized, re.IGNORECASE)
    if not current_matchday or int(current_matchday.group(1)) != EXPECTED_CURRENT_MATCHDAY:
        raise ScheduleReceiptError("match-program current matchday is not the expected round 16")
    next_section = re.search(
        r"IL\s+PROSSIMO\s+TURNO(.*)$",
        normalized,
        re.IGNORECASE,
    )
    if not next_section:
        raise ScheduleReceiptError("next-round fixture section is missing")
    printed = _PRINTED_PATTERN.search(normalized)
    if not printed:
        raise ScheduleReceiptError("official document print timestamp is missing")
    fixture_section = re.split(
        r"Stampato\s+il\s*:", next_section.group(1), maxsplit=1, flags=re.IGNORECASE
    )[0]
    try:
        printed_local = datetime.strptime(
            f"{printed.group(1)} {printed.group(2)}", "%d/%m/%Y %H:%M:%S"
        ).replace(tzinfo=ROME)
    except ValueError as exc:
        raise ScheduleReceiptError("official document print timestamp is invalid") from exc

    fixtures = []
    for match in _ROW_PATTERN.finditer(fixture_section):
        home = match.group("home").upper()
        away = match.group("away").upper()
        date_text = match.group("date")
        time_text = match.group("time")
        fixtures.append({
            "home": home,
            "away": away,
            "kickoff_local": f"{date_text} {time_text}",
        })
    keys = [(row["home"], row["away"]) for row in fixtures]
    if len(fixtures) != 10 or len(keys) != len(set(keys)):
        raise ScheduleReceiptError("next-round fixture table must contain exactly ten unique fixtures")
    expected = {
        (home, away): f"{date} {time}"
        for (home, away), (date, time) in EXPECTED_FIXTURES.items()
    }
    actual = {(row["home"], row["away"]): row["kickoff_local"] for row in fixtures}
    if actual != expected:
        raise ScheduleReceiptError("official next-round fixtures differ from the expected matchday 17 table")
    return {
        "current_matchday": EXPECTED_CURRENT_MATCHDAY,
        "target_matchday": EXPECTED_MATCHDAY,
        "document_printed_at_local": printed_local.isoformat(),
        "fixtures": sorted(fixtures, key=lambda row: (row["kickoff_local"], row["home"])),
    }


def build_schedule_receipt(
    pdf_bytes: bytes,
    *,
    target_home: str = "CAGLIARI",
    target_away: str = "GENOA",
    source_url: str = SOURCE_URL,
    expected_pdf_sha256: str | None = EXPECTED_PDF_SHA256,
) -> dict[str, Any]:
    if not isinstance(pdf_bytes, bytes) or not pdf_bytes:
        raise ScheduleReceiptError("official PDF bytes are required")
    pdf_sha256 = hashlib.sha256(pdf_bytes).hexdigest()
    if expected_pdf_sha256 is not None:
        if not isinstance(expected_pdf_sha256, str) or re.fullmatch(r"[0-9a-f]{64}", expected_pdf_sha256) is None:
            raise ScheduleReceiptError("expected PDF SHA-256 must be 64 lowercase hexadecimal characters")
        if pdf_sha256 != expected_pdf_sha256:
            raise ScheduleReceiptError("official PDF bytes differ from the preregistered SHA-256")
    try:
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(pdf_bytes), strict=True)
        if len(reader.pages) != 10:
            raise ScheduleReceiptError("official match-program PDF must contain exactly ten pages")
        page_text = reader.pages[9].extract_text() or ""
    except ScheduleReceiptError:
        raise
    except Exception as exc:
        raise ScheduleReceiptError("official match-program PDF could not be parsed") from exc
    parsed = parse_match_program_text(page_text)
    target = next(
        (row for row in parsed["fixtures"]
         if row["home"] == target_home.upper() and row["away"] == target_away.upper()),
        None,
    )
    if target is None:
        raise ScheduleReceiptError("requested target fixture is absent from the official next-round table")
    kickoff_local = datetime.strptime(target["kickoff_local"], "%d/%m/%Y %H:%M").replace(tzinfo=ROME)
    printed_local = datetime.fromisoformat(parsed["document_printed_at_local"])
    if not printed_local < kickoff_local:
        raise ScheduleReceiptError("official document print timestamp is not before target kickoff")
    return {
        "schema_version": "MARKET_ANCHOR_V2_OFFICIAL_SCHEDULE_RECEIPT_V1",
        "source_name": "Lega Serie A official match program",
        "source_url": source_url,
        "pdf_sha256": pdf_sha256,
        "page_number": 10,
        "current_matchday": parsed["current_matchday"],
        "target_matchday": parsed["target_matchday"],
        "document_printed_at_local": parsed["document_printed_at_local"],
        "document_printed_at_utc": printed_local.astimezone(ZoneInfo("UTC")).isoformat(),
        "fixture_count": len(parsed["fixtures"]),
        "fixtures": parsed["fixtures"],
        "target_fixture": {
            "home": target["home"],
            "away": target["away"],
            "kickoff_local": kickoff_local.isoformat(),
            "kickoff_utc": kickoff_local.astimezone(ZoneInfo("UTC")).isoformat(),
        },
        "server_time_attested": False,
        "schedule_receipt_eligible_for_quote": False,
        "target_outcomes_read": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, help="read an already-downloaded PDF")
    parser.add_argument("--download", action="store_true", help="download the pinned official PDF with bounded no-redirect transport")
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--target-home", default="CAGLIARI")
    parser.add_argument("--target-away", default="GENOA")
    args = parser.parse_args()
    if args.download == (args.pdf is not None):
        parser.error("provide exactly one of --pdf or --download")
    pdf_bytes = download_official_schedule_pdf() if args.download else args.pdf.read_bytes()
    receipt = build_schedule_receipt(
        pdf_bytes,
        target_home=args.target_home,
        target_away=args.target_away,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "pdf_sha256": receipt["pdf_sha256"],
        "fixture_count": receipt["fixture_count"],
        "target_fixture": receipt["target_fixture"],
        "server_time_attested": False,
        "schedule_receipt_eligible_for_quote": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
