"""Private capability-gated orchestration helpers for original V2 evaluation.

The reviewed live bridge is the only supported caller. It must first verify the
actual forward artifacts, source archives, parent runs and SHA chronology. The
module-internal capability below guards against accidental direct imports; it
is not a cryptographic boundary against arbitrary code in this Python process.
"""
from __future__ import annotations

import os
from copy import deepcopy
from datetime import datetime, timezone
from types import MappingProxyType
from typing import Any, Callable, Iterable, Mapping

from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG
import market_anchor_1x2_v2_prospective_evaluator as evaluator

from market_anchor_v2_artifact_privacy import require_private_repository_for_source_artifacts
from market_anchor_v2_source_rights import require_personal_research_inference_scope


CANONICAL_REPOSITORY = "MaksimBlud/football-ai"
CANONICAL_REF = "refs/heads/main"

_LIVE_RUNNER_INTERNAL_AUTHORITY = object()


def _require_live_runner_internal_authority(authority: Any) -> None:
    """Reject direct use outside the reviewed source-verifying bridge."""
    if authority is not _LIVE_RUNNER_INTERNAL_AUTHORITY:
        raise PermissionError(
            "prospective runner helper is internal to the verified source bridge"
        )


def _require_live_evaluation_access() -> None:
    """Fail closed before any Supabase identity or outcome read."""
    if os.environ.get("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED") != "true":
        raise PermissionError("original V2 prospective live evaluation is default-denied")
    if (
        os.environ.get("GITHUB_REPOSITORY") != CANONICAL_REPOSITORY
        or os.environ.get("GITHUB_REF") != CANONICAL_REF
    ):
        raise PermissionError("original V2 prospective live evaluation is allowed only in the canonical repository on main")
    require_personal_research_inference_scope()
    require_private_repository_for_source_artifacts(
        os.environ.get("GITHUB_REPOSITORY", ""),
        os.environ.get("GITHUB_TOKEN", ""),
    )


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


_SOURCE_PREFLIGHT_PROOF_SCHEMA = "MARKET_ANCHOR_V2_SOURCE_PREFLIGHT_PROOF_V1"


def _required_source_archive_hashes(
    forecast_rows: Iterable[Mapping[str, Any]],
) -> tuple[tuple[Mapping[str, Any], ...], Mapping[int, str]]:
    """Freeze forecast rows and derive the exact source-artifact requirements."""
    rows = tuple(forecast_rows)
    required: dict[int, str] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("forecast rows must be mappings before source preflight")
        artifact_id = row.get("source_artifact_id")
        digest = row.get("source_archive_sha256")
        if type(artifact_id) is not int or artifact_id <= 0:
            raise ValueError("forecast row source_artifact_id must be a positive integer")
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(character not in "0123456789abcdef" for character in digest)
        ):
            raise ValueError("forecast row source_archive_sha256 must be lowercase SHA-256")
        previous = required.get(artifact_id)
        if previous is not None and previous != digest:
            raise ValueError("one source artifact ID has conflicting forecast SHA-256 values")
        required[artifact_id] = digest
    return rows, MappingProxyType(dict(sorted(required.items())))


def _validate_source_preflight_proof(
    proof: Any,
    completed_identities: frozenset[tuple[str, str, str]],
    attestation: Mapping[str, Any],
    required_archives: Mapping[int, str],
) -> None:
    """Reject omitted/no-op source checks and bind their proof to this gate snapshot."""
    if not isinstance(proof, Mapping) or set(proof) != {
        "schema_version",
        "completed_fixture_identity_sha256",
        "verified_source_archive_sha256",
    }:
        raise ValueError("source preflight proof is missing or has unknown fields")
    if proof.get("schema_version") != _SOURCE_PREFLIGHT_PROOF_SCHEMA:
        raise ValueError("source preflight proof schema is not the frozen V2 contract")
    expected_identity_sha = attestation.get("completed_fixture_identity_sha256")
    if (
        not isinstance(expected_identity_sha, str)
        or proof.get("completed_fixture_identity_sha256") != expected_identity_sha
        or not completed_identities
    ):
        raise ValueError("source preflight proof is not bound to the current identity-only gate")
    verified = proof.get("verified_source_archive_sha256")
    if not isinstance(verified, Mapping):
        raise ValueError("source preflight proof has no verified source archive map")
    normalized: dict[int, str] = {}
    for artifact_id, digest in verified.items():
        if type(artifact_id) is not int or artifact_id <= 0:
            raise ValueError("source preflight proof contains a malformed artifact ID")
        if (
            not isinstance(digest, str)
            or len(digest) != 64
            or any(character not in "0123456789abcdef" for character in digest)
        ):
            raise ValueError("source preflight proof contains a malformed SHA-256")
        normalized[artifact_id] = digest
    for artifact_id, expected_digest in required_archives.items():
        if normalized.get(artifact_id) != expected_digest:
            raise ValueError("source preflight did not verify every forecast-referenced source archive")

from market_anchor_1x2_v2_completed_fixture_gate import read_completed_fixture_gate
from market_anchor_1x2_v2_prospective_evaluator import (
    _validate_completed_fixture_gate_attestation,
    evaluate_after_gate,
    evaluate_market_only_after_gate,
)


def _evaluate_live_prospective_cohort_unchecked(
    client: Any,
    forecast_rows: Iterable[Mapping[str, Any]],
    outcome_loader: Callable[[frozenset[tuple[str, str, str]]], Mapping[tuple[str, str, str], str]],
    *,
    _authorization: Any,
    preflight: Callable[[frozenset[tuple[str, str, str]], Mapping[str, Any], Mapping[int, str]], Mapping[str, Any]],
) -> dict[str, Any]:
    """Evaluate only after an explicit source-provenance preflight and frozen gate.

    The caller cannot supply completed identities, gate attestation, cutoff, or
    preloaded outcomes. The required preflight receives only the identity-only
    metadata snapshot and must verify the source archive/parent SHA chronology
    before the evaluator is allowed to invoke the lazy outcome loader.
    """
    _require_live_runner_internal_authority(_authorization)
    _require_live_evaluation_access()
    if not callable(outcome_loader):
        raise ValueError("outcome_loader must be a lazy callable, not preloaded outcomes")
    if not callable(preflight):
        raise ValueError("source preflight is required and must be callable")
    rows, required_archives = _required_source_archive_hashes(forecast_rows)

    completed_identities, attestation = read_completed_fixture_gate(client)
    frozen_identities = frozenset(completed_identities)
    _validate_completed_fixture_gate_attestation(attestation, frozen_identities)
    detached_attestation = MappingProxyType(deepcopy(dict(attestation)))
    proof = preflight(frozen_identities, detached_attestation, required_archives)
    _validate_source_preflight_proof(proof, frozen_identities, detached_attestation, required_archives)

    return evaluate_after_gate(
        rows,
        frozen_identities,
        outcome_loader,
        completed_fixture_gate_attestation=attestation,
    )

def _evaluate_live_market_only_prospective_cohort_unchecked(
    client: Any,
    forecast_rows: Iterable[Mapping[str, Any]],
    outcome_loader: Callable[[frozenset[tuple[str, str, str]]], Mapping[tuple[str, str, str], str]],
    *,
    _authorization: Any,
    preflight: Callable[[frozenset[tuple[str, str, str]], Mapping[str, Any], Mapping[int, str]], Mapping[str, Any]],
) -> dict[str, Any]:
    """Internal orchestration requiring source-provenance preflight."""
    _require_live_runner_internal_authority(_authorization)
    _require_live_evaluation_access()
    if not callable(outcome_loader):
        raise ValueError("outcome_loader must be a lazy callable, not preloaded outcomes")
    if not callable(preflight):
        raise ValueError("source preflight is required and must be callable")
    rows, required_archives = _required_source_archive_hashes(forecast_rows)

    completed_identities, attestation = read_completed_fixture_gate(client)
    frozen_identities = frozenset(completed_identities)
    _validate_completed_fixture_gate_attestation(attestation, frozen_identities)

    detached_attestation = MappingProxyType(deepcopy(dict(attestation)))
    proof = preflight(frozen_identities, detached_attestation, required_archives)
    _validate_source_preflight_proof(proof, frozen_identities, detached_attestation, required_archives)

    return evaluate_market_only_after_gate(
        rows,
        frozen_identities,
        outcome_loader,
        completed_fixture_gate_attestation=attestation,
    )

# No public market-only cohort wrapper is exposed. The reviewed source bridge
# must use the capability-gated Supabase helper below after artifact verification.

# These aliases are the exact Serie A identity normalization used by the
# original V2 current-form source and the frozen prospective evaluator.
V2_ONLY_TEAM_ALIASES = {"Atalanta BC": "Atalanta"}


def _canonical_team(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("completed outcome team identity must be a non-empty string")
    value = value.strip()
    if any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in value):
        raise ValueError("completed outcome team identity contains control characters")
    configured = SERIE_A_RUNTIME_CONFIG.aliases.get(value, value)
    canonical = V2_ONLY_TEAM_ALIASES.get(configured, configured)
    if any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in canonical):
        raise ValueError("completed outcome team identity contains control characters")
    return canonical


def _raw_team_aliases(canonical: str) -> list[str]:
    """Return only raw labels that normalize to one requested canonical team."""
    aliases = {canonical}
    for raw in SERIE_A_RUNTIME_CONFIG.aliases:
        if _canonical_team(raw) == canonical:
            aliases.add(raw)
    for raw in V2_ONLY_TEAM_ALIASES:
        if _canonical_team(raw) == canonical:
            aliases.add(raw)
    return sorted(aliases)


def _forecast_kickoff_lookup(
    forecast_rows: Iterable[Mapping[str, Any]],
) -> tuple[tuple[Mapping[str, Any], ...], dict[tuple[str, str, str], str]]:
    """Bind exact fixture identities to their frozen forecast kickoff timestamps."""
    rows = tuple(forecast_rows)
    kickoff_by_identity: dict[tuple[str, str, str], str] = {}
    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("forecast rows must be mappings before outcome provenance can be checked")
        identity = evaluator._identity(
            (row.get("match_date"), row.get("home_team"), row.get("away_team")),
            label="forecast identity",
        )
        kickoff = evaluator._utc(row.get("kickoff_utc"), "kickoff_utc")
        if kickoff.date().isoformat() != identity[0]:
            raise ValueError("forecast kickoff UTC date does not match canonical fixture match_date")
        kickoff_text = kickoff.isoformat().replace("+00:00", "Z")
        previous = kickoff_by_identity.get(identity)
        if previous is not None and previous != kickoff_text:
            raise ValueError("duplicate forecasts for one fixture disagree on kickoff_utc")
        kickoff_by_identity[identity] = kickoff_text
    return rows, kickoff_by_identity


def _evaluate_live_market_only_from_supabase_unchecked(
    client: Any,
    forecast_rows: Iterable[Mapping[str, Any]],
    *,
    _authorization: Any,
    preflight: Callable[[frozenset[tuple[str, str, str]], Mapping[str, Any], Mapping[int, str]], Mapping[str, Any]],
    on_outcome_read: Callable[[], None] | None = None,
) -> dict[str, Any]:
    """Read exact outcomes only through the private, capability-gated 30-event path.

    The exact Supabase result reader is a local closure, not a module-level
    callable. The reviewed source bridge invokes this helper only after it has
    verified the actual forward/source artifacts. The capability prevents
    accidental direct use; it is not cryptographic against arbitrary code in
    this process. The observation clock is sampled internally after the gate.
    """
    _require_live_runner_internal_authority(_authorization)
    if not callable(preflight):
        raise ValueError("source preflight is required and must be callable")
    if on_outcome_read is not None and not callable(on_outcome_read):
        raise ValueError("on_outcome_read must be a callable")

    rows, kickoff_by_identity = _forecast_kickoff_lookup(forecast_rows)

    def load_exact_completed_outcomes(
        identities: frozenset[tuple[str, str, str]],
    ) -> dict[tuple[str, str, str], str]:
        from datetime import date

        if not isinstance(identities, frozenset) or not identities:
            raise ValueError("outcome loader requires a non-empty frozen set of exact fixture identities")
        if not isinstance(kickoff_by_identity, Mapping):
            raise ValueError("outcome loader requires forecast-bound kickoff timestamps")
        observed_at = _now_utc()
        if (
            not isinstance(observed_at, datetime)
            or observed_at.tzinfo is None
            or observed_at.utcoffset() is None
        ):
            raise ValueError("evaluation observation clock must have a real UTC offset")
        observed_at = observed_at.astimezone(timezone.utc)

        outcomes: dict[tuple[str, str, str], str] = {}
        outcome_query_returned = False
        selected_columns = "match_date,home_team,away_team,result,persisted_at_utc"
        for identity in sorted(identities):
            if not isinstance(identity, tuple) or len(identity) != 3:
                raise ValueError("outcome loader received a malformed fixture identity")
            match_date, home, away = identity
            try:
                parsed_date = date.fromisoformat(match_date)
            except (TypeError, ValueError) as exc:
                raise ValueError("outcome loader fixture date must be canonical ISO form") from exc
            if parsed_date.isoformat() != match_date:
                raise ValueError("outcome loader fixture date must be canonical ISO form")
            canonical_home = _canonical_team(home)
            canonical_away = _canonical_team(away)
            if canonical_home != home or canonical_away != away or home == away:
                raise ValueError("outcome loader identities must already be canonical V2 fixture keys")
            kickoff_value = kickoff_by_identity.get(identity)
            if kickoff_value is None:
                raise ValueError("gated fixture has no matching frozen forecast kickoff timestamp")
            kickoff = evaluator._utc(kickoff_value, "kickoff_utc")
            if kickoff.date().isoformat() != match_date:
                raise ValueError("forecast kickoff UTC date does not match gated fixture identity")

            response = (
                client.table("league_finished_results")
                .select(selected_columns)
                .eq("league", SERIE_A_RUNTIME_CONFIG.identity.identifier)
                .eq("season", SERIE_A_RUNTIME_CONFIG.finished_results_source.season)
                .eq("match_date", match_date)
                .in_("home_team", _raw_team_aliases(home))
                .in_("away_team", _raw_team_aliases(away))
                .execute()
            )
            # Report an outcome read only after the first exact result query returns.
            # Pre-query validation errors and query transport failures must stay false.
            if not outcome_query_returned:
                outcome_query_returned = True
                if on_outcome_read is not None:
                    on_outcome_read()
            result_rows = getattr(response, "data", None)
            if not isinstance(result_rows, list) or not result_rows:
                raise ValueError(f"no completed outcome row found for gated fixture {identity!r}")
            labels: set[str] = set()
            for row in result_rows:
                if not isinstance(row, Mapping) or set(row) != {
                    "match_date", "home_team", "away_team", "result", "persisted_at_utc"
                }:
                    raise ValueError("outcome query returned fields outside the exact identity+result allowlist")
                raw_date = row["match_date"]
                if isinstance(raw_date, date):
                    raw_date = raw_date.isoformat()
                if raw_date != match_date:
                    raise ValueError("outcome query returned a different fixture date")
                raw_home = _canonical_team(row["home_team"])
                raw_away = _canonical_team(row["away_team"])
                if (raw_date, raw_home, raw_away) != identity:
                    raise ValueError("outcome query returned a different canonical fixture identity")
                persisted_at = evaluator._utc(row["persisted_at_utc"], "persisted_at_utc")
                if persisted_at <= kickoff:
                    raise ValueError("outcome persisted_at_utc must be strictly after kickoff_utc")
                if persisted_at > observed_at:
                    raise ValueError("outcome persisted_at_utc cannot be later than evaluation observation time")
                label = row["result"]
                if not isinstance(label, str) or label not in {"H", "D", "A"}:
                    raise ValueError("outcome query returned a malformed H/D/A result label")
                labels.add(label)
            if len(labels) != 1:
                raise ValueError("duplicate raw aliases disagree on the completed fixture result")
            outcomes[identity] = next(iter(labels))
        return outcomes

    return _evaluate_live_market_only_prospective_cohort_unchecked(
        client,
        rows,
        load_exact_completed_outcomes,
        _authorization=_authorization,
        preflight=preflight,
    )
