# open-matchday — original MARKET_ANCHOR_1X2_V2 source-candidate audit

**Review time:** 2026-12-09 07:50 UTC  
**Decision:** `HOLD_NONCOMMERCIAL_AND_UPSTREAM_RIGHTS_AND_ROW_LEVEL_PROVENANCE_UNRESOLVED`  
**Scope:** public README, disclaimer, data dictionary, league index, and aggregate build summary only. No dataset CSV, match page, or outcome-bearing row was opened.

## Potential technical fit

The public schema can represent ingredients related to the unchanged V2 inputs: goals for/against and derived points; total corners and, for the top ten leagues, half-by-half corner splits; yellow and red cards; home/away roles and match dates.

This is schema-level possibility only. The README says match-stat coverage is uneven: shots/fouls/cards and corner totals are present in about 19% of result rows overall. Blank cells mean unavailable, not zero. No per-fixture Serie A coverage or exact parity with the original 19-feature builder was tested. The dataset has no match ID; its docs recommend joining on date/home/away, which adds team-alias and fixture-identity risk.

## Freshness and source-before-quote

The public README says the compilation is refreshed daily. The aggregate `build_summary.json` reviewed here reports:
- `generated_utc = 2026-12-08T10:30:47Z`;
- Serie A latest date = `2026-12-07`;
- 140 Serie A result rows and 240 fixture rows.

These are build-level metadata only. They are not per-record first-observed timestamps, and they do not prove when a field first appeared at its upstream publisher or whether it was later corrected.

The results schema has a `source` value for the winning row provider. That is useful provenance, but it is not per-field source mapping: a row may combine fields with different providers, and the documentation does not state first-seen/correction times for each field. The README itself says football-data.co.uk statistics may lag a gameweek or two while scores are refreshed from fresher sources.

A project-side receipt timestamp plus SHA-256 of a pinned archive could prove that the exact compilation was in local custody before a later quote. It cannot retroactively prove upstream first publication or correction chronology. No dataset-level SHA-256 manifest or release signature was documented in the reviewed pages.

## Licence and upstream rights

The README and disclaimer expressly limit the compilation to informational, non-commercial use and prohibit selling, sublicensing, charging for access, or presenting it as a commercial data feed. The repository says it has no OSI-approved licence file.

The disclaimer says the underlying data remains subject to each publisher's terms and lists football-data.co.uk, fixturedownload, OpenLigaDB, ESPN, and Wikipedia/Wikidata; the README also identifies FotMob and Soccerway in the collection pipeline. The Serie A league index lists fixturedownload, ESPN, and football-data.co.uk; FotMob is named as the top-ten corner-split source.

The documented upstream terms are not a blanket grant for this project. In particular, the page describes football-data.co.uk and ESPN use as personal/non-commercial. No provider-issued permission for automated capture, private retention, frozen inference, AI training, or public artifact storage was found.

## Decision

Keep this source on HOLD. It is not integrable for the project while the intended use remains unclassified and the non-commercial and upstream restrictions remain unresolved. It also does not yet satisfy the required point-in-time evidence contract.

Before any future reconsideration, independently establish:
1. a use scope compatible with the compilation's non-commercial terms;
2. provider-issued rights for each upstream field, including private retention and inference/training;
3. field-level provenance and first-observed/correction semantics;
4. immutable release bytes, exact SHA-256, and source receipt strictly before each quote;
5. actual Serie A row/field coverage and parity against the frozen original V2 feature builder, without opening protected target outcomes.

No dataset assets or rows were downloaded/opened. No 2026/27 outcomes were read. No feature calculation, inference, model change, or source integration occurred.

## Official documentation reviewed

- [README — licence, update cadence, coverage, pipeline, and sources](https://github.com/oladeeayo/open-matchday/blob/master/README.md)
- [DISCLAIMER — non-commercial use and upstream provider terms](https://github.com/oladeeayo/open-matchday/blob/master/DISCLAIMER.md)
- [DATA_DICTIONARY — fields, null semantics, and per-row source](https://github.com/oladeeayo/open-matchday/blob/master/DATA_DICTIONARY.md)
- [LEAGUE_INDEX — Serie A source list](https://github.com/oladeeayo/open-matchday/blob/master/LEAGUE_INDEX.md)
- [build_summary.json — aggregate build metadata](https://github.com/oladeeayo/open-matchday/blob/master/build_summary.json)
