# Lega Serie A official match reports — original MARKET_ANCHOR_1X2_V2 source audit

**Review time:** 2026-12-17 02:50 UTC  
**Decision:** `HOLD_WRITTEN_PERMISSION_REQUIRED`  
**Scope:** official Terms of Use and public repository documentation only. No match report PDF, current-season report body, dataset row, or match statistic was downloaded or inspected.

## Why this source was screened

Official Lega Serie A match reports are a potentially relevant primary source for team statistics. A public third-party project, [serie-a-observatory](https://github.com/matteovezzoli/serie-a-observatory), describes a weekly pipeline based on official Lega Serie A Match Report PDFs and says its repository contains extracted 2026/27 data.

The repository README is explicit that its MIT license applies to code, not match data: the data belongs to Lega Serie A and is not covered by the code license. The README also describes report publication/last-update metadata and says reports may be corrected or republished after a match. This is a useful provenance warning, not a licence for Football AI to reuse the extracted dataset.

## Official rights finding

The official [Lega Serie A Terms and Conditions of Use](https://en.legaseriea.it/terms-and-conditions) state:

- the Tools are for personal and non-commercial purposes;
- content, including data compilations and digital downloads, belongs to Lega Serie A, partners or content suppliers;
- extraction or reuse of content, in whole or in part, requires express written consent;
- data mining, robots and similar data-gathering/extraction tools are prohibited without that consent.

No written authorization for Football AI, automated collection, private raw retention, frozen-model inference, AI training, or commercial/product use has been established. The official reports also identify external data providers; their rights have not been independently cleared.

**Therefore do not automate retrieval, download reports, archive PDFs, parse statistics, calculate features, or run inference from this source unless written permission is obtained.**

## Point-in-time provenance

The public documentation describes report publication and last-update dates. A created/printed timestamp on an individual report would identify that document version, but it is not proof of the first time each field was observed. The repository describes reports being updated after publication; a later copy cannot reconstruct the version available before an earlier bookmaker quote.

A prospective local receipt containing exact report bytes, SHA-256, observation time, publication/update metadata and revision identity could strengthen source-before-quote evidence **only after lawful automated capture is authorized**. A local SHA cannot itself establish upstream first-publication time or provider correction history.

## Frozen V2 compatibility

No feature mapping was attempted. Exact coverage and parity for the original 19 ordered features remain unverified. The candidate is not eligible for source capture, inference or training.

The original candidate remains unchanged:

- candidate SHA-256: `a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6`;
- 19 frozen features;
- 20×2 weights;
- `active_lambda=0`;
- `shadow_residual_lambda=1`;
- historical stability gate FAILED;
- no automatic promotion.

## Evidence boundary

This was a documentation-only review. No 2026/27 report PDF or dataset row was opened. No outcome, score, settlement, or match-statistic field was read. No API request, Supabase access/write/DDL, paid request, model inference, training, production change, or main update occurred.

## Official and secondary documentation reviewed

- [Official Lega Serie A Terms and Conditions of Use](https://en.legaseriea.it/terms-and-conditions)
- [Official Lega Serie A documentation portal](https://en.legaseriea.it/lega-serie-a/documentazione)
- [serie-a-observatory README and data-rights disclaimer](https://github.com/matteovezzoli/serie-a-observatory)

