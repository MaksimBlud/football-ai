# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-19

This offline-only refresh rechecked both official Football-Data policy pages. Both currently display `Updated: 18/12/26`. The checked-in notes are local paraphrases of the published wording, not provider page bytes, a provider-issued licence, or proof of per-row first-observed/correction timestamps.

## Evidence checked

- Data page: https://football-data.co.uk/data — header date `Updated: 18/12/26`; reviewed 2026-12-19T09:52:15Z; note `research/source_rights/evidence/football_data_data_page_20261219.md`.
- Contact/fair-use page: https://football-data.co.uk/contact.php — header date `Updated: 18/12/26`; reviewed 2026-12-19T09:52:15Z; note `research/source_rights/evidence/football_data_contact_fair_use_20261219.md`.
- Data-page note SHA-256: `cbb8c9f9c7314992da06b697192647230c681aab6fc7eb66df5ea079f3c769cb`.
- Contact/fair-use note SHA-256: `7c9e2faa75b3c019494801209602d4061337de36bca31d67acfd9bad9994dfb8`.
- Both notes are explicitly local paraphrases, not provider bytes, a licence, or proof of when individual match-stat fields first appeared upstream.

## Findings relevant to original V2

The data page describes the free results, statistics and odds files as intended for private individuals only and excludes commercial or data-training products using automated bots, scrapers or AI. The contact/fair-use page describes intended use as private personal betting and/or academic research, with manual access or at most light automated downloads twice per week. It explicitly excludes commercial or AI data-training projects involving bots/scrapers and says out-of-scope permission should not be assumed.

The twice-weekly ceiling is a maximum frequency, not authorization for the project's daily GitHub Actions collector. Neither page grants this project's automated source capture, private raw-response retention, frozen-model inference, AI training, commercial use, public-product use, or source-before-quote provenance for each of the 19 V2 feature fields.

The update date and a local SHA-256 do not establish when any underlying match-stat fact first appeared or whether it was corrected later. Source-before-quote must still be demonstrated independently for every future quote using an authorized source and immutable timestamp evidence.

## Decision and operational control

Keep the rights manifest fail-closed. `research_use_permitted=true` is limited to the provider's stated personal/academic context; it does not authorize this project's automated capture, frozen inference, AI training, commercial use or public-product use. The twice-weekly ceiling is not a licence for a daily scheduled collector. Do not use the paid subscription API as a workaround; no paid provider is authorized in this task.

The original V2 candidate, 19-feature order, 20×2 weights, scaler/imputer, training fingerprint/cutoff, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate and prospective evaluation gate remain unchanged. The manifest's `authorization` remains null.

## Safety record

No CSV/source download, API request, provider contact, account/key creation, trial, Supabase write/DDL, target-outcome read, feature calculation, inference, training/refit, production `.pkl` change, model-weight/feature-contract change, schedule change, main mutation or merge occurred.
