from __future__ import annotations

import hashlib
import json

import pytest

import serie_a_v2_schedule_source_binding as binding
from serie_a_v2_github_timestamp_witness import render_witness_body


REPOSITORY = "MaksimBlud/football-ai"
ISSUE = 987
AUTHOR = "MaksimBlud"
KICKOFF = "2027-01-02T11:30:00+00:00"
PDF = b"%PDF-1.4 synthetic pinned official schedule bytes"


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def fixture():
    return {
        "game_id": "game-123",
        "home_team_id": "team-1",
        "away_team_id": "team-2",
        "home_team": "Cagliari",
        "away_team": "Genoa",
        "kickoff_utc": KICKOFF,
    }


def schedule_receipt():
    pdf_sha = hashlib.sha256(PDF).hexdigest()
    rows = [
        {"home": "CAGLIARI", "away": "GENOA", "kickoff_local": "02/01/2027 12:30", "kickoff_utc": KICKOFF},
    ]
    for index in range(9):
        rows.append({
            "home": f"HOME {index}", "away": f"AWAY {index}",
            "kickoff_local": "03/01/2027 15:00",
            "kickoff_utc": f"2027-01-03T{12 + index:02d}:00:00+00:00",
        })
    return {
        "schema_version": binding.SCHEDULE_RECEIPT_SCHEMA,
        "source_name": "Lega Serie A official match program",
        "source_url": binding.SOURCE_URL,
        "pdf_sha256": pdf_sha,
        "page_number": 10,
        "current_matchday": 16,
        "target_matchday": 17,
        "document_printed_at_local": "2026-12-16T16:01:50+01:00",
        "document_printed_at_utc": "2026-12-16T15:01:50+00:00",
        "fixture_count": 10,
        "fixtures": rows,
        "target_fixture": {
            "home": "CAGLIARI", "away": "GENOA",
            "kickoff_local": "2027-01-02T12:30:00+01:00",
            "kickoff_utc": KICKOFF,
        },
        "server_time_attested": False,
        "schedule_receipt_eligible_for_quote": False,
        "target_outcomes_read": False,
    }


def source_witness():
    target = fixture()
    payload = {
        "schema_version": binding.GITHUB_WITNESS_SCHEMA_VERSION,
        "kind": "SOURCE_BUNDLE",
        "repository": REPOSITORY,
        "issue_number": ISSUE,
        "bundle_manifest_sha256": "b" * 64,
        "target_fixture": {
            "game_id": target["game_id"],
            "home_team_id": target["home_team_id"],
            "away_team_id": target["away_team_id"],
            "kickoff_utc": KICKOFF,
        },
    }
    return {
        "comment_id": 10,
        "created_at_utc": "2026-12-20T10:00:00Z",
        "payload": payload,
        "payload_sha256": hashlib.sha256(canonical(payload)).hexdigest(),
    }


def receipt_bytes():
    return canonical(schedule_receipt())



def source_comment(source=None, **changes):
    source = source or source_witness()
    created_at = source["created_at_utc"]
    comment = {
        "id": source["comment_id"],
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "user": {"login": AUTHOR},
        "created_at": created_at,
        "updated_at": created_at,
        "body": render_witness_body(source["payload"]),
    }
    comment.update(changes)
    return comment


def binding_payload(source=None):
    return binding.build_schedule_source_binding_payload(
        receipt_bytes(), PDF, source or source_witness(), fixture(),
        repository=REPOSITORY, issue_number=ISSUE,
    )


def schedule_comment(payload=None, **changes):
    body = binding.render_schedule_binding_body(payload or binding_payload())
    comment = {
        "id": 11,
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "user": {"login": AUTHOR},
        "created_at": "2026-12-20T10:01:00Z",
        "updated_at": "2026-12-20T10:01:00Z",
        "body": body,
    }
    comment.update(changes)
    return comment


def verified_schedule_witness():
    return binding.verify_schedule_binding_comment(
        schedule_comment(),
        schedule_receipt_bytes=receipt_bytes(),
        pdf_bytes=PDF,
        source_witness=source_witness(),
        provider_fixture=fixture(),
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
    )


def quote_witness(source=None, *, comment_id=12, created_at="2026-12-20T10:03:00Z"):
    source = source or source_witness()
    payload = {
        "schema_version": binding.GITHUB_WITNESS_SCHEMA_VERSION,
        "kind": "QUOTE_BUNDLE",
        "repository": REPOSITORY,
        "issue_number": ISSUE,
        "bundle_manifest_sha256": "c" * 64,
        "target_fixture": source["payload"]["target_fixture"],
        "source_witness_comment_id": source["comment_id"],
        "source_witness_payload_sha256": source["payload_sha256"],
    }
    return {
        "comment_id": comment_id,
        "created_at_utc": created_at,
        "payload": payload,
        "payload_sha256": hashlib.sha256(canonical(payload)).hexdigest(),
    }


def test_schedule_receipt_is_bound_to_exact_source_manifest_and_pdf_sha(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    payload = binding_payload()
    assert payload["schedule_receipt_sha256"] == hashlib.sha256(receipt_bytes()).hexdigest()
    assert payload["schedule_pdf_sha256"] == hashlib.sha256(PDF).hexdigest()
    assert payload["source_bundle_manifest_sha256"] == "b" * 64
    assert payload["source_witness_comment_id"] == 10
    assert payload["official_target_fixture"]["home"] == "CAGLIARI"
    assert payload["official_target_fixture"]["away"] == "GENOA"


def test_binding_comment_and_three_stage_server_time_order_are_verified(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    schedule = verified_schedule_witness()
    quote = quote_witness(source)
    result = binding.verify_schedule_source_quote_order(
        source, schedule, quote,
        [{"captured_at_utc": "2026-12-20T10:02:00Z"}],
        quote_fixture=fixture(),
        kickoff_utc=KICKOFF,
    )
    assert result["schedule_receipt_bound_to_source_bundle"] is True
    assert result["quote_receipt_eligible_for_evaluation"] is False
    assert result["target_outcomes_read"] is False
    assert result["source_witness_comment_id"] == 10
    assert result["schedule_witness_comment_id"] == 11
    assert result["quote_witness_comment_id"] == 12


def test_exact_official_pdf_pin_is_enforced(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", "d" * 64)
    with pytest.raises(binding.ScheduleSourceBindingError, match="preregistered pin"):
        binding_payload()


def test_pdf_bytes_must_match_receipt_sha(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    with pytest.raises(binding.ScheduleSourceBindingError, match="PDF bytes"):
        binding.build_schedule_source_binding_payload(
            receipt_bytes(), b"different pdf", source_witness(), fixture(),
            repository=REPOSITORY, issue_number=ISSUE,
        )


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("server_time_attested", True, "must not self-assert"),
        ("schedule_receipt_eligible_for_quote", True, "remain non-eligible"),
        ("target_outcomes_read", True, "must remain unread"),
        ("pdf_sha256", "bad", "lowercase SHA-256"),
        ("source_url", "https://example.invalid/file.pdf", "pinned official PDF"),
        ("fixture_count", 9, "fixture count changed"),
    ],
)
def test_receipt_contract_fails_closed(monkeypatch, field, value, message):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    receipt = schedule_receipt()
    receipt[field] = value
    with pytest.raises(binding.ScheduleSourceBindingError, match=message):
        binding.build_schedule_source_binding_payload(
            canonical(receipt), PDF, source_witness(), fixture(),
            repository=REPOSITORY, issue_number=ISSUE,
        )


def test_duplicate_keys_and_non_finite_json_are_rejected(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    duplicate = b'{"schema_version":"x","schema_version":"y"}'
    with pytest.raises(binding.ScheduleSourceBindingError, match="duplicate JSON key"):
        binding.build_schedule_source_binding_payload(
            duplicate, PDF, source_witness(), fixture(),
            repository=REPOSITORY, issue_number=ISSUE,
        )
    nonfinite = receipt_bytes()[:-1] + b',"extra":NaN}'
    with pytest.raises(binding.ScheduleSourceBindingError, match="non-standard JSON constant"):
        binding.build_schedule_source_binding_payload(
            nonfinite, PDF, source_witness(), fixture(),
            repository=REPOSITORY, issue_number=ISSUE,
        )


def test_source_witness_must_be_verified_and_match_exact_fixture(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    source["payload"]["bundle_manifest_sha256"] = "e" * 64
    with pytest.raises(binding.ScheduleSourceBindingError, match="payload SHA-256 mismatch"):
        binding_payload(source)
    source = source_witness()
    source["payload"]["target_fixture"]["game_id"] = "different"
    source["payload_sha256"] = hashlib.sha256(canonical(source["payload"])).hexdigest()
    with pytest.raises(binding.ScheduleSourceBindingError, match="differs from provider fixture"):
        binding_payload(source)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"user": {"login": "someone-else"}}, "not the repository owner"),
        ({"updated_at": "2026-12-20T10:01:01Z"}, "was edited"),
        ({"issue_url": "https://api.github.com/repos/else/repo/issues/1"}, "another issue"),
        ({"created_at": "2026-12-20T09:59:00Z", "updated_at": "2026-12-20T09:59:00Z"}, "follow source witness"),
        ({"created_at": "2027-01-02T11:31:00Z", "updated_at": "2027-01-02T11:31:00Z"}, "precede kickoff"),
    ],
)
def test_schedule_binding_comment_must_be_owner_authored_unedited_and_in_window(monkeypatch, changes, message):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    with pytest.raises(binding.ScheduleSourceBindingError, match=message):
        binding.verify_schedule_binding_comment(
            schedule_comment(**changes),
            schedule_receipt_bytes=receipt_bytes(),
            pdf_bytes=PDF,
            source_witness=source_witness(),
            provider_fixture=fixture(),
            repository=REPOSITORY,
            issue_number=ISSUE,
            expected_author=AUTHOR,
        )


def test_official_fixture_identity_and_kickoff_must_match_provider(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    wrong = fixture()
    wrong["home_team"] = "Inter"
    with pytest.raises(binding.ScheduleSourceBindingError, match="home team differs"):
        binding.build_schedule_source_binding_payload(
            receipt_bytes(), PDF, source_witness(), wrong,
            repository=REPOSITORY, issue_number=ISSUE,
        )
    wrong = fixture()
    wrong["kickoff_utc"] = "2027-01-02T12:30:00+00:00"
    wrong_source = source_witness()
    wrong_source["payload"]["target_fixture"]["kickoff_utc"] = wrong["kickoff_utc"]
    wrong_source["payload_sha256"] = hashlib.sha256(canonical(wrong_source["payload"])).hexdigest()
    with pytest.raises(binding.ScheduleSourceBindingError, match="kickoff differs"):
        binding.build_schedule_source_binding_payload(
            receipt_bytes(), PDF, wrong_source, wrong,
            repository=REPOSITORY, issue_number=ISSUE,
        )


def test_schedule_witness_must_precede_every_quote_snapshot(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    schedule = verified_schedule_witness()
    quote = quote_witness(source)
    with pytest.raises(binding.ScheduleSourceBindingError, match="outside the schedule/source"):
        binding.verify_schedule_source_quote_order(
            source, schedule, quote,
            [{"captured_at_utc": "2026-12-20T10:00:30Z"}],
            quote_fixture=fixture(),
        kickoff_utc=KICKOFF,
        )


def test_quote_witness_must_reference_the_same_source_witness(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    schedule = verified_schedule_witness()
    quote = quote_witness(source)
    quote["payload"]["source_witness_comment_id"] = 999
    quote["payload_sha256"] = hashlib.sha256(canonical(quote["payload"])).hexdigest()
    with pytest.raises(binding.ScheduleSourceBindingError, match="exact source witness"):
        binding.verify_schedule_source_quote_order(
            source, schedule, quote,
            [{"captured_at_utc": "2026-12-20T10:02:00Z"}],
            quote_fixture=fixture(),
        kickoff_utc=KICKOFF,
        )


class FakeResponse:
    def __init__(self, *, status_code, url, payload, headers=None):
        self.status_code = status_code
        self.url = url
        self._payload = payload
        self.headers = headers or {"Content-Type": "application/json"}
        self.history = []

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, comment, source=None):
        self.comment = comment
        self.source = source or source_comment()
        self.calls = []

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        return FakeResponse(status_code=201, url=url, payload={"id": self.comment["id"]})

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        comment = self.source if url.endswith(f"/{self.source['id']}") else self.comment
        return FakeResponse(status_code=200, url=url, payload=comment)


def test_explicit_github_witness_post_and_reread_use_no_redirects(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    payload = binding_payload()
    comment = schedule_comment(payload)
    session = FakeSession(comment, source_comment())
    result = binding.create_schedule_source_binding_witness(
        session,
        token="explicit-test-token",
        schedule_receipt_bytes=receipt_bytes(),
        pdf_bytes=PDF,
        source_witness=source_witness(),
        provider_fixture=fixture(),
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
    )
    assert result["comment_id"] == 11
    assert [call[0] for call in session.calls] == ["GET", "POST", "GET"]
    assert all(call[2]["allow_redirects"] is False for call in session.calls)
    assert "explicit-test-token" not in comment["body"]


def test_import_and_payload_builder_do_not_make_network_calls(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    payload = binding_payload()
    assert payload["kind"] == "SCHEDULE_SOURCE_BINDING"
    assert "odds" not in json.dumps(payload).lower()



def test_provider_quote_fixture_names_must_match_official_schedule(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    schedule = verified_schedule_witness()
    wrong = fixture()
    wrong["home_team"] = "Inter"
    with pytest.raises(binding.ScheduleSourceBindingError, match="home team name differs"):
        binding.verify_schedule_quote_fixture_identity(
            source, schedule, wrong, kickoff_utc=KICKOFF,
        )


def test_provider_quote_fixture_team_ids_must_match_source_witness(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    schedule = verified_schedule_witness()
    wrong = fixture()
    wrong["away_team_id"] = "different-team"
    with pytest.raises(binding.ScheduleSourceBindingError, match="IDs or kickoff differ"):
        binding.verify_schedule_quote_fixture_identity(
            source, schedule, wrong, kickoff_utc=KICKOFF,
        )


def test_provider_quote_fixture_kickoff_must_match_official_schedule(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    schedule = verified_schedule_witness()
    wrong = fixture()
    wrong["kickoff_utc"] = "2027-01-02T12:30:00+00:00"
    with pytest.raises(binding.ScheduleSourceBindingError, match="IDs or kickoff differ"):
        binding.verify_schedule_quote_fixture_identity(
            source, schedule, wrong, kickoff_utc=KICKOFF,
        )


def test_schedule_binding_creation_reverifies_owner_source_comment_before_post(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    forged = dict(source)
    forged["created_at_utc"] = "2026-12-20T10:02:00Z"
    session = FakeSession(schedule_comment(), source_comment(source))
    with pytest.raises(
        binding.ScheduleSourceBindingError,
        match="does not match the owner-authored source witness",
    ):
        binding.create_schedule_source_binding_witness(
            session,
            token="explicit-test-token",
            schedule_receipt_bytes=receipt_bytes(),
            pdf_bytes=PDF,
            source_witness=forged,
            provider_fixture=fixture(),
            repository=REPOSITORY,
            issue_number=ISSUE,
            expected_author=AUTHOR,
        )
    assert [call[0] for call in session.calls] == ["GET"]


def test_schedule_binding_creation_rejects_edited_source_comment_before_post(monkeypatch):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    source = source_witness()
    edited = source_comment(source, updated_at="2026-12-20T10:00:01Z")
    session = FakeSession(schedule_comment(), edited)
    with pytest.raises(
        binding.ScheduleSourceBindingError,
        match="GitHub source-bundle witness comment is invalid",
    ):
        binding.create_schedule_source_binding_witness(
            session,
            token="explicit-test-token",
            schedule_receipt_bytes=receipt_bytes(),
            pdf_bytes=PDF,
            source_witness=source,
            provider_fixture=fixture(),
            repository=REPOSITORY,
            issue_number=ISSUE,
            expected_author=AUTHOR,
        )
    assert [call[0] for call in session.calls] == ["GET"]
