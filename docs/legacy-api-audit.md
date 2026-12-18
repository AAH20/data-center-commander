# Legacy API audit: `src/dcc/api.py`

Status: **live parser library + live, loopback-only legacy HTTP surface. Not dead code.**
Decision: **option (b)** — keep the module whole and make its status explicit in code.
Audit done at `main` / `3865e51`.

## 0. Two corrections to the premise

The brief described this file as "a 1,400-line stdlib handler". Measured:

```
$ wc -l src/dcc/api.py
     669 src/dcc/api.py
```

669 lines, not 1,400. The brief also said "roughly 120 test imports". Measured by AST
(not grep, which misses multi-line `from dcc.api import (...)` blocks): **92 import
statements carrying 108 imported names** across **11 files** (10 test files plus
`scripts/run-local.py`). "About 120" is a reasonable approximation of 108; 1,400 is not
a reasonable approximation of 669. Both numbers are restated correctly below.

## 1. Importer inventory

Counted with `ast.ImportFrom` where `module == "dcc.api" and level == 0`, so
`dcc.api_async` is never conflated with `dcc.api`. A plain `grep` over the repo finds
118 raw matches, but that figure silently includes `dcc.api_async` and unrelated
logger-name strings such as `get_logger("dcc.api")`.

| File | Import statements | Names imported |
|---|---:|---:|
| `tests/security/test_xss.py` | 44 | 44 |
| `tests/security/test_path_traversal.py` | 35 | 35 |
| `tests/test_security.py` | 5 | 7 |
| `tests/integration/test_api_integration.py` | 1 | 6 |
| `tests/unit/test_api.py` | 1 | 5 |
| `tests/test_contracts.py` | 1 | 4 |
| `tests/fuzzing/test_fuzz_api.py` | 1 | 2 |
| `tests/security/test_auth_bypass.py` | 1 | 2 |
| `tests/test_azure_prices.py` | 1 | 1 |
| `tests/security/test_injection.py` | 1 | 1 |
| `scripts/run-local.py` | 1 | 1 |
| **Total** | **92** | **108** |

### By symbol — this is the decisive split

| Symbol | Kind | Names |
|---|---|---:|
| `parse_tenant` | pure parser | 86 |
| `serve` | entry point | 6 |
| `validate_placement_snapshot` | pure parser | 6 |
| `database_readiness` | DB probe | 5 |
| `Handler` | **HTTP surface** | 3 |
| `connect_pool` | DB helper | 2 |

**99 of 108 imported names (92%) are pure helpers or entry point. Only 3 name the
`Handler` HTTP surface.** `parse_tenant` alone is 86 names — 80% of all demand — and
`tests/security/test_path_traversal.py` (35) plus `tests/security/test_xss.py` (44)
account for 79 of those. Those two suites use it as the reference implementation of
tenant-id parsing, which is the property they are actually asserting.

### Which tests would fail if the HTTP surface were removed

`Handler` is imported in exactly three files, and its routes are driven directly
(not over a socket) in all three:

| File | Call sites | Test functions broken |
|---|---|---:|
| `tests/integration/test_api_integration.py` | 42 × `Handler._do_GET_inner`, 14 × `Handler._do_POST_inner` | 56 of 90 |
| `tests/test_azure_prices.py` | 3 × `Handler.do_GET` | 2 of 6 |
| `tests/test_security.py` | 1 × `Handler.__new__` | 1 of 17 |
| **Total** | **60** | **59** |

So deleting the HTTP surface would break **59 test functions across 3 files**. That is
not incidental coverage — `test_api_integration.py` builds a `_FakeHandler` stub with a
real `wfile` and asserts status codes, response bodies, tenant scoping, window
validation, asset/static serving, and the synthetic-demo gate for every `/v1` route.

## 2. Reachability experiment

### Shipped entry point does not mount it

```
$ # default launcher, instrumented to print the entry point it resolves
serving dcc.api_async:app on http://127.0.0.1:8899
  console:  http://127.0.0.1:8899/
  openapi:  http://127.0.0.1:8899/docs
WOULD RUN uvicorn: dcc.api_async:app
  -> dcc.api imported?  False
  -> dcc.api_async imported? False
```

(`dcc.api_async` shows `False` because the instrumented run short-circuits before
`uvicorn.run` imports it; the point measured is that `dcc.api` is never loaded.)

Nothing under `src/` imports `dcc.api`. `Dockerfile:69` runs `scripts/run-local.py` with
no arguments, and `Dockerfile.async:21` runs `uvicorn dcc.api_async:app` — both take the
non-legacy path.

### `/v1` is 404 on the running product

```
=== DEFAULT ENTRY POINT: http://127.0.0.1:8800 ===
/healthz                                                               -> HTTP 200
/readyz                                                                -> HTTP 200
/v1/overview                                                           -> HTTP 404
/v1/assets                                                             -> HTTP 404
/v1/placement/scenarios?tenant_id=dcc00000-0000-4000-8000-000000000001 -> HTTP 404
/v2/healthz                                                            -> HTTP 404
```

### But `--legacy` serves it, unauthenticated

```
=== LEGACY (--legacy): http://127.0.0.1:8801 ===
/healthz                                                               -> HTTP 200
/readyz                                                                -> HTTP 200
/v1/overview                                                           -> HTTP 400   (no tenant_id)
/v1/assets                                                             -> HTTP 400   (no tenant_id)
/v1/costs                                                              -> HTTP 400   (no tenant_id)

=== unauthenticated data read, no API key, no tenant header ===
{"tenant_id":"dcc00000-0000-4000-8000-000000000001","facility_count":0,"kpis":[],"open_workflows":0,
"latest_telemetry_ingested_at":"2026-09-28 08:19:31.266885+03:00","source_status":"synthetic_demo",
"synthetic":true,"synthetic_demo_mode":false,"read_only":true,"execution_permitted":false}
```

That is a real Postgres-backed read, answered with **no credential of any kind**:

```
=== legacy response headers ===
HTTP/1.0 200 OK
Server: DataCenterCommander/0.1 Python/3.11.15
Content-Type: application/json; charset=utf-8
Content-Length: 2401
Cache-Control: no-store

=== default app, same request ===
HTTP/1.1 404 Not Found
server: uvicorn
```

There is no `WWW-Authenticate`, no key check, no session. The caller chooses the tenant
via `tenant_id`. The **only** access control is the bind restriction:

```
$ python -c "from dcc.api import serve; serve('0.0.0.0', 8802)"
ValueError: development API may bind only to loopback
```

For contrast, `src/dcc/api_async.py:717` returns `401 {"error": "missing_credentials"}`
when enforcement is on (the default, per the comment at `api_async.py:516`).

### Spec/product disagreement, measured

`docs/openapi.yaml` declares 17 paths — `/`, `/assets/{filename}`, `/healthz`,
`/readyz`, and **13 under `/v1`** — which is exactly the route set `src/dcc/api.py`
serves. `src/dcc/api_async.py` registers **33** route decorators, effectively all under
`/v2` (plus `/metrics`, `/healthz`, `/readyz`, `/`). The published OpenAPI document is
therefore a spec of the *legacy* server, not of the product. That is the origin of the
"spec and product disagree" symptom; it is a documentation defect, not a code defect in
this module.

## 3. Options considered

### (a) Split: parsers to a named module, remove or quarantine `Handler`

Rejected on two independent grounds.

1. **It cannot be done without deleting live coverage.** Quarantining `Handler` without
   breaking the suite is impossible: 59 test functions import and call it. Removing
   `Handler` and rewriting those 59 functions is not a cleanup, it is deleting other
   people's coverage — and the coverage is of a *working* server, not of a stub.
2. **It is out of this task's write scope.** The split requires a new module (e.g.
   `src/dcc/api_parsers.py`) plus edits to 11 files that re-point 92 imports. This task
   owns only `src/dcc/api.py` and this document.

The premise that motivated (a) — that the parsers and the HTTP surface are unrelated
concerns that happen to share a file — is factually right, and the module docstring now
says so. But the correct time to pay for the split is when the `/v1` surface is actually
retired, together with its 59 tests, not as an isolated refactor.

### (b) Keep whole, document as a supported loopback-only legacy mode — **CHOSEN**

Matches every measurement: the surface runs, is reachable, is heavily tested, is off by
default, requires an explicit flag, and refuses non-loopback binds. Nothing needs to be
deleted. The missing piece was that the module carried **no docstring at all**, so
nothing in the code said "this is not the product" — only README and ARCHITECTURE did.

### (c) It is genuinely dead, remove it with its tests

Refuted directly by section 2: `run-local.py --legacy` served `200 OK` with a real
Postgres row set. It is unreachable *by default*, which is not the same as dead. Removing
it would also drop 59 test functions and 86 `parse_tenant` assertion sites.

## 4. What was changed

Only `src/dcc/api.py` (plus this document). No test, database, UI, or docs file outside
this one was touched.

1. **Module docstring added** (the file previously began at `from __future__ import
   annotations` with no docstring). It states that the module is not the shipped app,
   names `dcc.api_async:app` as the product, records that nothing in `src/` imports it,
   records that `/v1/*` returns 404 on the default app, records that the surface is
   reachable only via `--legacy` and is loopback-only *because it has no authentication*,
   notes that `docs/openapi.yaml` documents this module rather than the product, and
   warns against deleting the module to tidy the tree.
2. **`Handler` class docstring added**: legacy `/v1` surface, not mounted by the product,
   no authentication, tenant chosen by query parameter, loopback bind is the entire
   access control, use `dcc.api_async:app` in production.
3. **`serve()` docstring added**: entry point behind `--legacy`, not the shipped server,
   loopback-only by design, and database optional (pool failure degrades `/readyz`
   instead of killing the process).

No behaviour changed: no route, parser, status code, or bind rule was altered, and the
loopback literals that `tests/test_security.py::test_loopback_bind_accepted` inspects via
`inspect.getsource` are untouched.

## 5. Verification

Baseline captured **before** any edit, same command as after:

```
$ export PYTHONPATH=src HYPOTHESIS_PROFILE=ci
$ .venv/bin/python -m pytest tests/unit -q
1404 passed, 2 warnings in 18.81s        # before
1404 passed, 2 warnings in 18.53s        # after
```

Tiers that import this module:

```
$ .venv/bin/python -m pytest tests/security tests/fuzzing tests/test_azure_prices.py \
    tests/test_contracts.py tests/test_security.py tests/integration/test_api_integration.py -q
1173 passed, 12 subtests passed in 15.59s
```

Post-edit import and inspect checks:

```
docstring first line: Legacy ``/v1`` HTTP surface, served only by ``scripts/run-local.py --legacy``.
serve has doc: True
Handler has doc: True
  inspect literal "127.0.0.1" present: True
  inspect literal "::1" present: True
  inspect literal "localhost" present: True
```

Untested by this task, and therefore **not measured**: the e2e tier, the visual tier, and
anything requiring a live browser. The `--legacy` reachability experiment above is a real
curl against a real process and real database, not a mock.

## 6. Defects found outside this task's scope (reported, not fixed)

1. **`docs/openapi.yaml` documents the legacy server, not the product.** It lists 13
   `/v1` paths plus `/`, `/healthz`, `/readyz`, `/assets/{filename}`; the shipped app
   serves 33 routes under `/v2`. Anyone reading the spec against the running product sees
   every documented `/v1` endpoint 404. Reproducer: `curl -o /dev/null -w '%{http_code}'
   http://127.0.0.1:8800/v1/assets` → `404`. Fix belongs to whoever owns `docs/`;
   candidate options are to retitle the file as the legacy contract and publish a second
   spec for `/v2`, or to generate the spec from `api_async` instead of hand-maintaining it.
2. **`tests/test_security.py:218-229` asserts on source text, not behaviour.**
   `test_loopback_bind_accepted` calls `inspect.getsource(serve)` and asserts the three
   loopback string literals appear. It passes today but would fail on an equivalent
   rewrite that expressed the same rule differently (e.g. an allowlist constant or
   `ipaddress` check), so it constrains implementation shape rather than the bind policy.
   It also does not actually attempt a bind, unlike
   `tests/test_contracts.py:86::test_development_server_refuses_non_loopback_bind_before_database_access`,
   which tests the real `ValueError` path.
3. **The legacy `/v1` surface has no authentication.** Caller-supplied `tenant_id` selects
   the tenant and no credential is checked (section 2). Loopback-only is the sole
   mitigation. This is acceptable for a development server and is now stated in the module
   docstring, but it means `--legacy` must never be exposed through a proxy, port-forward,
   or container port mapping. If `--legacy` is still intended for any shared use, it needs
   at least the same key check as `/v2`.
