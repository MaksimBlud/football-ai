"""Research-only adapter that preserves the original frozen as-of manifest byte-for-byte.

StrikerAPI card semantics are not verified. The adapter replaces all four card
columns with inert placeholders before calling the unchanged original builder,
then marks the four corresponding frozen features missing so the original
candidate's stored medians handle them. Provider card values are never read.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import pandas as pd

from historical_football_signal_lab import FEATURE_SETS
from serie_a_v2_asof_feature_manifest import build_manifest
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA, load_verified_original
from serie_a_v2_strikerapi_credit_plan import verify_original_feature_window_source

UNVERIFIED_CARD_COLUMNS = ("HY", "AY", "HR", "AR")
UNVERIFIED_CARD_FEATURES = (
    "diff_yellow_5",
    "diff_yellow_10",
    "diff_red_5",
    "diff_red_10",
)
CARD_STATS_POLICY = "IGNORE_UNVERIFIED_CARD_FIELDS_AND_USE_ORIGINAL_FROZEN_MEDIANS"
SAFE_QUOTE_FIELDS = (
    "event_id",
    "league",
    "home_team",
    "away_team",
    "commence_time_utc",
    "snapshot_time_utc",
)


class StrikerApiAsOfCardAdapterError(ValueError):
    """Raised when unverified card fields cannot be safely omitted."""


def build_manifest_with_unverified_card_stats_omitted(
    history: pd.DataFrame,
    quotes: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Build original 19 features without consuming provider card values.

    The original `serie_a_v2_asof_feature_manifest.build_manifest` remains
    unchanged and strict. Placeholder zeros exist only in a private copy passed
    through its required-column validator; the four resulting card features are
    overwritten with None before the manifest is returned. The original frozen
    V2 imputer therefore supplies the stored medians downstream.
    """
    if not isinstance(history, pd.DataFrame):
        raise StrikerApiAsOfCardAdapterError("history must be a pandas DataFrame")
    if not isinstance(quotes, Sequence) or isinstance(quotes, (str, bytes)):
        raise StrikerApiAsOfCardAdapterError("quotes must be a sequence of saved quote metadata")
    if not quotes:
        raise StrikerApiAsOfCardAdapterError("at least one saved quote metadata row is required")

    # Runtime fail-closed guard: the original feature builder, original as-of
    # manifest, and both frozen runtime configs must still match their pinned
    # Git blobs before any source adapter can build a feature row.
    verify_original_feature_window_source()
    original = load_verified_original()
    names = list(original.get("features") or [])
    if (
        original.get("artifact_sha256") != FROZEN_SHA
        or names != list(FEATURE_SETS["ALL_FOOTBALL"])
        or len(names) != 19
        or not set(UNVERIFIED_CARD_FEATURES).issubset(names)
    ):
        raise StrikerApiAsOfCardAdapterError(
            "original frozen V2 candidate or 19-feature order is not verified"
        )

    safe_quotes: list[dict[str, Any]] = []
    for index, row in enumerate(quotes):
        if not isinstance(row, Mapping):
            raise StrikerApiAsOfCardAdapterError(f"quote metadata row {index} must be an object")
        missing = [field for field in SAFE_QUOTE_FIELDS if field not in row]
        if missing:
            raise StrikerApiAsOfCardAdapterError(
                f"quote metadata row {index} lacks required identity/time fields: "
                + ", ".join(missing)
            )
        # Odds, probabilities, outcomes, and settlement fields are deliberately
        # not projected into the original feature builder.
        safe_quotes.append({field: row[field] for field in SAFE_QUOTE_FIELDS})

    sanitized = history.copy(deep=True)
    for field in UNVERIFIED_CARD_COLUMNS:
        # Never inspect, parse, or use supplied provider card totals.
        sanitized[field] = 0.0

    report = build_manifest(sanitized, safe_quotes)
    if report.get("candidate_sha256") != FROZEN_SHA or report.get("feature_count") != 19:
        raise StrikerApiAsOfCardAdapterError(
            "original frozen candidate/feature contract drifted"
        )

    rows = report.get("feature_manifests")
    if not isinstance(rows, list):
        raise StrikerApiAsOfCardAdapterError("original builder did not return feature manifests")
    for row in rows:
        if not isinstance(row, dict):
            raise StrikerApiAsOfCardAdapterError("original builder returned an invalid feature row")
        features = row.get("features")
        if not isinstance(features, dict) or list(features) != names:
            raise StrikerApiAsOfCardAdapterError(
                "original builder did not preserve the exact frozen 19-feature order"
            )
        for feature in UNVERIFIED_CARD_FEATURES:
            features[feature] = None
        row["observed_frozen_feature_count"] = sum(value is not None for value in features.values())
        row["median_imputed_frozen_feature_count"] = sum(value is None for value in features.values())
        row["unverified_card_features_ignored"] = list(UNVERIFIED_CARD_FEATURES)
        row["unverified_card_stats_consumed"] = False
        if (
            row["observed_frozen_feature_count"]
            + row["median_imputed_frozen_feature_count"]
            != 19
        ):
            raise StrikerApiAsOfCardAdapterError(
                "observed/imputed frozen feature counts do not sum to 19"
            )

    report["card_stats_policy"] = CARD_STATS_POLICY
    report["unverified_card_stats_consumed"] = False
    report["card_input_placeholder_used_only_for_validation"] = True
    return report
