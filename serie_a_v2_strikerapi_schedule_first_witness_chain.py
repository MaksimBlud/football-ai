"""Offline verifier for schedule < source < quote < kickoff V2 witnesses.

Consumes already owner-authenticated GitHub-comment witnesses. No provider,
GitHub, Supabase, model, inference, or outcome access occurs in this module.
"""
from __future__ import annotations
import hashlib, json, re
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

SCHEDULE_SCHEMA = "MARKET_ANCHOR_V2_SCHEDULE_FIRST_SCHEDULE_WITNESS_V1"
SOURCE_SCHEMA = "MARKET_ANCHOR_V2_SCHEDULE_FIRST_SOURCE_WITNESS_V1"
QUOTE_SCHEMA = "MARKET_ANCHOR_V2_SCHEDULE_FIRST_QUOTE_WITNESS_V1"
SHA = re.compile(r"^[0-9a-f]{64}$")
TARGET_FIELDS = {"game_id", "home_team_id", "away_team_id", "kickoff_utc"}
SCHEDULE_FIELDS = {"schema_version", "kind", "repository", "issue_number", "request_sha256", "response_sha256", "target_fixture", "target_outcomes_read", "no_bet", "evaluation_eligible"}
SOURCE_FIELDS = {"schema_version", "kind", "repository", "issue_number", "bundle_manifest_sha256", "source_archive_sha256", "schedule_witness_comment_id", "schedule_witness_payload_sha256", "target_fixture", "target_outcomes_read", "no_bet", "evaluation_eligible"}
QUOTE_FIELDS = {"schema_version", "kind", "repository", "issue_number", "quote_bundle_manifest_sha256", "quote_archive_sha256", "quote_snapshot_projection_sha256", "source_archive_sha256", "schedule_witness_comment_id", "schedule_witness_payload_sha256", "source_witness_comment_id", "source_witness_payload_sha256", "target_fixture", "target_outcomes_read", "no_bet", "evaluation_eligible"}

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


def verify_schedule_first_chain(schedule_witness: Mapping[str, Any], source_witness: Mapping[str, Any], quote_witness: Mapping[str, Any], quote_snapshots: Sequence[Mapping[str, Any]], *, schedule_request_bytes: bytes, schedule_response_bytes: bytes, source_archive_bytes: bytes, source_manifest_bytes: bytes, quote_archive_bytes: bytes, quote_manifest_bytes: bytes, kickoff_utc: str) -> dict[str, Any]:
    """Verify exact raw bytes, manifests, witness references and server order; never grants evaluation."""
    s = _witness(schedule_witness, SCHEDULE_SCHEMA, "SCHEDULE_RESPONSE", SCHEDULE_FIELDS, "schedule")
    src = _witness(source_witness, SOURCE_SCHEMA, "SOURCE_BUNDLE", SOURCE_FIELDS, "source")
    q = _witness(quote_witness, QUOTE_SCHEMA, "QUOTE_BUNDLE", QUOTE_FIELDS, "quote")
    sp, xp, qp = s["payload"], src["payload"], q["payload"]
    repo, issue = sp.get("repository"), sp.get("issue_number")
    if not isinstance(repo, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) or type(issue) is not int or issue <= 0: raise ScheduleFirstWitnessError("schedule repository/issue is invalid")
    if any(p.get("repository") != repo or p.get("issue_number") != issue for p in (xp, qp)): raise ScheduleFirstWitnessError("witnesses belong to different repositories or issues")
    if not isinstance(schedule_request_bytes, bytes) or hashlib.sha256(schedule_request_bytes).hexdigest() != _sha(sp.get("request_sha256"), "request SHA"): raise ScheduleFirstWitnessError("exact schedule request bytes SHA mismatch")
    if not isinstance(schedule_response_bytes, bytes) or hashlib.sha256(schedule_response_bytes).hexdigest() != _sha(sp.get("response_sha256"), "response SHA"): raise ScheduleFirstWitnessError("exact schedule response bytes SHA mismatch")
    source_manifest = _manifest_bytes(source_manifest_bytes, xp.get("bundle_manifest_sha256"), "source manifest")
    quote_manifest = _manifest_bytes(quote_manifest_bytes, qp.get("quote_bundle_manifest_sha256"), "quote manifest")
    source_archive = _sha(xp.get("source_archive_sha256"), "source archive SHA")
    if not isinstance(source_archive_bytes, bytes) or hashlib.sha256(source_archive_bytes).hexdigest() != source_archive: raise ScheduleFirstWitnessError("exact source archive bytes SHA mismatch")
    quote_archive = _sha(qp.get("quote_archive_sha256"), "quote archive SHA")
    if not isinstance(quote_archive_bytes, bytes) or hashlib.sha256(quote_archive_bytes).hexdigest() != quote_archive: raise ScheduleFirstWitnessError("exact quote archive bytes SHA mismatch")
    source_required = {"source_archive_sha256": source_archive, "schedule_witness_comment_id": s["id"], "schedule_witness_payload_sha256": s["sha"], "target_outcomes_read": False, "no_bet": True, "evaluation_eligible": False}
    quote_required = {"source_archive_sha256": source_archive, "quote_archive_sha256": quote_archive, "quote_snapshot_projection_sha256": _sha(qp.get("quote_snapshot_projection_sha256"), "quote snapshot projection SHA"), "schedule_witness_comment_id": s["id"], "schedule_witness_payload_sha256": s["sha"], "source_witness_comment_id": src["id"], "source_witness_payload_sha256": src["sha"], "target_outcomes_read": False, "no_bet": True, "evaluation_eligible": False}
    if any(source_manifest.get(k) != v for k, v in source_required.items()) or _target(source_manifest.get("target_fixture")) != _target(sp.get("target_fixture")): raise ScheduleFirstWitnessError("source manifest bytes do not bind the exact schedule witness and frozen target")
    if any(quote_manifest.get(k) != v for k, v in quote_required.items()) or _target(quote_manifest.get("target_fixture")) != _target(sp.get("target_fixture")): raise ScheduleFirstWitnessError("quote manifest bytes do not bind the exact schedule/source witnesses and frozen target")
    if _sha(qp.get("source_archive_sha256"), "quote source archive SHA") != source_archive: raise ScheduleFirstWitnessError("quote references a different source archive")
    if (xp.get("schedule_witness_comment_id"), xp.get("schedule_witness_payload_sha256")) != (s["id"], s["sha"]): raise ScheduleFirstWitnessError("source does not reference exact schedule witness")
    if (qp.get("schedule_witness_comment_id"), qp.get("schedule_witness_payload_sha256")) != (s["id"], s["sha"]): raise ScheduleFirstWitnessError("quote does not reference exact schedule witness")
    if (qp.get("source_witness_comment_id"), qp.get("source_witness_payload_sha256")) != (src["id"], src["sha"]): raise ScheduleFirstWitnessError("quote does not reference exact source witness")
    target = _target(sp.get("target_fixture"))
    if target != _target(xp.get("target_fixture")) or target != _target(qp.get("target_fixture")): raise ScheduleFirstWitnessError("schedule/source/quote fixture identities differ")
    kickoff = _utc(kickoff_utc, "requested kickoff")
    if kickoff != _utc(target["kickoff_utc"], "witnessed kickoff"): raise ScheduleFirstWitnessError("requested kickoff differs from witnessed fixture")
    if not s["time"] < src["time"] < q["time"] < kickoff: raise ScheduleFirstWitnessError("server order must be strictly schedule < source < quote < kickoff")
    if not isinstance(quote_snapshots, Sequence) or isinstance(quote_snapshots, (str, bytes)) or not quote_snapshots: raise ScheduleFirstWitnessError("at least one quote snapshot is required")
    times=[]; projection=[]
    for i, row in enumerate(quote_snapshots):
        if not isinstance(row, Mapping): raise ScheduleFirstWitnessError(f"quote snapshot {i} is malformed")
        if _target(row.get("target_fixture")) != target: raise ScheduleFirstWitnessError("quote snapshot target fixture differs from witnessed fixture")
        t=_utc(row.get("captured_at_utc"), f"quote snapshot {i} capture time")
        if not src["time"] < t <= q["time"] or t >= kickoff: raise ScheduleFirstWitnessError("quote capture is outside source-witnessed pre-kickoff window")
        times.append(t); projection.append({"target_fixture":target,"captured_at_utc":t.isoformat()})
    if hashlib.sha256(_canonical(projection)).hexdigest() != _sha(qp.get("quote_snapshot_projection_sha256"), "quote snapshot projection SHA"): raise ScheduleFirstWitnessError("quote snapshot projection SHA mismatch")
    return {"schedule_before_source_server_time_attested":True,"source_before_quote_server_time_attested":True,"schedule_witness_comment_id":s["id"],"source_witness_comment_id":src["id"],"quote_witness_comment_id":q["id"],"schedule_witness_created_at_utc":s["time"].isoformat(),"source_witness_created_at_utc":src["time"].isoformat(),"earliest_quote_captured_at_utc":min(times).isoformat(),"latest_quote_captured_at_utc":max(times).isoformat(),"quote_witness_created_at_utc":q["time"].isoformat(),"target_kickoff_utc":kickoff.isoformat(),"quote_receipt_eligible_for_evaluation":False,"target_outcomes_read":False,"model_inference_performed":False,"no_bet":True}
