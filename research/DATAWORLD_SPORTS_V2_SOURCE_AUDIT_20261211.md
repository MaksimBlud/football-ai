# DataWorld Sports — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review time:** 2026-12-11 11:51 UTC  
**Decision:** **HOLD — no free continuous source or automated capture is authorized.**  
**Scope:** public homepage, sample description, pricing/schema page, and terms only. No sample or paid dataset was downloaded; no account or key was created.

## Potential technical fit

The public football schema describes:
- match-level full-time goals and match/team identities in `matches.csv`;
- team-level shots, corners, fouls, yellow cards and red cards in `team_stats.csv`;
- team-match goals for/against, result, points and last-five form in `team_matches.csv`.

That makes the source structurally relevant to the unchanged V2 feature families (points, goals for/against, corners and cards). This is only a schema-level mapping. No per-fixture completeness, exact field-definition parity with the frozen Football-Data training source, or 19-feature calculation was tested.

The homepage reports 13 football leagues and a daily refresh at 09:00 HKT. The public pricing page lists a 2026/27 football-season snapshot for US$12. The page says the purchased files are built on the day of purchase; later matches are not included and a newer build requires another purchase. The free sample is described as the newest days of each dataset in the same format as the paid files, but its exact date span is not stated on the public sample page.

## Rights and retention

The terms, last updated 2026-12-09, grant a personal, non-transferable licence **when buying a product** for research, analysis and the purchaser's own models, including models used inside the purchaser's business. They prohibit reselling, republishing or sharing the files and prohibit building a competing data product from them.

The public terms do not expressly define the free sample's automated-capture, private-retention or model-use rights. Do not assume the purchased-file licence automatically applies to the free sample. The terms also say football facts are compiled by DataWorld and that it is not affiliated with, endorsed by or licensed by any league, club, federation or data provider. Public pages do not identify the upstream providers. The paid football zip is said to contain a `SOURCES.txt`, but it was not accessed.

## Source-before-quote and SHA

The site states a daily refresh time, but no per-record first-observed or correction timestamp is documented on the reviewed public pages. A future authorized project capture would still need to save the exact source bytes before each quote, record the capture time, and calculate its own SHA-256. No sample or paid archive was downloaded, so no local SHA or source-before-quote proof exists.

The free sample's exact date span is unknown and it is not shown to provide the full rolling history required for every club's last-5/last-10 features. The paid current-season snapshot is not a free ongoing feed and becomes stale as later matches are played. The listed football product also does not replace the original multi-season training archive.

## Decision

`HOLD_NO_FREE_CONTINUOUS_SOURCE_AUTHORIZED`.

Do not download, automate, archive, or use this source for V2 inference until the free-sample licence, private raw retention, model use, upstream rights, public-output scope, and exact match-level coverage are clarified in writing. Do not purchase the US$12 snapshot without explicit user authorization. No source integration, feature calculation, or inference is authorized by this audit.

## Frozen V2 and safety

The original candidate SHA, ordered 19-feature contract, 20×2 weights, scaler/imputer, training fingerprint, `active_lambda=0`, `shadow_residual_lambda=1`, historical stability gate and 30-primary-completed-event evaluation gate are unchanged.

No provider request, sample download, purchase, Supabase access/write/DDL, quote read, target-outcome read, feature calculation, inference, training/refit, threshold tuning, production `.pkl` change, main update, merge, or schedule change occurred.
