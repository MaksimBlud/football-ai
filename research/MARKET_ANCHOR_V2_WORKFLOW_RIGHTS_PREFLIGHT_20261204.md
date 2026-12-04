# Original V2 workflow provider-rights preflight — 2026-12-04

This child change is stacked on root live-access hold PR #781. It does not enable
any live operation. It makes the existing default-false flag insufficient by
itself to run the five live/recovery workflows.

Before source retrieval, saved-quote reads, frozen inference, or source-artifact
publication, each workflow must run an offline rights preflight. The preflight:

1. verifies the exact Git blob SHA-1 of
   \`research/source_rights/football_data_co_uk.json\`
   (\`96ee20eb99abc2eb73d1ff67d71e1d6fcdeab310\`);
2. independently requires provider-issued automated source-capture permission;
3. independently requires provider-issued frozen-inference permission;
4. only after both permissions pass, checks that the exact GitHub artifact
   repository is private before source artifacts can be accessed or uploaded.

The pinned current manifest records both capture and inference as false,
\`authorization=null\`, and AI model training as false. Therefore the preflight
currently fails closed before any source/quote/Supabase/model operation. The
private-repository check is not called while rights are denied, avoiding an
unnecessary network request.

The five existing cron expressions, workflow schedules, original V2 candidate,
19-feature order, frozen 20x2 weights, \`active_lambda=0\`, and
\`shadow_lambda=1\` are unchanged. No provider request, quote read, Supabase
operation, model inference, training, production-pickle change, or target-outcome
read is part of this PR. Tests are offline and synthetic.
