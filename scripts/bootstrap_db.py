#!/usr/bin/env python3
"""Initialize an empty DCC database. Run once with an administrative connection."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import psycopg
from psycopg import sql

ROOT = Path(__file__).resolve().parents[1]


def verify(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT count(*) FROM information_schema.tables WHERE table_schema = 'dcc'")
        if cur.fetchone()[0] < 40:
            raise RuntimeError("Expected at least 40 dcc tables")
        for name in (
            "mv_workflow_health", "mv_telemetry_quality", "backup_policies",
            "dr_test_plans", "dr_metric_measurements", "procedures", "evidence_events",
        ):
            cur.execute("SELECT to_regclass(%s) IS NOT NULL", (f"dcc.{name}",))
            if not cur.fetchone()[0]:
                raise RuntimeError(f"Missing dcc.{name}")
        cur.execute("""
            SELECT count(*) FROM pg_attribute
            WHERE attrelid = 'dcc.mv_workflow_health'::regclass
              AND attname IN ('items','overdue','mean_age_days') AND NOT attisdropped
        """)
        if cur.fetchone()[0] != 3:
            raise RuntimeError("Unexpected mv_workflow_health columns")
        cur.execute("""
            SELECT count(*) FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'dcc' AND c.relkind = 'r'
              AND c.relname IN ('backup_policies','dr_test_plans','dr_test_executions',
                                'dr_metric_measurements')
              AND c.relrowsecurity AND c.relforcerowsecurity
        """)
        if cur.fetchone()[0] != 4:
            raise RuntimeError("Required tenant tables lack forced RLS")
        cur.execute("SELECT NOT rolsuper AND NOT rolbypassrls FROM pg_roles WHERE rolname = 'dcc_app'")
        role = cur.fetchone()
        if not role or not role[0]:
            raise RuntimeError("dcc_app is missing or can bypass RLS")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="Attempt initialization despite an existing schema")
    args = parser.parse_args()
    dsn = os.environ.get("DCC_ADMIN_DATABASE_URL", "")
    password = os.environ.get("DCC_APP_PASSWORD", "")
    if not dsn or not password:
        parser.error("DCC_ADMIN_DATABASE_URL and DCC_APP_PASSWORD are required")
    with psycopg.connect(dsn, autocommit=True) as conn:
        exists = conn.execute("SELECT to_regclass('dcc.tenants') IS NOT NULL").fetchone()[0]
        if exists and not args.force:
            print("already bootstrapped")
            return
        files = [ROOT / "database/schema.sql", *sorted((ROOT / "database/migrations").glob("*.sql"))]
        for path in files:
            print(f"Applying {path.relative_to(ROOT)}", flush=True)
            conn.execute(path.read_text(), prepare=False)
        # The repository's development role script creates a password. Replace it
        # before committing the role creation, using a safely quoted SQL literal.
        with conn.transaction():
            conn.execute((ROOT / "database/init/99_app_role.sql").read_text(), prepare=False)
            conn.execute(sql.SQL("ALTER ROLE dcc_app PASSWORD {}").format(sql.Literal(password)))
        verify(conn)
    print("Database bootstrap verified")


if __name__ == "__main__":
    main()
