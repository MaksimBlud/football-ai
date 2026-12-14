-- Read-only provenance and access audit for the original V2 current-form identity gate.
-- This script reads only fixture identity and source-clock metadata plus catalog metadata.
-- It does NOT select scores, result codes, odds, probabilities, or settlement fields.
-- Every statement is SELECT-only. No DDL, DML, grants, or policy changes.

-- 1) Current Serie A season identity/source-metadata completeness and canonical identity parity.
-- Atalanta BC -> Atalanta is the already-frozen V2-local history alias; it is not a global alias.
WITH raw AS (
    SELECT
        match_date,
        home_team,
        away_team,
        source,
        source_updated_at_utc,
        persisted_at_utc
    FROM public.league_finished_results
    WHERE league = 'SERIE_A'
      AND season = '2026-2027'
),
canonical_rows AS (
    SELECT
        match_date,
        CASE WHEN home_team = 'Atalanta BC' THEN 'Atalanta' ELSE home_team END AS canonical_home,
        CASE WHEN away_team = 'Atalanta BC' THEN 'Atalanta' ELSE away_team END AS canonical_away,
        home_team AS raw_home,
        away_team AS raw_away
    FROM raw
),
canonical AS (
    SELECT DISTINCT match_date, canonical_home, canonical_away
    FROM canonical_rows
),
alias_groups AS (
    SELECT
        match_date,
        canonical_home,
        canonical_away,
        COUNT(*) AS raw_variants,
        json_agg(
            json_build_object('home_team', raw_home, 'away_team', raw_away)
            ORDER BY raw_home, raw_away
        ) AS raw_forms
    FROM canonical_rows
    GROUP BY match_date, canonical_home, canonical_away
    HAVING COUNT(*) > 1
),
identity_payload AS (
    SELECT string_agg(
        match_date::text || '|' || canonical_home || '|' || canonical_away,
        E'\\n' ORDER BY match_date, canonical_home, canonical_away
    ) AS payload
    FROM canonical
)
SELECT
    (SELECT COUNT(*) FROM raw) AS raw_identity_rows,
    (SELECT COUNT(DISTINCT (match_date, home_team, away_team)) FROM raw) AS distinct_raw_fixture_identities,
    (SELECT COUNT(*) FROM canonical) AS canonical_unique_fixture_identities,
    (SELECT COUNT(*) FROM raw) - (SELECT COUNT(*) FROM canonical) AS alias_duplicate_rows,
    (SELECT COUNT(*) FROM alias_groups) AS alias_duplicate_group_count,
    (SELECT json_agg(json_build_object(
        'match_date', match_date,
        'home_team', canonical_home,
        'away_team', canonical_away,
        'raw_variants', raw_variants,
        'raw_forms', raw_forms
    ) ORDER BY match_date, canonical_home, canonical_away) FROM alias_groups) AS alias_duplicate_groups,
    (SELECT encode(digest(convert_to(COALESCE(payload, ''), 'UTF8'), 'sha256'), 'hex') FROM identity_payload)
        AS canonical_identity_sha256,
    (SELECT MIN(match_date) FROM raw) AS first_match_date,
    (SELECT MAX(match_date) FROM raw) AS latest_match_date,
    (SELECT COUNT(*) FILTER (WHERE source IS NULL OR btrim(source) = '') FROM raw) AS missing_source_name,
    (SELECT COUNT(*) FILTER (WHERE source_updated_at_utc IS NULL) FROM raw) AS missing_source_updated_at,
    (SELECT MIN(persisted_at_utc) FROM raw) AS first_persisted_at_utc,
    (SELECT MAX(persisted_at_utc) FROM raw) AS latest_persisted_at_utc;

-- 2) RLS state and effective table privileges. TRUNCATE is not filtered by RLS.
SELECT
    n.nspname AS schema_name,
    c.relname AS table_name,
    c.relrowsecurity AS rls_enabled,
    c.relforcerowsecurity AS rls_forced,
    has_table_privilege('anon', c.oid, 'SELECT') AS anon_select,
    has_table_privilege('authenticated', c.oid, 'SELECT') AS authenticated_select,
    has_table_privilege('authenticated', c.oid, 'INSERT') AS authenticated_insert,
    has_table_privilege('authenticated', c.oid, 'UPDATE') AS authenticated_update,
    has_table_privilege('authenticated', c.oid, 'DELETE') AS authenticated_delete,
    has_table_privilege('authenticated', c.oid, 'TRUNCATE') AS authenticated_truncate,
    has_table_privilege('authenticated', c.oid, 'TRIGGER') AS authenticated_trigger
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname = 'league_finished_results'
  AND c.relkind = 'r';

-- 3) Explicit table grants for the roles relevant to Supabase access.
SELECT
    grantee,
    privilege_type,
    is_grantable
FROM information_schema.role_table_grants
WHERE table_schema = 'public'
  AND table_name = 'league_finished_results'
  AND grantee IN ('anon', 'authenticated', 'service_role', 'postgres')
ORDER BY grantee, privilege_type;

-- 4) Row-level policies. Table grants and RLS policies are separate controls.
SELECT
    policyname,
    permissive,
    roles::text AS roles,
    cmd,
    qual,
    with_check
FROM pg_policies
WHERE schemaname = 'public'
  AND tablename = 'league_finished_results'
ORDER BY policyname;

-- 5) Non-internal triggers that could enforce timestamp immutability.
SELECT
    t.tgname AS trigger_name,
    pg_get_triggerdef(t.oid, true) AS trigger_definition
FROM pg_trigger AS t
JOIN pg_class AS c ON c.oid = t.tgrelid
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname = 'league_finished_results'
  AND NOT t.tgisinternal
ORDER BY t.tgname;

-- 6) Only the identity and provenance columns used by this audit.
SELECT
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'league_finished_results'
  AND column_name IN (
      'league',
      'season',
      'match_date',
      'home_team',
      'away_team',
      'source',
      'source_competition',
      'source_updated_at_utc',
      'persisted_at_utc'
  )
ORDER BY ordinal_position;
