# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-15

This offline-only refresh follows a new official-page update. Both Football-Data policy pages displayed `Updated: 15/12/26` when reviewed at 2026-12-16T01:57:24Z. This records published wording only; it does not grant or infer permission.

## Evidence checked

- Data page: https://football-data.co.uk/data — header date `Updated: 15/12/26`; local paraphrase note `research/source_rights/evidence/football_data_data_page_20261215.md`.
- Fair-use/contact page: https://football-data.co.uk/contact.php — header date `Updated: 15/12/26`; local paraphrase note `research/source_rights/evidence/football_data_contact_fair_use_20261215.md`.
- Both notes are local paraphrases, not provider page bytes, a provider-issued licence, or proof of the upstream publication time of individual match fields.
- Data-page note SHA-256: `908303aa895efaffd7d691332627364882de0a9b94cdca6762faf2e30fa07985`.
- Fair-use note SHA-256: `873cf5b50983d3cd82f53549ad0f505b0d6903d598b672602f6d95407fde6a52`.
- The reviewed rights manifest remains fail-closed: automated source capture, frozen inference, AI training, commercial use and public-product use are denied; `authorization` remains null.

## Findings relevant to original V2

The data page describes the free CSV/Excel results, statistics and odds as intended for private individuals only and excludes commercial or data-training products using automated bots, scrapers or AI. It describes files as updated at least twice weekly and acknowledges broad upstream source categories, but does not map each Serie A fixture or each of the 19 V2 feature fields to a provider, nor provide per-field first-observed/correction timestamps.

The fair-use/contact page limits intended use to personal betting and/or academic research, accessed manually or with at most light automated downloads twice per week. It excludes commercial or AI data-training projects involving bots/scrapers and says no permission should be assumed for out-of-scope use when no response is received. A twice-weekly ceiling is not authorization for the project's daily GitHub Actions collector.

Therefore the refresh does not clear automated source capture, frozen inference, or AI training; it does not prove a source-before-quote chain for individual feature values; and it does not authorize public GitHub artifact storage.

## Operational implication

Keep source capture and inference denied. Do not run or rely on daily automated downloads from this provider. The existing main scheduled capture is not authorized by this policy evidence and must remain held by the root default-deny PR. No paid subscription/API is proposed.

## Enforcement and frozen invariants

No CSV/source download, API request, provider contact, Supabase operation, quote read, target-outcome read, feature calculation, inference, training, production `.pkl` change, model-weight/feature-contract change, schedule change, main mutation or merge occurred in this policy review.

The original `MARKET_ANCHOR_1X2_V2` candidate SHA, 19-feature order, 20×2 weights, scaler/imputer, training fingerprint/cutoff, `active_lambda=0`, `shadow_residual_lambda=1`, stability gate and prospective evaluation gate are unchanged.
