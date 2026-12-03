"""Read-only as-of Serie A V2 feature manifest from the EXISTING Football-Data source.

Reuses the exact historical 19-feature definitions; no re-fitting, paid requests
or database writes. Date-only historical fixtures mean the manifest is DIAGNOSTIC,
not independent evidence for admission to frozen prospective V2.
"""
from __future__ import annotations

from collections import defaultdict, deque
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import math
import numbers
import re
from pathlib import Path
from typing import Any

import pandas as pd

from historical_football_signal_lab import TeamMatch, _snapshot, FEATURE_SETS
from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG
from serie_a_v2_frozen_shadow_preview import load_verified_original, parse_utc

STATS = ("HC", "AC", "HY", "AY", "HR", "AR")
HISTORICAL_COUNT_FIELDS = ("FTHG", "FTAG", *STATS)
REQUIRED = frozenset(("Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR", *STATS))
FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA = "401b3a0893371bfa4a488ec92a4a54af2678c8f7"

# Only the restored original Serie A V2 feature source. Bookmaker fixture
# labels are not training team IDs: all 10 verified historical I1 seasons call
# this club "Atalanta", whereas the saved 2026 bookmaker fixtures use
# "Atalanta BC". Keep this adapter local to V2; other league/product models
# and the frozen candidate's feature order/weights remain untouched.
V2_HISTORICAL_TEAM_ALIASES = {"Atalanta BC": "Atalanta"}


def _git_blob_sha1(path: Path) -> str:
    payload = path.read_bytes()
    return hashlib.sha1(f"blob {len(payload)}\0".encode("ascii") + payload).hexdigest()


def _verify_original_feature_builder(path: Path | None = None) -> str:
    source = path or Path(__file__).resolve().parent / "historical_football_signal_lab.py"
    actual = _git_blob_sha1(source)
    if actual != FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA:
        raise ValueError(
            "original V2 feature builder source drift: "
            f"{actual} != {FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA}"
        )
    return actual


def _parse_historical_date_only(value: Any) -> datetime:
    """Parse only Football-Data's date-only DD/MM/YY or DD/MM/YYYY field."""
    if not isinstance(value, str):
        raise ValueError(
            "historical source date must be date-only DD/MM/YY or DD/MM/YYYY"
        )
    raw = value.strip()
    # datetime.strptime accepts non-zero-padded day/month tokens such as
    # 1/2/2026. Football-Data's date-only contract is fixed-width ASCII
    # DD/MM/YY or DD/MM/YYYY; reject schema drift before calendar parsing.
    if re.fullmatch(
        r"(?:0[1-9]|[12][0-9]|3[01])/(?:0[1-9]|1[0-2])/(?:[0-9]{2}|[0-9]{4})",
        raw,
    ) is None:
        raise ValueError(
            "historical source date must be date-only DD/MM/YY or DD/MM/YYYY"
        )
    for date_format in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(raw, date_format)
        except ValueError:
            continue
    raise ValueError(
        "historical source date must be date-only DD/MM/YY or DD/MM/YYYY"
    )


def _parse_nonnegative_int64_count(value: Any) -> int | None:
    """Parse a source count exactly, without pandas float coercion or precision loss."""
    if isinstance(value, bool):
        return None
    # A float at/above 2**53 cannot prove which raw integer token produced it.
    # Archived CSV counts are loaded as strings below; direct float callers fail closed.
    if isinstance(value, numbers.Real) and not isinstance(value, numbers.Integral):
        if not isinstance(value, float) or not math.isfinite(value) or abs(value) >= 2**53:
            return None
    raw = str(value).strip()
    # Football-Data count cells are ASCII base-10 integer tokens. Decimal also
    # accepts underscores, exponents and Unicode digits; those are not source
    # CSV count spellings and must not be silently normalized.
    if re.fullmatch(r"[0-9]+(?:\.0+)?", raw) is None:
        return None
    try:
        number = Decimal(raw)
    except (InvalidOperation, TypeError, ValueError):
        return None
    if not number.is_finite() or number != number.to_integral_value():
        return None
    if number < 0 or number > Decimal(2**63 - 1):
        return None
    return int(number)


def _canonical(team: str) -> str:
    if not isinstance(team, str) or not team.strip():
        raise ValueError("empty team identity")
    value = team.strip()
    known = SERIE_A_RUNTIME_CONFIG.aliases.get(value, value)
    return V2_HISTORICAL_TEAM_ALIASES.get(known, known)


def _validate_history(history: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED - set(history.columns)
    if missing:
        raise ValueError("historical source lacks required football stats: " + ", ".join(sorted(missing)))
    frame = history.copy()
    parsed_dates = [
        _parse_historical_date_only(value) for value in frame["Date"].tolist()
    ]
    frame["_match_date"] = pd.Series(
        parsed_dates, index=frame.index, dtype="datetime64[ns]"
    )
    if frame["_match_date"].dt.tz is not None:
        raise ValueError("expected date-only historical source")
    if frame["FTR"].isna().any() or not frame["FTR"].isin(("H", "D", "A")).all():
        raise ValueError("invalid/missing historical result")
    for field in ("FTHG", "FTAG", *STATS):
        parsed = frame[field].map(_parse_nonnegative_int64_count)
        if parsed.isna().any():
            raise ValueError(
                "missing history stat or invalid count: "
                + field
                + "; expected a finite nonnegative integer count"
            )
        frame[field] = parsed.astype("int64")
    expected_result = pd.Series("D", index=frame.index, dtype="object")
    expected_result.loc[frame["FTHG"] > frame["FTAG"]] = "H"
    expected_result.loc[frame["FTHG"] < frame["FTAG"]] = "A"
    if not expected_result.eq(frame["FTR"]).all():
        raise ValueError("historical full-time result does not match goals")
    frame["_home"] = frame["HomeTeam"].map(_canonical)
    frame["_away"] = frame["AwayTeam"].map(_canonical)
    if (frame["_home"] == frame["_away"]).any() or frame.duplicated(["_match_date", "_home", "_away"]).any():
        raise ValueError("historical fixture identity collision")
    # Date-only historical rows have no reliable intra-day kickoff ordering.
    # A canonical team may therefore appear in at most one fixture per date.
    appearances = pd.concat(
        [
            frame[["_match_date", "_home"]].rename(columns={"_home": "_team"}),
            frame[["_match_date", "_away"]].rename(columns={"_away": "_team"}),
        ],
        ignore_index=True,
    )
    if appearances.duplicated(["_match_date", "_team"]).any():
        raise ValueError("historical team appears in multiple fixtures on same date")
    return frame.sort_values(["_match_date", "_home", "_away"], kind="stable")


def _stats_asof(frame: pd.DataFrame, *, before_day: datetime) -> dict[str, deque]:
    """Strictly exclude ALL same-UTC-calendar-day matches: historic data have no reliable kickoff clock."""
    histories: dict[str, deque] = defaultdict(lambda: deque(maxlen=30))
    usable = frame.loc[frame["_match_date"] < pd.Timestamp(before_day.date())]
    for _, match in usable.iterrows():
        row = match.to_dict()
        home, away = row["_home"], row["_away"]
        hg, ag = float(row["FTHG"]), float(row["FTAG"])
        hp, ap = (3.0, 0.0) if hg > ag else ((0.0, 3.0) if hg < ag else (1.0, 1.0))
        histories[home].append(TeamMatch(hp, hg, ag, float(row["HC"]), float(row["AC"]),
                                         float(row["HY"]), float(row["HR"]), True))
        histories[away].append(TeamMatch(ap, ag, hg, float(row["AC"]), float(row["HC"]),
                                         float(row["AY"]), float(row["AR"]), False))
    return histories


def build_manifest(history: pd.DataFrame, quotes: list[dict]) -> dict:
    _verify_original_feature_builder()
    original = load_verified_original()
    names = list(original["features"])
    if names != list(FEATURE_SETS["ALL_FOOTBALL"]):
        raise ValueError("original V2 feature order drift")
    frame = _validate_history(history)
    selected: dict[str, tuple[datetime, dict]] = {}
    for row in quotes:
        if row.get("league") != "SERIE_A":
            raise ValueError("quotes must be Serie A only")
        event_id = str(row.get("event_id") or "").strip()
        if not event_id:
            raise ValueError("missing event id")
        home, away = _canonical(row["home_team"]), _canonical(row["away_team"])
        if home == away:
            raise ValueError("same home and away team")
        kickoff = parse_utc(row["commence_time_utc"])
        quote_time = parse_utc(row["snapshot_time_utc"])
        if quote_time >= kickoff:
            raise ValueError("quote is at/after kickoff")
        identity = (row["home_team"], row["away_team"], kickoff)
        prior = selected.get(event_id)
        if prior and prior[1]["_identity"] != identity:
            raise ValueError("event id maps to conflicting fixtures")
        selected_row = {**row, "_identity": identity}
        if not prior or prior[0] < quote_time:
            selected[event_id] = (quote_time, selected_row)
        elif prior[0] == quote_time:
            raise ValueError("duplicate quote observation")
    manifests = []
    for event_id, (quote_time, row) in sorted(selected.items()):
        cutoff = datetime.combine(quote_time.date(), datetime.min.time(), tzinfo=timezone.utc)
        histories = _stats_asof(frame, before_day=quote_time)
        home = _canonical(row["home_team"])
        away = _canonical(row["away_team"])
        # Exposure is descriptive, not a new trained feature/selection gate.
        # The old-season source may be many months stale; preserve the exact
        # number of historical matches and last *date-only* sample for audit.
        usable = frame.loc[frame["_match_date"] < pd.Timestamp(quote_time.date())]
        history_coverage = {}
        for role, team, venue in (("home", home, True), ("away", away, False)):
            team_rows = usable.loc[
                (usable["_home"] == team) | (usable["_away"] == team),
                "_match_date",
            ]
            prior_history = histories[team]
            history_coverage[role] = {
                "historical_team": team,
                "prior_matches_in_frozen_30_match_window": len(prior_history),
                "prior_matches_at_fixture_venue_in_window": sum(
                    m.venue_home is venue for m in prior_history
                ),
                "last_historical_match_date": (
                    team_rows.max().date().isoformat() if not team_rows.empty else None
                ),
                "days_since_last_historical_match": (
                    (quote_time.date() - team_rows.max().date()).days
                    if not team_rows.empty else None
                ),
                "source_contains_no_2026_27_results": bool(
                    not (usable["_match_date"] >= pd.Timestamp("2026-07-01")).any()
                ),
            }
        sides = {}
        sides.update(_snapshot(histories[home], "home"))
        sides.update(_snapshot(histories[away], "away"))
        values = {}
        for field in names:
            suffix = field.removeprefix("diff_")
            h, a = sides["home_" + suffix], sides["away_" + suffix]
            values[field] = None if pd.isna(h) or pd.isna(a) else float(h - a)
        manifests.append({
            "event_id": event_id,
            "home_team": row["home_team"],
            "away_team": row["away_team"],
            "commence_time_utc": parse_utc(row["commence_time_utc"]).isoformat(),
            "feature_history_cutoff_utc": cutoff.isoformat(),
            "features": values,
            # Not used by the original 19-feature candidate; diagnostic only.
            "history_coverage": history_coverage,
            "observed_frozen_feature_count": sum(v is not None for v in values.values()),
            "median_imputed_frozen_feature_count": sum(v is None for v in values.values()),
        })
    return {
        "schema_version": "SERIE_A_V2_DATE_ONLY_DIAGNOSTIC_FEATURES_V1",
        "candidate_sha256": original["artifact_sha256"],
        "feature_count": len(names),
        "historical_match_rows": len(frame),
        "feature_manifests": manifests,
        "independently_attested_information_time": False,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "paid_provider_requests": 0,
        "database_writes": 0,
    }


def main() -> None:
    """Retired file CLI: original V2 inputs must enter through source-first orchestration."""
    raise RuntimeError(
        "standalone as-of feature-manifest CLI is retired; use the authenticated "
        "original-forward source-first pipeline"
    )

if __name__ == "__main__":
    main()
