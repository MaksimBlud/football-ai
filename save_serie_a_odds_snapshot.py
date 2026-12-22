"""Serie A h2h odds snapshot collector using The Odds API EU region."""

from __future__ import annotations

from datetime import datetime, timezone
import os
from pathlib import Path

import pandas as pd

from serie_a_v2_quote_receipt import ROW_FIELDS, build_quote_receipt, write_quote_receipt

from fixture_identity import require_league
from h2h_bookmaker_snapshot import (
    build_h2h_provider_update_metadata,
    capture_h2h_bookmaker_snapshots,
)
from save_odds_snapshot import DB_COLUMNS, DB_CONFLICT_TARGET, SUPABASE_TABLE
from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG
from the_odds_service import aggregate_event_h2h, get_h2h_odds

REGION = "eu"
LEAGUE = SERIE_A_RUNTIME_CONFIG.identity.identifier
SPORT_KEY = SERIE_A_RUNTIME_CONFIG.identity.odds_sport_key
OUTPUT = Path("data/odds_snapshots/serie_a_h2h_snapshots.csv")


def _parse_utc(value: str) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def build_snapshot_rows(events, snapshot_time_utc: str) -> pd.DataFrame:
    snapshot = _parse_utc(snapshot_time_utc)
    if snapshot is None:
        raise ValueError("snapshot_time_utc must be an explicit-offset timestamp")
    rows = []
    for event in events:
        aggregated = aggregate_event_h2h(event)
        if aggregated is None:
            continue
        kickoff = _parse_utc(aggregated.get("commence_time"))
        if kickoff is None or snapshot >= kickoff:
            continue
        rows.append({
            "league": LEAGUE,
            "snapshot_time_utc": snapshot_time_utc,
            "event_id": aggregated["event_id"],
            "commence_time_utc": aggregated["commence_time"],
            "home_team": aggregated["home_team"],
            "away_team": aggregated["away_team"],
            "bookmakers_count": aggregated["bookmakers_count"],
            "home_odds": aggregated["home_odds"],
            "draw_odds": aggregated["draw_odds"],
            "away_odds": aggregated["away_odds"],
            "home_probability": aggregated["home_probability"],
            "draw_probability": aggregated["draw_probability"],
            "away_probability": aggregated["away_probability"],
        })
    return pd.DataFrame(rows, columns=DB_COLUMNS)


def merge_local_history(old_df: pd.DataFrame, new_df: pd.DataFrame) -> pd.DataFrame:
    old_df = require_league(old_df, legacy_epl=False)
    new_df = require_league(new_df, legacy_epl=False)
    for frame, name in ((old_df, "history"), (new_df, "incoming")):
        if not frame.empty and not frame["league"].eq(LEAGUE).all():
            raise ValueError(f"Serie A {name} contains foreign league rows")
    combined = pd.concat([old_df, new_df], ignore_index=True, sort=False)
    return (
        combined.drop_duplicates(
            subset=["league", "snapshot_time_utc", "event_id"], keep="last"
        )
        .sort_values(["snapshot_time_utc", "commence_time_utc", "home_team"])
        .reset_index(drop=True)
    )


def save_local_history(new_df: pd.DataFrame, *, output_path: Path = OUTPUT) -> pd.DataFrame:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    old = pd.read_csv(output_path) if output_path.exists() else pd.DataFrame(columns=DB_COLUMNS)
    combined = merge_local_history(old, new_df)
    combined.to_csv(output_path, index=False)
    return combined


def build_db_rows(frame: pd.DataFrame) -> list[dict]:
    frame = require_league(frame, legacy_epl=False)
    if not frame.empty and not frame["league"].eq(LEAGUE).all():
        raise ValueError("Supabase Serie A payload contains foreign league rows")
    missing = set(DB_COLUMNS).difference(frame.columns)
    if missing:
        raise ValueError(f"Missing DB columns: {sorted(missing)}")
    return frame[DB_COLUMNS].where(pd.notna(frame[DB_COLUMNS]), None).to_dict(orient="records")


def save_supabase(frame: pd.DataFrame, *, supabase_client=None, return_rows: bool = False) -> int | list[dict]:
    if supabase_client is None:
        from database import supabase as supabase_client
    rows = build_db_rows(frame)
    query = supabase_client.table(SUPABASE_TABLE).upsert(
        rows, on_conflict=DB_CONFLICT_TARGET
    )
    if return_rows:
        # Return only the exact safe quote projection plus the database-generated
        # persistence timestamp. The receipt never stores the prices themselves.
        query = query.select(",".join(ROW_FIELDS))
    response = query.execute()
    persisted_rows = response.data or []
    if return_rows:
        if not isinstance(persisted_rows, list):
            raise ValueError("Supabase quote upsert did not return a row representation")
        return persisted_rows
    return len(persisted_rows)


def main() -> None:
    # Refuse to call the paid provider outside the exact GitHub collector job
    # whose run identity will be committed into the immutable receipt.
    try:
        collector_run_id = int(os.environ["GITHUB_RUN_ID"])
        collector_run_attempt = int(os.environ["GITHUB_RUN_ATTEMPT"])
    except (KeyError, TypeError, ValueError) as exc:
        raise RuntimeError("immutable quote receipt requires GitHub run identity before provider access") from exc
    collector_head_sha = os.environ.get("GITHUB_SHA", "")
    if (
        collector_run_id <= 0
        or collector_run_attempt <= 0
        or len(collector_head_sha) != 40
        or any(char not in "0123456789abcdef" for char in collector_head_sha)
    ):
        raise RuntimeError("immutable quote receipt requires a valid GitHub run/attempt/commit SHA")
    if (
        os.environ.get("GITHUB_REPOSITORY") != "MaksimBlud/football-ai"
        or os.environ.get("GITHUB_REF") != "refs/heads/main"
    ):
        raise RuntimeError("paid Serie A quote capture is restricted to the exact repository main branch")

    result = get_h2h_odds(SPORT_KEY, regions=REGION)
    snapshot_time = datetime.now(timezone.utc).isoformat()
    new_df = build_snapshot_rows(result["events"], snapshot_time)
    if new_df.empty:
        raise RuntimeError("The Odds API returned no usable pre-match Serie A h2h odds")
    provider_update_metadata = build_h2h_provider_update_metadata(
        result["events"], snapshot_time_utc=snapshot_time
    )
    row_event_ids = {str(value) for value in new_df["event_id"].tolist()}
    if row_event_ids != set(provider_update_metadata):
        raise RuntimeError("provider market last_update metadata does not exactly cover pre-match quote rows")
    combined = save_local_history(new_df)
    persisted_rows = save_supabase(new_df, return_rows=True)
    if len(persisted_rows) != len(new_df):
        raise RuntimeError("Supabase did not return every persisted Serie A quote row")
    receipt = build_quote_receipt(
        persisted_rows,
        run_id=collector_run_id,
        run_attempt=collector_run_attempt,
        head_sha=collector_head_sha,
        provider_update_metadata_by_event=provider_update_metadata,
    )
    receipt_path = write_quote_receipt(receipt)
    persisted = len(persisted_rows)
    bookmaker_rows = capture_h2h_bookmaker_snapshots(
        result["events"], league=LEAGUE, snapshot_time_utc=snapshot_time
    )
    print("=" * 72)
    print("SERIE A ODDS SNAPSHOT SAVED")
    print("=" * 72)
    print("league:", LEAGUE)
    print("sport key:", SPORT_KEY)
    print("region:", REGION)
    print("snapshot rows:", len(new_df))
    print("local history rows:", len(combined))
    print("Supabase response rows:", persisted)
    print("immutable quote receipt rows:", receipt["row_count"])
    print("immutable quote receipt SHA-256:", receipt["receipt_sha256"])
    print("immutable quote receipt file:", receipt_path)
    print("bookmaker research rows:", bookmaker_rows)
    print("quota:", result["quota"])
    print("Structural V2 used:", False)
    print("production model used:", False)


if __name__ == "__main__":
    main()