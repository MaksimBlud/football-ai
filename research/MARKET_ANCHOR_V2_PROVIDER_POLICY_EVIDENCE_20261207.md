# Original MARKET_ANCHOR_1X2_V2 provider policy evidence refresh — 2026-12-07

This is an offline-only evidence refresh. It records the current public wording of both official Football-Data policy pages as local paraphrase notes and SHA-256 pins them in the rights manifest.

## Evidence checked

- Data page: https://football-data.co.uk/data — page header updated 04/12/26 (2026-12-04), reviewed 2026-12-07T16:56:35Z; local paraphrase note research/source_rights/evidence/football_data_data_page_20261204.md.
- Fair-use/contact page: https://football-data.co.uk/contact.php — page header updated 04/12/26 (2026-12-04), reviewed 2026-12-07T16:56:35Z; local paraphrase note research/source_rights/evidence/football_data_contact_fair_use_20261204.md.
- Notes are paraphrases, not provider page bytes or provider-issued permissions.
- SHA-256 values are stored in research/source_rights/football_data_co_uk.json and verified offline by market_anchor_v2_provider_policy_evidence.py.

## Enforcement

Both source-capture and frozen-inference rights checks now require fresh, exact-URL, dated, in-repository, non-symlink evidence notes whose SHA-256 matches the manifest. Each permission review must be at least as recent as both page update dates. The AI-training rights check uses the same evidence verifier.

The manifest continues to deny automated source capture, frozen inference, AI model training, commercial use, and public-product use. authorization remains null. The two-downloads-per-week ceiling is not treated as permission. This change does not authorize or perform source capture, inference, training, quote reads, target-outcome reads, or provider contact.

## Scope

No model file, feature order, weight, scaler/imputer, lambda, production .pkl, Supabase object/data, workflow schedule, or other agent setting is changed. All validation is offline/synthetic.
