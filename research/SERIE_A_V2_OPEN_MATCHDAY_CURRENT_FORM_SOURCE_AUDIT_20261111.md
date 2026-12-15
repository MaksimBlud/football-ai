# Original MARKET_ANCHOR_1X2_V2 — open-matchday current-form source candidate audit

**Audit date:** 2026-11-11  
**Scope:** public repository metadata, README, data dictionary, disclaimer, league index and build-summary metadata only. No CSV data file was downloaded or parsed. No quote, Supabase row, target outcome, model inference or paid provider was accessed.

## Decision

`oladeeayo/open-matchday` is a **potential current-season source candidate for a separate rights and source-concordance review only**. It is **not approved** as an original V2 input, current-form archive, training source, inference source, or quote source.

The repository advertises useful 2026/27 Serie A fields, but its own documentation identifies mixed upstream providers, non-commercial-only terms and upstream rights that remain with each provider. It does not document field-level source provenance sufficient to prove that all original V2 statistics have the same definitions as the frozen training source. The published aggregate coverage also indicates substantial missingness for card statistics.

Do not connect it to the frozen feature builder, download its CSVs, or generate V2 forecasts until upstream permissions and a feature-by-feature parity protocol are independently established.

## Pinned public repository evidence

Repository: https://github.com/oladeeayo/open-matchday

- Default branch: `master`.
- Pinned master commit: `e1ec9773df8030a3e0c613f52eb3bd85437c21ab`.
- Commit time: `2026-11-10T06:45:05Z`.
- README blob: `b50fe89e1735e6d306ea6dc8eae5169cb6f47a7e`.
- DATA_DICTIONARY blob: `640dc58c2de961afbdb9b3960a71216ecb230223`.
- DISCLAIMER blob: `198a9cc33cfe25534213a38346d7f10e07e6a1a9`.
- LEAGUE_INDEX blob: `e3f18cd3e9a5d7b38e4ce6cfd1d592251c06e79c`.
- build_summary blob: `8395faf27aae706650cb862552129522191f3d1d`.
- CITATION blob: `68676b873baeedbc49f24683749c7cdbcdf5a75c`.
- No root `LICENSE` file was present in the pinned repository tree. CITATION declares `license: other` and points to DISCLAIMER.md.

The exact files should be re-pinned if this candidate is reconsidered; `master` is mutable.

## Serie A 2026/27 metadata coverage

The pinned LEAGUE_INDEX identifies Serie A as:

`fixturedownload + ESPN + fd.co.uk`

The README and data dictionary separately state that FotMob supplies first-/second-half corner splits for the top ten leagues, including Serie A.

The pinned build summary was generated at `2026-11-10T06:44:59Z` and reports for Serie A:

- 110 result rows;
- 270 fixture rows;
- `corners=110`;
- latest completed match date `2026-11-08`;
- no build errors in that summary entry.

These are repository-published summary counters, **not an independent inspection of the CSV rows**. They do not prove that yellow/red-card fields or every other required statistic are complete for all 110 matches. No raw CSV was downloaded or parsed in this audit.

The README's aggregate coverage section reports approximately 19% of result rows with shots/fouls/cards and approximately 19% with corner totals, while separately claiming first-/second-half corner splits for every played match in the top-ten leagues. The documentation does not provide a Serie A per-column completeness matrix. The data dictionary explicitly says blank cells mean unavailable, never zero.

## Frozen V2 feature compatibility

The original candidate on football-ai main remains:

- candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`;
- original feature-builder Git blob: `401b3a0893371bfa4a488ec92a4a54af2678c8f7`;
- 19 unchanged features, in their original order:

1. `diff_points_5`
2. `diff_points_10`
3. `diff_points_venue5`
4. `diff_goals_for_5`
5. `diff_goals_for_10`
6. `diff_goals_against_5`
7. `diff_goals_against_10`
8. `diff_corners_for_5`
9. `diff_corners_for_10`
10. `diff_corners_against_5`
11. `diff_corners_against_10`
12. `diff_yellow_5`
13. `diff_yellow_10`
14. `diff_red_5`
15. `diff_red_10`
16. `diff_goals_for_venue5`
17. `diff_goals_against_venue5`
18. `diff_corners_for_venue5`
19. `diff_corners_against_venue5`

At schema level, open-matchday documents plausible ingredients:

| Frozen V2 inputs | open-matchday fields documented | Assessment |
|---|---|---|
| Points and goals for/against | `ft_home`, `ft_away`, `ft_result` | Derivable in principle; source semantics and completeness still need validation |
| Corners for/against | `home_corners`, `away_corners`; 1H/2H splits | Plausible, but corner provider and field-level provenance need reconciliation |
| Yellow cards | `home_yellow`, `away_yellow` | Not proven complete; aggregate documentation reports sparse card/stat coverage |
| Red cards | `home_red`, `away_red` | Not proven complete or definition-equivalent to frozen source |

The original V2 adapter currently expects Football-Data-style fields `Date, HomeTeam, AwayTeam, FTHG, FTAG, FTR, HC, AC, HY, AY, HR, AR` and rejects missing required statistics before building features. open-matchday uses a different normalized schema. A future adapter would need to be V2-local and prove exact semantics and completeness; it must not alter the frozen 19-feature order, rolling windows, weights, scaler, imputer or candidate.

### Specific source-concordance blockers

1. **Mixed upstream providers.** The winning row's `source` field documents `openligadb`, `fixturedl`, `espn`, `fd.co.uk` or `soccerway`. The README separately identifies FotMob as the source of top-ten corner splits, but the documented row-level source enum does not include FotMob and no per-column source/timestamp fields are documented. This is insufficient field-level provenance for the corner inputs.
2. **Card completeness.** The published aggregate documentation says shots/fouls/cards occur in only about 19% of result rows. The original V2 feature builder requires the six corner/card statistics to be present and valid; blank cannot be converted to zero or silently imputed as a source repair.
3. **Provider-definition drift.** The repository warns that upstream providers retain their own data rights and that the compilation does not override them. Similar field names do not prove that corner, yellow-card or red-card definitions match the Football-Data training source.
4. **No historical-season replacement.** The pinned release is 2026/27. It does not supply the 2016/17–2025/26 history used by the frozen candidate's 3,799 training rows or the existing 30-match rolling history. At most, it could be considered as a supplementary current-season source after approval.
5. **Date/time limitations.** The data dictionary describes match date as UTC and kickoff time using a fixed CET-1 convention, noting summer fixtures may be one hour off local time. The original V2 date-only feature contract excludes all matches on the quote's UTC calendar day; any adapter must preserve that strict exclusion.

## Rights and confidentiality gate

The repository's README states that there is no OSI-approved license file because the upstream data is non-commercial. Its stated compilation terms are informational/non-commercial only; sale, sublicensing, paid access and commercial data-feed use are prohibited. DISCLAIMER.md says upstream provider terms remain in force and that the compilation does not override them.

The listed upstreams include football-data.co.uk, fixturedownload.com, OpenLigaDB, ESPN, Wikipedia/Wikidata, Soccerway and FotMob. Permission from the compilation author alone would not establish permission from every upstream rights holder. In particular, the separate football-ai source-policy review dated 2026-11-10 keeps automated Football-Data source capture and V2 inference fail-closed pending clarification.

Therefore:
- no permission is inferred for automated retrieval, model inference, AI use, retention, redistribution or publication;
- obtain written provider/rightsholder clarification for each upstream field actually used;
- require a row/field-level source manifest and immutable release/commit pin;
- preserve the separate private-artifact-storage requirement;
- do not treat a public URL, no-API-key claim, or repository-level non-commercial statement as an upstream licence.

## Source-before-quote requirements if reconsidered

The pinned repository commit is dated `2026-11-10T06:45:05Z`, and its build summary says `2026-11-10T06:44:59Z`. These timestamps are useful provenance metadata, but do not by themselves prove upstream rights or per-field observation time.

Any future authorized test must:
1. pin an immutable upstream commit, exact CSV path and blob SHA;
2. archive the exact bytes in an approved private location;
3. record the archive creation time and successful parent workflow identity;
4. require both the pinned source commit and successful private archive to precede each quote strictly;
5. reject same-day historical matches under the existing date-only feature rule;
6. reject stale, incomplete, conflicting or source-ambiguous rows before feature construction;
7. never backfill old quotes or read protected target outcomes before the preregistered 30-primary-completed-event gate.

## V2 contract and explicit non-results

No candidate bytes, 19-feature order, weights, scaler/imputer, training fingerprint, protocol, lambda, source code or production artifact was changed.

- `active_lambda=0`: exact de-vigged market remains the active reference.
- `shadow_lambda=1`: research-only, not activated.
- Stability gate: FAILED.
- Automatic promotion and betting: disabled.
- Prospective completed-event outcome-read gate: still 0/30 in the current evidence record.
- Brier/LogLoss superiority: not established.

No dataset CSV was downloaded or parsed. No upstream data-provider request or CSV download, quote read, Supabase access as part of this source audit, target-outcome read, inference, refit, paid API call, production `.pkl` change, workflow schedule change or main-branch update was performed.

## Final disposition

**Do not integrate open-matchday into original V2 yet.** It is a promising metadata-level lead for 2026/27 match statistics, but the present evidence fails the upstream-rights, field-level provenance, complete-card-coverage and exact-source-parity requirements. Reconsider only after those blockers are resolved in writing and a separately frozen source-concordance protocol is approved.

---

## Fresh upstream recheck — 2026-11-15 (metadata only)

The upstream repository was rechecked at its current immutable master head. No CSV was downloaded, opened or parsed.

- Current master commit: `3a3ac5075ad614d94e0f908f9e0752f937a10cd9`.
- Commit message: `Daily data refresh 2026-11-15`.
- Commit author/committer time: `2026-11-15T05:42:47Z`.
- The public `build_summary.json` reports `generated_utc=2026-11-15T05:42:42Z`.

Despite that new daily build commit, the Serie A entry still reports:

- `results=110`;
- `corners=110`;
- `fixtures=270`;
- `latest=2026-11-08`;
- all displayed dropped-row counters are zero and `errors=[]`.

**Freshness conclusion:** the repository build metadata was refreshed on November 15, but the latest completed Serie A match represented in its published summary remains November 8. The dataset is therefore not a demonstrably current daily feature source as of November 15; a fresh build timestamp must not be confused with a fresh match-data timestamp. The summary is an upstream-published aggregate only; no CSV rows or field-level completeness were inspected.

The current README still states daily 00:00 UTC publication, aggregate shots/fouls/cards coverage of about 19% of result rows, and non-commercial use only. The current DISCLAIMER still says the underlying providers retain their own rights and that the compilation does not override them. The LEAGUE_INDEX still identifies Serie A result sources as fixturedownload + ESPN + football-data.co.uk; FotMob is separately named for corner splits, without per-field observation timestamps or a row-level FotMob source code. These statements do not establish source parity or permission for V2 automated capture/inference.

### Updated decision

**HOLD — no ingestion or adapter activation.** The new build confirms that this candidate has not resolved the existing blockers; it adds a concrete seven-day completed-match freshness gap. Reconsider only after (a) written rights for every upstream field and the intended ML/retention use, (b) a field-level provenance and timestamp contract, (c) a frozen feature-completeness/parity protocol, and (d) approved private archive storage.

The original V2 candidate SHA, 19-feature order, weights, scaler/imputer, training fingerprint, 3,799-row training set, `active_lambda=0`, `shadow_lambda=1`, NO_BET and 30-primary-completed-event outcome gate remain unchanged. This source audit provides no V2 inference, no prospective forecast, and no Brier/LogLoss evidence.

No source CSV, API response, odds value, Supabase row, protected result or target outcome was accessed. No provider request, key/account creation, Supabase read/write/DDL, model inference/refit, production `.pkl` change, schedule change or main-branch update occurred.

## Fresh upstream recheck — 2026-11-25 (metadata only)

The same public repository was rechecked at an immutable current master commit. Only README, DISCLAIMER, LEAGUE_INDEX, DATA_DICTIONARY and build-summary metadata were read; no CSV, result row, score, quote, provider API, Supabase row or protected outcome was downloaded or opened.

- Current upstream master commit: `96677da89111985ef0b445ba45012b00d60d0490`.
- Commit time: `2026-11-24T09:23:30Z`; message: `Daily data refresh 2026-11-24`.
- README blob remains `b50fe89e1735e6d306ea6dc8eae5169cb6f47a7e`.
- DISCLAIMER blob remains `198a9cc33cfe25534213a38346d7f10e07e6a1a9`.
- LEAGUE_INDEX blob remains `e3f18cd3e9a5d7b38e4ce6cfd1d592251c06e79c`.
- DATA_DICTIONARY blob remains `640dc58c2de961afbdb9b3960a71216ecb230223`.
- Updated build-summary blob: `4110ae0f279fb7209971300ce062d9ded7efcc07`; generated at `2026-11-24T09:12:24Z`.

The latest published Serie A summary entry now reports **120 results, 120 corner rows, 260 fixtures, latest completed date 2026-11-23, and no listed build errors**. These are upstream aggregate counters only; no CSV rows were inspected. The 120/120 corner counter improves the prior 110/110 metadata count, but it does not establish complete yellow/red-card fields or exact per-match feature parity.

### Rights and provenance recheck

- The repository README and DISCLAIMER blobs are unchanged. The compilation is still expressly **informational/non-commercial**; sale, sublicensing, paid access and a commercial data feed are prohibited. The disclaimer says upstream provider rights remain with the publishers and are not overridden by this compilation.
- The Serie A index still lists `fixturedownload + ESPN + fd.co.uk`. The README/data dictionary separately attribute top-10 first-/second-half corner splits to FotMob. The public row-level `source` field does not provide a separate per-field FotMob source/observation timestamp. FotMob is not included in the disclaimer's provider-terms table. This remains a field-level provenance and rights gap.
- The latest football-data.co.uk fair-use pages were refreshed on 2026-11-24 and are pinned by the separate football-ai [PR #958](https://github.com/MaksimBlud/football-ai/pull/958). That audit records automated source capture, inference and AI-model training as **not authorized** absent provider-issued permission. Since open-matchday's Serie A source list explicitly includes `fd.co.uk`, the aggregator cannot be treated as a rights-cleared workaround or an independent source. ESPN/FotMob/fixturedownload upstream rights also remain separately applicable.
- The README still reports aggregate shots/fouls/cards coverage of about 19% of all result rows; no per-league per-field completeness matrix is published. The Serie A 120-corner summary counter does not prove all frozen yellow/red-card inputs are present.
- The daily build timestamp and immutable Git commit can support a future receipt-time/SHA archive, but there are no documented per-match first-observed or correction timestamps. Any future authorized capture would still need exact bytes, local receipt UTC, SHA-256, private storage, successful parent-run identity and strict source-before-quote ordering.

### Updated disposition

**HOLD_NO_INTEGRATION.** The source has improved current-season metadata freshness (latest Serie A date 2026-11-23), but the decisive blockers remain: non-commercial-only compilation terms, unresolved upstream ML/retention rights, Football-Data's current AI/data-training restriction, missing FotMob field-level lineage, and unverified per-fixture yellow/red-card completeness and feature parity. No provider request, data download, adapter, model inference, quote read, Supabase access/write/DDL, protected-outcome read, refit, production artifact change, schedule change, main update or merge occurred.

The original candidate SHA, 19-feature order, 20×2 weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, historical stability FAILED and prospective evaluation 0/30 / CLOSED remain unchanged. No Brier/LogLoss superiority claim is available.


## Same-day upstream recheck — 2026-11-25 07:50 UTC (metadata only)

A further immutable upstream master commit was observed after the 2026-11-24 checkpoint above:

- Current upstream master commit: `968bc4fdb0adfd2a412962793b59fda2c39bdfd9`.
- Commit message: `Daily data refresh 2026-11-25`.
- README blob: `b50fe89e1735e6d306ea6dc8eae5169cb6f47a7e`.
- DISCLAIMER blob: `198a9cc33cfe25534213a38346d7f10e07e6a1a9`.
- DATA_DICTIONARY blob: `640dc58c2de961afbdb9b3960a71216ecb230223`.
- LEAGUE_INDEX blob: `e3f18cd3e9a5d7b38e4ce6cfd1d592251c06e79c`.
- Updated build-summary blob: `84ff681b9840d4b5204f311e179e19e6a10c211e`; generated at `2026-11-25T07:50:20Z`.

The latest Serie A metadata is unchanged from the 2026-11-24 checkpoint: **120 result rows, 120 corner rows, 260 fixtures, latest completed date 2026-11-23, and no listed build errors**. This is an upstream aggregate metadata check only. No per-match CSV, score, result row, quote, provider API, Supabase row, or protected outcome was accessed.

The newer commit confirms that the repository itself refreshed on November 25, but it does not make the latest Serie A completed-match date newer than November 23. The README still states non-commercial-only use; the upstream disclaimer still leaves provider rights with each publisher; the Serie A source list still includes football-data.co.uk; and the FotMob corner-split lineage remains without per-field source/correction timestamps or a matching entry in the provider-terms table.

**Disposition remains HOLD_NO_INTEGRATION.** The exact commit and build timestamp could support project-local source-before-quote evidence only after written rights and private storage are approved. They do not establish upstream first-observed chronology, complete 19-feature coverage, or permission for private ML retention/training/evaluation. No CSV download, source capture, quote read, Supabase access/write/DDL, feature build, inference, outcome read, training/refit, production artifact change, schedule change, main update or merge occurred.


## Latest upstream checkpoint — 2026-11-27 05:57 UTC (metadata only)

A fresh GitHub metadata read observed the following current upstream state:

- Current upstream `master` commit: `381875f14c1e8073d866aacb29a868e31840e37b`.
- Commit message: `Daily data refresh 2026-11-26`.
- Commit time: `2026-11-26T07:50:10Z`.
- README blob: `b50fe89e1735e6d306ea6dc8eae5169cb6f47a7e` (unchanged).
- DISCLAIMER blob: `198a9cc33cfe25534213a38346d7f10e07e6a1a9` (unchanged).
- DATA_DICTIONARY blob: `640dc58c2de961afbdb9b3960a71216ecb230223` (unchanged).
- LEAGUE_INDEX blob: `e3f18cd3e9a5d7b38e4ce6cfd1d592251c06e79c` (unchanged).
- New build-summary blob: `992dc314dceda100e4176ba49a76f43c547ec325`.
- Build-summary generation time: `2026-11-26T07:40:37Z`.

The new build refreshed the repository but **did not advance Serie A coverage** relative to the 2026-11-25 checkpoint:

| Serie A 2026/27 metadata | 2026-11-25 | 2026-11-26 |
|---|---:|---:|
| Results rows | 120 | 120 |
| Corner rows reported | 120 | 120 |
| Fixtures | 260 | 260 |
| Latest completed match date | 2026-11-23 | 2026-11-23 |
| Build errors | 0 | 0 |

These are aggregate build-summary fields only. No result CSV, fixture CSV, score, match row, or goal event was downloaded or parsed. The current repository build is newer, but the latest Serie A match date and row counts remain unchanged.

The rights and provenance decision is unchanged:
- The compilation remains informational/non-commercial only and has no OSI-approved licence.
- Upstream publisher terms continue to apply. Serie A is listed as using fixturedownload, ESPN and football-data.co.uk; the README separately identifies FotMob as the top-10 corner-split source.
- The official Football-Data fair-use page says the free CSVs are intended for private personal betting or academic research and are not intended for commercial or AI data-training projects. No provider permission has been obtained for this project.
- The row schema still has no stable match ID, no per-field provider lineage, and no per-field upstream first-observed/correction timestamps.
- A repository commit and dataset-level build timestamp do not prove the upstream first-seen/correction time of each field, nor do they grant private retention or V2 inference rights.

**Disposition remains `HOLD_NO_INTEGRATION`.** The new build is a freshness checkpoint, not new match coverage or a rights change. Do not download the CSVs, build features, run inference, or use this source for the frozen V2 until the rights, per-field provenance, feature completeness and private retention gates are independently satisfied.

The frozen candidate, 19-feature order, 20×2 weights, scaler/imputer, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate and closed prospective 0/30 outcome gate remain unchanged. No model-quality claim follows from this source metadata.


## Latest upstream checkpoint — 2026-11-29 10:53 UTC (metadata only)

A fresh read of the public upstream repository metadata observed:

- Upstream `master` commit: `a210fd80ce1d09189d86ec6e70d80308469d4deb` — `Daily data refresh 2026-11-29`, committed at `2026-11-29T06:44:56Z`.
- `build_summary.json` blob SHA-1: `ae4fc84b7549196aaee078e5f8bd45a269cdb3d7`; size 38,012 bytes; generated at `2026-11-29T06:34:09Z`.
- Serie A 2026/27 aggregate metadata: **124 result rows, 124 rows with corner totals reported, 256 fixtures, latest date 2026-11-28, zero build errors**.

Compared with the 2026-11-27 checkpoint (120 result rows, 120 corner rows, 260 fixtures, latest date 2026-11-23), result and corner-row counters each increased by four and the latest date advanced by five days. The fixture counter decreased by four (260 to 256); the aggregate summary does not explain this, so no cause is inferred.

The current `LEAGUE_INDEX.md` blob changed to `d40ba0c5c5cc3de45187a92df69007c4643369a8`, but its Serie A source row is unchanged: `fixturedownload + ESPN + fd.co.uk`. The README, DISCLAIMER and DATA_DICTIONARY blobs are unchanged from the prior checkpoint. This does not remove the Football-Data restriction or establish FotMob/other upstream rights.

This was a **metadata-only** review. No result/fixture CSV, score, match row, goal event, provider API, odds, Supabase row, or protected outcome was downloaded or read. No private source archive or SHA-256 of match data was created; the Git commit and build-summary Git blob SHA identify only the aggregate metadata reviewed.

**Disposition remains `HOLD_NO_INTEGRATION`.** The 124/124 aggregate counters do not prove all six frozen corner fields, yellow/red-card completeness, stable match identity, per-field first-seen/correction times, private retention rights, or permission for original V2 inference/training. Source-before-quote remains unapproved. No feature build, inference, refit, quote read, Supabase write/DDL, paid request, production artifact change, schedule change, main update or merge occurred. The original candidate SHA, 19-feature order, 20×2 weights, `active_lambda=0`, `shadow_lambda=1`, failed historical stability gate and closed prospective 0/30 outcome gate remain unchanged.
