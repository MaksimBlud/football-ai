-- Read-only provenance and access audit for the original V2 current-form identity gate.
-- This script reads only fixture identity and source-clock metadata plus catalog metadata.
-- It does NOT select scores, result codes, odds, probabilities, or settlement fields.
-- Every statement is SELECT-only. No DDL, DML, grants, or policy changes.

-- 1) Current Serie A season identity/source-metadata completeness.
SELECT
    COUNT(*) AS identity_rows,
    COUNT(DISTINCT (match_date, home_team, away_team)) AS distinct_fixture_identities,
    MIN(match_date) AS first_match_date,
    MAX(match_date) AS latest_match_date,
    COUNT(*) FILTER (WHERE source IS NULL OR btrim(source) = '') AS missing_source_name,
    COUNT(*) FILTER (WHERE source_updated_at_utc IS NULL) AS missing_source_updated_at,
    MIN(persisted_at_utc) AS first_persisted_at_utc,
    MAX(persisted_at_utc) AS latest_persisted_at_utc
FROM public.league_finished_results
WHERE league = 'SERIE_A'
  AND season = '2026-2027';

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
