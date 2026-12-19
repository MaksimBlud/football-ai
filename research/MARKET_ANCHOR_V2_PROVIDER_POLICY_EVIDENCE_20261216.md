# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-16

This offline-only refresh follows a new update to the official Football-Data data page. The page displayed `Updated: 16/12/26` when reviewed at 2026-12-16T20:54:16Z. The separate contact/fair-use page could not be retrieved in this review; its prior local paraphrase remains pinned to the successful 2026-12-16T01:57:24Z review and page header `Updated: 15/12/26`. This records published wording only; it does not grant or infer permission.

## Evidence checked

- Data page: https://football-data.co.uk/data — header date `Updated: 16/12/26`; local paraphrase note `research/source_rights/evidence/football_data_data_page_20261216.md`.
- Contact/fair-use page: https://football-data.co.uk/contact.php — not accessible in this review; prior evidence remains `research/source_rights/evidence/football_data_contact_fair_use_20261215.md`, reviewed at 2026-12-16T01:57:24Z.
- Both notes are local paraphrases, not provider page bytes, a provider-issued licence, or proof of the upstream publication time of individual match fields.
- Data-page note SHA-256: `13efa5feff3bd4d68c0d618da2bf258a767969eafdcfe1188fa831c2b1939e14`.
- Fair-use note SHA-256: `873cf5b50983d3cd82f53549ad0f505b0d6903d598b672602f6d95407fde6a52`.
- The reviewed rights manifest remains fail-closed: automated source capture, frozen inference, AI training, commercial use and public-product use are denied; `authorization` remains null.

## Findings relevant to original V2

The data page describes the free CSV/Excel results, statistics and odds as intended for private individuals only and excludes commercial or data-training products using automated bots, scrapers or AI. It acknowledges broad upstream source categories but does not map each Serie A fixture or each of the 19 V2 feature fields to a provider, nor provide per-field first-observed/correction timestamps.

The page says the files are updated at least twice weekly. That is a publication cadence, not a per-record observation clock and not authorization for the project's daily automated collector. The separate subscription API is not used or proposed.

The fair-use/contact evidence remains unchanged from the prior review: it describes personal betting/academic research and at most light automated downloads twice weekly, excludes commercial or AI data-training projects involving bots/scrapers, and says no permission should be assumed for out-of-scope use when no response is received. Because that page could not be refreshed in this review, its prior date is stated rather than inferred to be current.

Therefore the fresh data-page update does not clear automated source capture, frozen inference, AI training, or public artifact storage. It does not prove a source-before-quote chain for individual feature values.

## Operational implication

Keep source capture and inference denied. Do not run or rely on daily automated downloads from this provider. The existing main scheduled capture remains unauthorized by this policy evidence and must remain held by the root default-deny PR. No paid subscription/API is proposed.

## Enforcement and frozen invariants

No CSV/source download, API request, or provider contact occurred in this policy review. No Supabase writes/DDL were made in the research run; the separate read-only metadata audits do not grant provider rights. No target-outcome read, feature calculation, inference, training, production `.pkl` change, model-weight/feature-contract change, schedule change, main mutation or merge occurred.

The original `MARKET_ANCHOR_1X2_V2` candidate SHA, 19-feature order, 20×2 weights, scaler/imputer, training fingerprint/cutoff, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate and prospective evaluation gate are unchanged.
