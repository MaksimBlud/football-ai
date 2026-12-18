# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-18

This offline-only refresh rechecked the official Football-Data contact/fair-use page, which displayed `Updated: 16/12/26` on 2026-12-18. The official data page had separately displayed the same update date when reviewed on 2026-12-16. These are local paraphrases of published wording, not provider page bytes or a provider-issued licence.

## Evidence checked

- Data page: https://football-data.co.uk/data — header date `Updated: 16/12/26`; reviewed 2026-12-16T20:54:16Z; note `research/source_rights/evidence/football_data_data_page_20261216.md`.
- Contact/fair-use page: https://football-data.co.uk/contact.php — header date `Updated: 16/12/26`; reviewed 2026-12-18T13:02:00Z; note `research/source_rights/evidence/football_data_contact_fair_use_20261218.md`.
- Data-page note SHA-256: `13efa5feff3bd4d68c0d618da2bf258a767969eafdcfe1188fa831c2b1939e14`.
- Current fair-use note SHA-256: `2ad6b37938bb926175691fe617b6617a8faaa895760eb4b2ad12c66c6434e491`.
- Both notes are explicitly local paraphrases, not provider bytes, a licence, or proof of when individual match-stat fields first appeared upstream.

## Findings relevant to original V2

The current contact/fair-use page states that the free CSV/Excel files are intended for private individuals for personal betting or academic research, with manual access or at most light automated downloads twice per week. It explicitly excludes commercial or AI data-training projects involving automated bots or scrapers. It says out-of-scope permission requests may receive no response and that no permission should be assumed. Uses beyond personal or academic research are directed to a paid subscription service.

The twice-weekly ceiling is a maximum frequency, not authorization for the project's daily GitHub Actions collector. It does not grant automated source capture, private raw-response retention, frozen-model inference, AI training, commercial use, or public-product use. The official data page separately describes the free CSV/Excel files as intended for private individuals and excludes commercial or data-training products using automated bots, scrapers or AI.

The provider pages do not map every Serie A fixture and each of the 19 V2 feature fields to an upstream source, nor provide per-field first-observed/correction timestamps. A local SHA of a later download would identify the downloaded bytes but would not prove when each source fact first became available. Source-before-quote remains unproven.

## Decision and operational control

Keep the rights manifest fail-closed. `research_use_permitted=true` is limited to the provider's stated personal/academic context; it does not authorize this project's automated capture, frozen inference, AI training, commercial use or public-product use. The two-download-per-week ceiling is not a licence for a daily scheduled collector. Do not use the paid subscription API as a workaround; no paid provider is authorized in this task.

The original V2 candidate, 19-feature order, 20×2 weights, scaler/imputer, training fingerprint/cutoff, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate and prospective evaluation gate remain unchanged. The manifest's `authorization` remains null.

## Safety record

No CSV/source download, API request, provider contact, account/key creation, trial, Supabase write/DDL, target-outcome read, feature calculation, inference, training/refit, production `.pkl` change, model-weight/feature-contract change, schedule change, main mutation or merge occurred.
