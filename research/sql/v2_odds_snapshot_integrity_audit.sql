-- Read-only schema/privilege audit for the original MARKET_ANCHOR_1X2_V2 quote store.
-- Run manually in Supabase SQL Editor if a fresh audit is required.
-- This script reads catalog metadata only; it never reads odds, fixtures, scores, or outcomes.
-- Every statement is SELECT-only. No DDL, DML, grants, or policy changes.

-- 1) RLS state and effective table privileges. TRUNCATE is not constrained by RLS.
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
  AND c.relname = 'odds_snapshots'
  AND c.relkind = 'r';

-- 2) Explicit table grants for the roles relevant to Supabase access.
SELECT
    grantee,
    privilege_type,
    is_grantable
FROM information_schema.role_table_grants
WHERE table_schema = 'public'
  AND table_name = 'odds_snapshots'
  AND grantee IN ('anon', 'authenticated', 'service_role', 'postgres')
ORDER BY grantee, privilege_type;

-- 3) Row-level policies. A policy does not itself grant a table privilege.
SELECT
    policyname,
    permissive,
    roles::text AS roles,
    cmd,
    qual,
    with_check
FROM pg_policies
WHERE schemaname = 'public'
  AND tablename = 'odds_snapshots'
ORDER BY policyname;

-- 4) Non-internal triggers, including any trigger that might protect timestamps.
SELECT
    t.tgname AS trigger_name,
    pg_get_triggerdef(t.oid, true) AS trigger_definition
FROM pg_trigger AS t
JOIN pg_class AS c ON c.oid = t.tgrelid
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE n.nspname = 'public'
  AND c.relname = 'odds_snapshots'
  AND NOT t.tgisinternal
ORDER BY t.tgname;

-- 5) Full column inventory and defaults, including whether per-row source SHA fields exist.
SELECT
    column_name,
    data_type,
    is_nullable,
    column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'odds_snapshots'
ORDER BY ordinal_position;

-- 6) Role-level RLS bypass and table privileges. This still reads catalog metadata only.
SELECT
    c.relname AS table_name,
    owner.rolname AS table_owner,
    owner.rolbypassrls AS owner_bypasses_rls,
    role.rolname AS role_name,
    role.rolbypassrls AS role_bypasses_rls,
    has_table_privilege(role.rolname, c.oid, 'UPDATE') AS has_update,
    has_table_privilege(role.rolname, c.oid, 'DELETE') AS has_delete,
    has_table_privilege(role.rolname, c.oid, 'TRUNCATE') AS has_truncate
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
JOIN pg_roles AS owner ON owner.oid = c.relowner
CROSS JOIN pg_roles AS role
WHERE n.nspname = 'public'
  AND c.relname = 'odds_snapshots'
  AND role.rolname IN ('anon', 'authenticated', 'service_role', 'postgres')
ORDER BY role.rolname;
