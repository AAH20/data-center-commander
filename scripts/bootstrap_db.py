#!/usr/bin/env python3
"""Bootstrap a fresh DCC database on RDS.

RDS has no docker-entrypoint-initdb.d, so this is the equivalent: apply
database/schema.sql, then database/migrations/*.sql in lexical order, then
database/init/99_app_role.sql (which creates the NOSUPERUSER NOBYPASSRLS
``dcc_app`` role), then replace the role file's development password with
``DCC_APP_PASSWORD`` and verify the result exactly as
``scripts/verify-fresh-deploy.sh`` does.

Run once as the ``dcc-bootstrap`` ECS task before scaling the service to 1:

    entryPoint: python scripts/bootstrap_db.py

Environment:
    DCC_ADMIN_DATABASE_URL  master DSN (dcc_admin). RLS is inert for superusers,
                            so the application must never use this value.
    DCC_APP_PASSWORD        password to set on the dcc_app role

Idempotent: if ``dcc.tenants`` already exists the run exits 0 without touching
anything, unless ``--force`` is given.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

MIN_TABLES = 40
REQUIRED_OBJECTS = (
    "dcc.mv_workflow_health",
    "dcc.mv_telemetry_quality",
    "dcc.backup_policies",
    "dcc.dr_test_plans",
    "dcc.dr_metric_measurements",
    "dcc.procedures",
    "dcc.evidence_events",
)
RLS_TABLES = (
    "backup_policies",
    "dr_test_plans",
    "dr_test_executions",
    "dr_metric_measurements",
)


def _one(cur, query: str):
    cur.execute(query)
    row = cur.fetchone()
    return row[0] if row else None


def verify(cur) -> None:
    """Fail loudly on anything verify-fresh-deploy.sh treats as fatal."""
    tables = _one(
        cur,
        "SELECT count(*) FROM information_schema.tables WHERE table_schema = 'dcc'",
    )
    print(f"==> dcc tables: {tables}")
    if tables < MIN_TABLES:
        raise SystemExit(
            f"FATAL: expected at least {MIN_TABLES} tables in schema dcc, found {tables}"
        )

    values = ", ".join(f"('{name}')" for name in REQUIRED_OBJECTS)
    missing = _one(
        cur,
        f"SELECT string_agg(o, ', ') FROM (VALUES {values}) AS v(o) "
        "WHERE to_regclass(o) IS NULL",
    )
    if missing:
        raise SystemExit(f"FATAL: missing object(s): {missing}")

    cols = _one(
        cur,
        "SELECT count(*) FROM pg_attribute "
        "WHERE attrelid = 'dcc.mv_workflow_health'::regclass "
        "  AND attname IN ('items', 'overdue', 'mean_age_days') "
        "  AND NOT attisdropped",
    )
    if cols != 3:
        raise SystemExit(
            "FATAL: mv_workflow_health is missing expected columns "
            f"(found {cols} of 3); 006 must replace the view 005 defines"
        )

    names = ", ".join(f"'{name}'" for name in RLS_TABLES)
    unprotected = _one(
        cur,
        "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
        f"WHERE n.nspname = 'dcc' AND c.relkind = 'r' AND c.relname IN ({names}) "
        "  AND NOT (c.relrowsecurity AND c.relforcerowsecurity)",
    )
    if unprotected:
        raise SystemExit(
            f"FATAL: {unprotected} table(s) lack ENABLE + FORCE row level security"
        )

    print("==> verification passed")


def ensure_tenant(cur) -> str:
    """Create one tenant if the database has none; return its id."""
    existing = _one(cur, "SELECT id::text FROM dcc.tenants ORDER BY created_at LIMIT 1")
    if existing:
        return existing

    tenant_id = _one(
        cur,
        "INSERT INTO dcc.tenants (slug, name) VALUES ('apex-growth-systems', "
        "'Apex Growth Systems') ON CONFLICT (slug) DO UPDATE SET name = EXCLUDED.name "
        "RETURNING id::text",
    )
    print(f"==> created tenant apex-growth-systems ({tenant_id})")
    return tenant_id


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--force",
        action="store_true",
        help="apply the schema even when dcc.tenants already exists",
    )
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parent.parent),
        help="repository root containing database/ (default: parent of scripts/)",
    )
    args = parser.parse_args()

    admin_dsn = os.getenv("DCC_ADMIN_DATABASE_URL", "").strip()
    if not admin_dsn:
        raise SystemExit("DCC_ADMIN_DATABASE_URL is not set")
    app_password = os.getenv("DCC_APP_PASSWORD", "").strip()
    if not app_password:
        raise SystemExit("DCC_APP_PASSWORD is not set")

    root = Path(args.root)
    database = root / "database"
    schema = database / "schema.sql"
    migrations = sorted((database / "migrations").glob("*.sql"))
    role = database / "init" / "99_app_role.sql"

    steps: list[tuple[str, Path]] = [("schema", schema)]
    steps += [(path.name, path) for path in migrations]
    steps += [("app role", role)]

    for _, path in steps:
        if not path.is_file():
            raise SystemExit(f"missing SQL file: {path}")
    if not migrations:
        raise SystemExit(f"no migrations found under {database / 'migrations'}")

    try:
        import psycopg
        from psycopg import sql
    except ImportError as exc:  # pragma: no cover - the image installs the postgres extra
        raise SystemExit(f"psycopg is required: {exc}") from exc

    with psycopg.connect(admin_dsn, autocommit=True) as conn:
        with conn.cursor() as cur:
            if not args.force:
                if _one(cur, "SELECT to_regclass('dcc.tenants') IS NOT NULL"):
                    print("already bootstrapped: dcc.tenants exists (--force to re-apply)")
                    return 0

            for label, path in steps:
                print(f"==> {label}: {path.relative_to(root)}")
                # psycopg3 sends a parameterless execute() through the simple query
                # protocol, which is what lets a whole .sql file run in one call.
                cur.execute(path.read_text(encoding="utf-8"))

            # 99_app_role.sql ships with PASSWORD 'dcc_app_dev_password'; never
            # leave that in a deployed database.
            cur.execute(
                sql.SQL("ALTER ROLE dcc_app PASSWORD {}").format(sql.Literal(app_password))
            )
            print("==> dcc_app password set from DCC_APP_PASSWORD")

            verify(cur)
            tenant_id = ensure_tenant(cur)

    print("==> bootstrap complete")
    print(f"tenant_id={tenant_id}")
    print(
        "next: mint an API key with the dcc-bootstrap task (entryPoint python -m "
        "dcc.keys_cli create --tenant <tenant_id> --name ops) and put the printed "
        "tenant:hash entry into the /dcc/api-keys secret"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
