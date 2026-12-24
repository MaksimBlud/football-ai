# MARKET_ANCHOR_1X2_V2 — official fixture schedule receipt

## Source

The official Lega Serie A 2026/27 match-program PDF is a free public schedule source. Its 10th page (printed 16 December 2026) labels the current round as Giornata 16 and lists the next round fixtures under IL PROSSIMO TURNO. The expected matchday-17 table contains ten fixtures across 2–3 January 2027.

The helper is deliberately pinned to this specific official match-program revision, exact PDF SHA-256 `6d0fbd6722cad9e6f71da74818a4215ec5f2628c934a173fd8f2d1bbdd7a3fd7`, and expected fixture table. A changed PDF fails closed until its new bytes are reviewed and the pin is deliberately updated. It extracts only page 10, not the previous-match rankings/statistics on earlier pages. It never parses odds, scores, results or settlement.

## Receipt

The script hashes the exact downloaded PDF bytes with SHA-256 and emits a small JSON receipt containing:
- official source URL and PDF SHA-256;
- document print timestamp (Europe/Rome and UTC);
- current and target matchday;
- ten fixture identities and local kickoff times;
- the selected target fixture converted to UTC.

The workflow downloads the PDF to ephemeral runner storage through a bounded standard-library HTTP client. It rejects redirects, non-200 responses, a changed final URL, non-PDF content types, non-identity content encoding, invalid/mismatched Content-Length, empty bodies, and any body above 10,000,000 bytes. It streams in 64-KiB chunks, closes the response on every path, prints only the receipt, and does not upload the PDF or any artifact. No target outcome is read.

## Limits

- The PDF's printed timestamp is a publisher assertion, not an independent server-time witness.
- The receipt explicitly sets server_time_attested=false and schedule_receipt_eligible_for_quote=false.
- The SHA must later be included in the private source-bundle manifest and anchored by the GitHub server-time witness before it can support source-before-quote.
- Dedicated GitHub Actions run [#51483250246](https://github.com/MaksimBlud/football-ai/actions/runs/51483250246) downloaded the exact PDF on the runner, verified SHA-256 `6d0fbd6722cad9e6f71da74818a4215ec5f2628c934a173fd8f2d1bbdd7a3fd7`, and parsed the ten fixtures. The receipt still correctly reports `server_time_attested=false` and `schedule_receipt_eligible_for_quote=false`; this transport check does not create a private source-manifest binding or a time witness.
- This is schedule metadata only. It does not provide team statistics, odds, model features, predictions, or target outcomes.

No StrikerAPI, The Odds API, Supabase, production artifacts, model weights, feature contracts, lambdas, frozen gates, cron, or other agent settings are touched.
