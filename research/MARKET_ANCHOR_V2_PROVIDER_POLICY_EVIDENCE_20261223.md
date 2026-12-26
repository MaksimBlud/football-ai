# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-23

This offline-only refresh rechecked both official Football-Data policy pages. Both now display `Updated: 21/12/26`. The checked-in notes are local paraphrases of the published wording, not provider page bytes, a provider-issued licence, or proof of per-row first-observed/correction timestamps.

## Evidence checked

- Data page: https://football-data.co.uk/data — header date `Updated: 21/12/26`; reviewed 2026-12-23T15:52:34Z; note `research/source_rights/evidence/football_data_data_page_20261223.md`.
- Contact/fair-use page: https://football-data.co.uk/contact.php — header date `Updated: 21/12/26`; reviewed 2026-12-23T15:52:34Z; note `research/source_rights/evidence/football_data_contact_fair_use_20261223.md`.
- Data-page note SHA-256: `75c0f5cc0e4c2ebb1c8bfa08bedbcb4caed938ff05adad622db04656ba4b6a90`.
- Contact/fair-use note SHA-256: `abc51e631caf5842af315a48a7a517816452c5ae4c636e468590783c200fedb8`.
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


## Addendum — 2026-12-26 fair-use page re-review

The official contact/fair-use page was re-reviewed on 2026-12-26T14:16:14Z. The retrieved contact-page content repeated the personal/academic-use and manual or light twice-weekly limit and the exclusion of commercial or AI data-training projects involving bots/scrapers, but did not expose a page-header update date. The last separately recorded contact-page header date therefore remains 2026-12-21. A separate help page displayed `Updated: 24/12/26`, but it is not the contact/fair-use page and is not used as its update date.

- Contact page: https://football-data.co.uk/contact.php
- Separate help page (not used as fair-use page date): https://football-data.co.uk/help_footballdata.php
- Review time: 2026-12-26T14:16:14Z.
- New local paraphrase note: `research/source_rights/evidence/football_data_contact_fair_use_20261226.md`.
- New note SHA-256: `dee7a9c94014eb34b7caad220346b6fd7d137f785187f760558c0ce95a63b6fe`.
- Manifest `fair_use_policy_page_updated_date` remains `2026-12-21`.
- Manifest `fair_use_policy_checked_at_utc`: `2026-12-26T14:16:14Z`.
- New rights-manifest Git blob SHA-1: `8c300afa90112b92502c07e0a5bff49633b2e691`.

The note remains a local paraphrase, not provider page bytes or a licence. The twice-weekly access ceiling remains no authorization for the project's daily collector. Automated capture, frozen inference, AI training, commercial/public-product use remain denied; no source download, provider request, quote read, target-outcome read, feature calculation, inference, training, Supabase operation, model change, schedule change or merge occurred.
