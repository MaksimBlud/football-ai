"""Offline verifier for schedule < source < quote < kickoff V2 witnesses.

Consumes already owner-authenticated GitHub-comment witnesses. No provider,
GitHub, Supabase, model, inference, or outcome access occurs in this module.
"""
from __future__ import annotations
import hashlib, json, re
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

from serie_a_v2_strikerapi_credit_plan import project_scheduled_fixture_response

SCHEDULE_SCHEMA = "MARKET_ANCHOR_V2_SCHEDULE_FIRST_SCHEDULE_WITNESS_V1"
SOURCE_SCHEMA = "MARKET_ANCHOR_V2_SCHEDULE_FIRST_SOURCE_WITNESS_V1"
QUOTE_SCHEMA = "MARKET_ANCHOR_V2_SCHEDULE_FIRST_QUOTE_WITNESS_V1"
SHA = re.compile(r"^[0-9a-f]{64}$")
TARGET_FIELDS = {"game_id", "home_team_id", "away_team_id", "kickoff_utc"}
SCHEDULE_FIELDS = {"schema_version", "kind", "repository", "issue_number", "request_sha256", "response_sha256", "target_fixture", "target_outcomes_read", "no_bet", "evaluation_eligible"}
SOURCE_FIELDS = {"schema_version", "kind", "repository", "issue_number", "bundle_manifest_sha256", "source_archive_sha256", "schedule_witness_comment_id", "schedule_witness_payload_sha256", "target_fixture", "target_outcomes_read", "no_bet", "evaluation_eligible"}
QUOTE_FIELDS = {"schema_version", "kind", "repository", "issue_number", "quote_bundle_manifest_sha256", "quote_archive_sha256", "quote_snapshot_projection_sha256", "source_archive_sha256", "schedule_witness_comment_id", "schedule_witness_payload_sha256", "source_witness_comment_id", "source_witness_payload_sha256", "target_fixture", "target_outcomes_read", "no_bet", "evaluation_eligible"}

GITHUB_API_BASE = "https://api.github.com"
MAX_WITNESS_COMMENT_BYTES = 32_768
WITNESS_COMMENT_MARKERS = {
    "schedule": "<!-- MARKET_ANCHOR_V2_SCHEDULE_FIRST_SCHEDULE_WITNESS_V1 -->",
    "source": "<!-- MARKET_ANCHOR_V2_SCHEDULE_FIRST_SOURCE_WITNESS_V1 -->",
    "quote": "<!-- MARKET_ANCHOR_V2_SCHEDULE_FIRST_QUOTE_WITNESS_V1 -->",
}
WITNESS_COMMENT_CONFIG = {
    "schedule": (SCHEDULE_SCHEMA, "SCHEDULE_RESPONSE", SCHEDULE_FIELDS),
    "source": (SOURCE_SCHEMA, "SOURCE_BUNDLE", SOURCE_FIELDS),
    "quote": (QUOTE_SCHEMA, "QUOTE_BUNDLE", QUOTE_FIELDS),
}

class ScheduleFirstWitnessError(ValueError):
    """Invalid schedule-first chronology, identity, or SHA binding."""

def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result: raise ScheduleFirstWitnessError(f"duplicate JSON key: {key}")
        result[key] = value
    return result

def _reject_constant(value: str) -> None:
    raise ScheduleFirstWitnessError(f"non-standard JSON constant is forbidden: {value}")

def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime): dt = value
    elif isinstance(value, str):
        try: dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc: raise ScheduleFirstWitnessError(f"{label} is not ISO-8601") from exc
    else: raise ScheduleFirstWitnessError(f"{label} is not an aware timestamp")
    if dt.tzinfo is None or dt.utcoffset() is None: raise ScheduleFirstWitnessError(f"{label} lacks timezone")
    return dt.astimezone(timezone.utc)

def _canonical(value: Any) -> bytes:
    try: return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    except (TypeError, ValueError) as exc: raise ScheduleFirstWitnessError("payload is not finite canonical JSON") from exc

def _sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or not SHA.fullmatch(value): raise ScheduleFirstWitnessError(f"{label} is not lowercase SHA-256")
    return value

def _exact_nonempty_bytes(value: Any, expected_sha: Any, label: str) -> bytes:
    """Require a non-empty exact byte payload and bind it to its frozen SHA."""
    if not isinstance(value, bytes) or not value:
        raise ScheduleFirstWitnessError(f"{label} exact non-empty bytes are required")
    if hashlib.sha256(value).hexdigest() != _sha(expected_sha, f"{label} SHA"):
        raise ScheduleFirstWitnessError(f"{label} bytes SHA mismatch")
    return value

def _target(value: Any) -> dict[str, str]:
    if not isinstance(value, Mapping) or set(value) != TARGET_FIELDS: raise ScheduleFirstWitnessError("target fixture schema mismatch")
    ids = [value.get("game_id"), value.get("home_team_id"), value.get("away_team_id")]
    if any(isinstance(v, bool) or not isinstance(v, (str, int)) or not str(v).strip() for v in ids): raise ScheduleFirstWitnessError("target fixture IDs are invalid")
    if str(ids[1]).strip() == str(ids[2]).strip(): raise ScheduleFirstWitnessError("home and away IDs must differ")
    return {"game_id": str(ids[0]).strip(), "home_team_id": str(ids[1]).strip(), "away_team_id": str(ids[2]).strip(), "kickoff_utc": _utc(value.get("kickoff_utc"), "kickoff").isoformat()}

def _witness(value: Any, schema: str, kind: str, fields: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, Mapping) or set(value) != {"comment_id", "created_at_utc", "payload", "payload_sha256"}: raise ScheduleFirstWitnessError(f"{label} is not a verified witness")
    if type(value.get("comment_id")) is not int or value["comment_id"] <= 0: raise ScheduleFirstWitnessError(f"{label} comment ID is invalid")
    p = value.get("payload")
    if not isinstance(p, Mapping) or set(p) != fields: raise ScheduleFirstWitnessError(f"{label} payload fields differ from frozen schema")
    if p.get("schema_version") != schema or p.get("kind") != kind: raise ScheduleFirstWitnessError(f"{label} schema/kind mismatch")
    if p.get("target_outcomes_read") is not False or p.get("no_bet") is not True or p.get("evaluation_eligible") is not False: raise ScheduleFirstWitnessError(f"{label} is not outcome-blind, NO_BET and evaluation-ineligible")
    digest = hashlib.sha256(_canonical(dict(p))).hexdigest()
    if digest != _sha(value.get("payload_sha256"), f"{label} payload SHA"): raise ScheduleFirstWitnessError(f"{label} payload SHA mismatch")
    return {"id": value["comment_id"], "time": _utc(value.get("created_at_utc"), f"{label} server time"), "payload": dict(p), "sha": digest}


def verify_schedule_first_witness_comment(
    comment: Mapping[str, Any],
    *,
    repository: str,
    issue_number: int,
    expected_author: str,
    witness_kind: str,
) -> dict[str, Any]:
    """Authenticate one owner-authored, unedited GitHub issue comment witness.

    The GitHub API comment object is supplied by the caller. This function
    performs no network access and fails closed on author, issue, edit-time,
    marker, canonical JSON, schema, or outcome-blind flag mismatches.
    """
    if not isinstance(repository, str) or not re.fullmatch(
        r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository
    ):
        raise ScheduleFirstWitnessError("witness repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleFirstWitnessError("witness issue number must be positive")
    owner = repository.split("/", 1)[0]
    if (
        not isinstance(expected_author, str)
        or expected_author.casefold() != owner.casefold()
    ):
        raise ScheduleFirstWitnessError("expected author must be the repository owner")
    if witness_kind not in WITNESS_COMMENT_CONFIG:
        raise ScheduleFirstWitnessError("unknown schedule-first witness kind")
    if not isinstance(comment, Mapping) or not isinstance(comment.get("user"), Mapping):
        raise ScheduleFirstWitnessError("GitHub witness comment is malformed")
    author = comment["user"].get("login")
    if not isinstance(author, str) or author.casefold() != owner.casefold():
        raise ScheduleFirstWitnessError("witness comment author is not the repository owner")
    comment_id = comment.get("id")
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleFirstWitnessError("witness comment ID is invalid")
    expected_issue_url = (
        f"{GITHUB_API_BASE}/repos/{repository}/issues/{issue_number}"
    )
    if comment.get("issue_url") != expected_issue_url:
        raise ScheduleFirstWitnessError("witness comment belongs to another issue")
    created_at = comment.get("created_at")
    updated_at = comment.get("updated_at")
    if (
        not isinstance(created_at, str)
        or not isinstance(updated_at, str)
        or updated_at != created_at
    ):
        raise ScheduleFirstWitnessError("witness comment is missing timestamps or was edited")
    created = _utc(created_at, "witness comment server time")
    body = comment.get("body")
    marker = WITNESS_COMMENT_MARKERS[witness_kind]
    if not isinstance(body, str) or not body.startswith(marker + "\n"):
        raise ScheduleFirstWitnessError("witness comment marker is missing")
    payload_text = body[len(marker) + 1:]
    payload_bytes = payload_text.encode("utf-8")
    if not payload_bytes or len(payload_bytes) > MAX_WITNESS_COMMENT_BYTES:
        raise ScheduleFirstWitnessError("witness comment payload is empty or exceeds the fixed byte limit")
    try:
        payload = json.loads(
            payload_text,
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_constant,
        )
    except ScheduleFirstWitnessError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ScheduleFirstWitnessError("witness comment payload is not strict JSON") from exc
    schema, kind, fields = WITNESS_COMMENT_CONFIG[witness_kind]
    if not isinstance(payload, dict):
        raise ScheduleFirstWitnessError("witness comment payload must be a JSON object")
    if payload.get("schema_version") != schema or payload.get("kind") != kind:
        raise ScheduleFirstWitnessError("witness comment schema/kind mismatch")
    if set(payload) != fields:
        raise ScheduleFirstWitnessError("witness comment payload fields differ from the frozen schema")
    if (
        payload.get("repository") != repository
        or type(payload.get("issue_number")) is not int
        or payload.get("issue_number") != issue_number
    ):
        raise ScheduleFirstWitnessError("witness comment repository/issue mismatch")
    if (
        payload.get("target_outcomes_read") is not False
        or payload.get("no_bet") is not True
        or payload.get("evaluation_eligible") is not False
    ):
        raise ScheduleFirstWitnessError("witness comment is not outcome-blind, NO_BET and evaluation-ineligible")
    _target(payload.get("target_fixture"))
    canonical = _canonical(payload)
    if canonical != payload_bytes:
        raise ScheduleFirstWitnessError("witness comment payload is not canonical JSON")
    return {
        "comment_id": comment_id,
        "created_at_utc": created.isoformat(),
        "payload": payload,
        "payload_sha256": hashlib.sha256(canonical).hexdigest(),
    }


def verify_schedule_first_chain_from_comments(
    schedule_comment: Mapping[str, Any],
    source_comment: Mapping[str, Any],
    quote_comment: Mapping[str, Any],
    quote_snapshots: Sequence[Mapping[str, Any]],
    *,
    repository: str,
    issue_number: int,
    expected_author: str,
    schedule_request_bytes: bytes,
    schedule_response_bytes: bytes,
    source_archive_bytes: bytes,
    source_manifest_bytes: bytes,
    quote_archive_bytes: bytes,
    quote_manifest_bytes: bytes,
    kickoff_utc: str,
) -> dict[str, Any]:
    """Authenticate all three GitHub comments, then verify the frozen witness chain."""
    schedule = verify_schedule_first_witness_comment(
        schedule_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        witness_kind="schedule",
    )
    source = verify_schedule_first_witness_comment(
        source_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        witness_kind="source",
    )
    quote = verify_schedule_first_witness_comment(
        quote_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        witness_kind="quote",
    )
    return verify_schedule_first_chain(
        schedule,
        source,
        quote,
        quote_snapshots,
        schedule_request_bytes=schedule_request_bytes,
        schedule_response_bytes=schedule_response_bytes,
        source_archive_bytes=source_archive_bytes,
        source_manifest_bytes=source_manifest_bytes,
        quote_archive_bytes=quote_archive_bytes,
        quote_manifest_bytes=quote_manifest_bytes,
        kickoff_utc=kickoff_utc,
    )


def _manifest_bytes(raw: bytes, expected_sha: str, label: str) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw:
        raise ScheduleFirstWitnessError(f"{label} exact bytes are required")
    if hashlib.sha256(raw).hexdigest() != _sha(expected_sha, f"{label} SHA"):
        raise ScheduleFirstWitnessError(f"{label} exact-byte SHA mismatch")
    try:
        parsed = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)
    except ScheduleFirstWitnessError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ScheduleFirstWitnessError(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(parsed, dict) or _canonical(parsed) != raw:
        raise ScheduleFirstWitnessError(f"{label} is not canonical JSON")
    return parsed


def _verify_schedule_request_response(
    request_bytes: bytes,
    response_bytes: bytes,
    *,
    expected_request_sha256: str,
    expected_response_sha256: str,
    target: Mapping[str, str],
    schedule_server_time: datetime,
) -> None:
    """Verify exact list_games request and its outcome-blind fixture projection.

    The raw response is parsed only through the provider's frozen scheduled-page
    projection. That projection rejects completed-match summaries, non-null
    result/score placeholders, market fields, and undocumented response fields.
    """
    if len(request_bytes) > 16_384 or len(response_bytes) > 2_000_000:
        raise ScheduleFirstWitnessError("schedule request or response exceeds the fixed byte limit")
    request = _manifest_bytes(request_bytes, expected_request_sha256, "schedule request")
    required = {"league", "season", "stage", "status", "date", "limit", "offset"}
    allowed = required | {"team"}
    if not required.issubset(request) or set(request) - allowed:
        raise ScheduleFirstWitnessError("schedule request fields differ from the frozen list_games contract")
    if (
        str(request.get("league", "")).casefold() != "seriea"
        or type(request.get("season")) is not int or request.get("season") != 2026
        or str(request.get("stage", "")).casefold() != "league"
        or str(request.get("status", "")).casefold() != "scheduled"
    ):
        raise ScheduleFirstWitnessError("schedule request is not the 2026/27 Serie A scheduled list_games contract")
    request_date = request.get("date")
    target_date = target["kickoff_utc"][:10]
    if not isinstance(request_date, str) or request_date != target_date:
        raise ScheduleFirstWitnessError("schedule request date differs from witnessed target kickoff UTC date")
    limit = request.get("limit")
    offset = request.get("offset")
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ScheduleFirstWitnessError("schedule request limit must be an integer from 1 through 200")
    if type(offset) is not int or offset < 0:
        raise ScheduleFirstWitnessError("schedule request offset must be a non-negative integer")
    requested_team = request.get("team")
    if requested_team is not None:
        if isinstance(requested_team, bool) or not isinstance(requested_team, (str, int)):
            raise ScheduleFirstWitnessError("schedule request team filter is invalid")
        requested_team = str(requested_team).strip()
        if requested_team not in {target["home_team_id"], target["away_team_id"]}:
            raise ScheduleFirstWitnessError("schedule request team filter differs from witnessed target fixture")

    if hashlib.sha256(response_bytes).hexdigest() != _sha(expected_response_sha256, "schedule response SHA"):
        raise ScheduleFirstWitnessError("schedule response bytes SHA mismatch")
    try:
        envelope = json.loads(
            response_bytes.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_constant,
        )
    except ScheduleFirstWitnessError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ScheduleFirstWitnessError("schedule response is not strict UTF-8 JSON") from exc
    if not isinstance(envelope, dict) or set(envelope) != {"data"} or not isinstance(envelope.get("data"), dict):
        raise ScheduleFirstWitnessError("schedule response must contain only the documented list_games data envelope")
    try:
        projected = project_scheduled_fixture_response(
            envelope["data"],
            as_of_utc=schedule_server_time,
        )
    except Exception as exc:
        raise ScheduleFirstWitnessError(
            "schedule response failed the outcome-blind list_games fixture projection"
        ) from exc
    if not projected:
        raise ScheduleFirstWitnessError("schedule response contains no scheduled fixtures")
    for row in projected:
        if row.get("match_date") != request_date:
            raise ScheduleFirstWitnessError("schedule response fixture date differs from the exact list_games date filter")
        if requested_team is not None and requested_team not in {
            str(row.get("home_team_id", "")).strip(),
            str(row.get("away_team_id", "")).strip(),
        }:
            raise ScheduleFirstWitnessError("schedule response fixture differs from the exact list_games team filter")
    matches = [row for row in projected if row.get("game_id") == target["game_id"]]
    if len(matches) != 1:
        raise ScheduleFirstWitnessError("witnessed target game ID must occur exactly once in the schedule response")
    row = matches[0]
    projected_target = _target({
        "game_id": row["game_id"],
        "home_team_id": row["home_team_id"],
        "away_team_id": row["away_team_id"],
        "kickoff_utc": row["kickoff_utc"],
    })
    if projected_target != dict(target):
        raise ScheduleFirstWitnessError("schedule response target fixture differs from the exact schedule witness")


def verify_schedule_first_chain(schedule_witness: Mapping[str, Any], source_witness: Mapping[str, Any], quote_witness: Mapping[str, Any], quote_snapshots: Sequence[Mapping[str, Any]], *, schedule_request_bytes: bytes, schedule_response_bytes: bytes, source_archive_bytes: bytes, source_manifest_bytes: bytes, quote_archive_bytes: bytes, quote_manifest_bytes: bytes, kickoff_utc: str) -> dict[str, Any]:
    """Verify exact raw bytes, manifests, witness references and server order; never grants evaluation."""
    s = _witness(schedule_witness, SCHEDULE_SCHEMA, "SCHEDULE_RESPONSE", SCHEDULE_FIELDS, "schedule")
    src = _witness(source_witness, SOURCE_SCHEMA, "SOURCE_BUNDLE", SOURCE_FIELDS, "source")
    q = _witness(quote_witness, QUOTE_SCHEMA, "QUOTE_BUNDLE", QUOTE_FIELDS, "quote")
    if len({s["id"], src["id"], q["id"]}) != 3:
        raise ScheduleFirstWitnessError("schedule, source and quote witnesses must have distinct GitHub comment IDs")
    sp, xp, qp = s["payload"], src["payload"], q["payload"]
    repo, issue = sp.get("repository"), sp.get("issue_number")
    if not isinstance(repo, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or type(issue) is not int or issue <= 0: raise ScheduleFirstWitnessError("schedule repository/issue is invalid")
    if any(p.get("repository") != repo or p.get("issue_number") != issue for p in (xp, qp)): raise ScheduleFirstWitnessError("witnesses belong to different repositories or issues")
    _exact_nonempty_bytes(schedule_request_bytes, sp.get("request_sha256"), "schedule request")
    _exact_nonempty_bytes(schedule_response_bytes, sp.get("response_sha256"), "schedule response")
    source_manifest = _manifest_bytes(source_manifest_bytes, xp.get("bundle_manifest_sha256"), "source manifest")
    quote_manifest = _manifest_bytes(quote_manifest_bytes, qp.get("quote_bundle_manifest_sha256"), "quote manifest")
    source_archive = _sha(xp.get("source_archive_sha256"), "source archive SHA")
    _exact_nonempty_bytes(source_archive_bytes, source_archive, "source archive")
    quote_archive = _sha(qp.get("quote_archive_sha256"), "quote archive SHA")
    _exact_nonempty_bytes(quote_archive_bytes, quote_archive, "quote archive")
    source_required = {"source_archive_sha256": source_archive, "schedule_witness_comment_id": s["id"], "schedule_witness_payload_sha256": s["sha"], "target_outcomes_read": False, "no_bet": True, "evaluation_eligible": False}
    quote_required = {"source_archive_sha256": source_archive, "quote_archive_sha256": quote_archive, "quote_snapshot_projection_sha256": _sha(qp.get("quote_snapshot_projection_sha256"), "quote snapshot projection SHA"), "schedule_witness_comment_id": s["id"], "schedule_witness_payload_sha256": s["sha"], "source_witness_comment_id": src["id"], "source_witness_payload_sha256": src["sha"], "target_outcomes_read": False, "no_bet": True, "evaluation_eligible": False}
    if any(source_manifest.get(k) != v for k, v in source_required.items()) or _target(source_manifest.get("target_fixture")) != _target(sp.get("target_fixture")): raise ScheduleFirstWitnessError("source manifest bytes do not bind the exact schedule witness and frozen target")
    if any(quote_manifest.get(k) != v for k, v in quote_required.items()) or _target(quote_manifest.get("target_fixture")) != _target(sp.get("target_fixture")): raise ScheduleFirstWitnessError("quote manifest bytes do not bind the exact schedule/source witnesses and frozen target")
    if _sha(qp.get("source_archive_sha256"), "quote source archive SHA") != source_archive: raise ScheduleFirstWitnessError("quote references a different source archive")
    if (xp.get("schedule_witness_comment_id"), xp.get("schedule_witness_payload_sha256")) != (s["id"], s["sha"]): raise ScheduleFirstWitnessError("source does not reference exact schedule witness")
    if (qp.get("schedule_witness_comment_id"), qp.get("schedule_witness_payload_sha256")) != (s["id"], s["sha"]): raise ScheduleFirstWitnessError("quote does not reference exact schedule witness")
    if (qp.get("source_witness_comment_id"), qp.get("source_witness_payload_sha256")) != (src["id"], src["sha"]): raise ScheduleFirstWitnessError("quote does not reference exact source witness")
    target = _target(sp.get("target_fixture"))
    _verify_schedule_request_response(
        schedule_request_bytes,
        schedule_response_bytes,
        expected_request_sha256=sp.get("request_sha256"),
        expected_response_sha256=sp.get("response_sha256"),
        target=target,
        schedule_server_time=s["time"],
    )
    if target != _target(xp.get("target_fixture")) or target != _target(qp.get("target_fixture")): raise ScheduleFirstWitnessError("schedule/source/quote fixture identities differ")
    kickoff = _utc(kickoff_utc, "requested kickoff")
    if kickoff != _utc(target["kickoff_utc"], "witnessed kickoff"): raise ScheduleFirstWitnessError("requested kickoff differs from witnessed fixture")
    if not s["time"] < src["time"] < q["time"] < kickoff: raise ScheduleFirstWitnessError("server order must be strictly schedule < source < quote < kickoff")
    if not isinstance(quote_snapshots, Sequence) or isinstance(quote_snapshots, (str, bytes)) or not quote_snapshots: raise ScheduleFirstWitnessError("at least one quote snapshot is required")
    times=[]; projection=[]
    for i, row in enumerate(quote_snapshots):
        if not isinstance(row, Mapping): raise ScheduleFirstWitnessError(f"quote snapshot {i} is malformed")
        if set(row) != {"target_fixture", "captured_at_utc"}:
            raise ScheduleFirstWitnessError("quote snapshot projection must contain only target_fixture and captured_at_utc")
        if _target(row.get("target_fixture")) != target: raise ScheduleFirstWitnessError("quote snapshot target fixture differs from witnessed fixture")
        t=_utc(row.get("captured_at_utc"), f"quote snapshot {i} capture time")
        if not src["time"] < t <= q["time"] or t >= kickoff: raise ScheduleFirstWitnessError("quote capture is outside source-witnessed pre-kickoff window")
        times.append(t); projection.append({"target_fixture":target,"captured_at_utc":t.isoformat()})
    if hashlib.sha256(_canonical(projection)).hexdigest() != _sha(qp.get("quote_snapshot_projection_sha256"), "quote snapshot projection SHA"): raise ScheduleFirstWitnessError("quote snapshot projection SHA mismatch")
    return {"schedule_before_source_server_time_attested":True,"source_before_quote_server_time_attested":True,"schedule_witness_comment_id":s["id"],"source_witness_comment_id":src["id"],"quote_witness_comment_id":q["id"],"schedule_witness_created_at_utc":s["time"].isoformat(),"source_witness_created_at_utc":src["time"].isoformat(),"earliest_quote_captured_at_utc":min(times).isoformat(),"latest_quote_captured_at_utc":max(times).isoformat(),"quote_witness_created_at_utc":q["time"].isoformat(),"target_kickoff_utc":kickoff.isoformat(),"quote_receipt_eligible_for_evaluation":False,"target_outcomes_read":False,"model_inference_performed":False,"no_bet":True}
