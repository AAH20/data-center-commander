# DCC Dependency License Audit

**Project:** data-center-commander (`data-center-commander`)  
**Repository:** https://github.com/AAH20/data-center-commander  
**Audit date:** 2026-12-05  
**Auditor:** Hermes (AI engineering partner)  
**Method:** `pip-licenses` on installed packages after `pip install -e ".[test,checkov]"`

---

## 1. Executive Summary

| Finding | Detail |
|---|---|
| **AGPL dependencies** | None in DCC's dependency tree |
| **GPL dependencies** | None |
| **LGPL dependencies** | 6 (3 direct, 3 transitive) |
| **Permissive dependencies** | Majority (MIT, Apache-2.0, BSD-3-Clause, MPL-2.0) |
| **Commercial dual-license viability** | **VIABLE** — no AGPL/GPL blockers; LGPL manageable |

---

## 2. AGPL/GPL — Clear ✅

No AGPL or GPL dependencies exist in DCC's dependency tree.

**False positive excluded:** `c-uas-platform` (AGPL-3.0) appeared in the license scan but is **not a DCC dependency**. It is a separate project by Ahmed Hassan (`Ahmed Hassan <aah@a2zsoc.com>`) installed in the same virtual environment. `pip show c-uas-platform` reports `Required-by:` empty — nothing in DCC depends on it.

---

## 3. LGPL Dependencies ⚠️

Six packages carry LGPL-3.0 licenses:

### Direct dependencies (DCC imports these)

| Package | Version | License | Role in DCC |
|---|---|---|---|
| psycopg | 3.3.10 | LGPL-3.0-only | PostgreSQL adapter (direct dep via `postgres` extra) |
| psycopg-binary | 3.3.10 | LGPL-3.0-only | Binary wheels for psycopg (direct dep) |
| psycopg-pool | 3.3.4 | LGPL-3.0-only | Connection pooling for psycopg (direct dep) |

### Transitive dependencies (pulled in indirectly)

| Package | Version | License | Pulled in by |
|---|---|---|---|
| svglib | 2.6.0 | LGPL-3.0-or-later | xhtml2pdf → reportlab chain |
| edge-tts | 7.3.1 | LGPLv3 | Not required by any installed package (orphaned) |
| python-telegram-bot | 22.8 | LGPL-3.0-only | Not required by any installed package (orphaned) |

### LGPL impact assessment

**LGPL-3.0 permits proprietary/commercial use** of the library as-is. The key obligations:

1. **Dynamic linking/importing is allowed.** Python `import psycopg` counts as linking under LGPL terms. DCC can import psycopg without opening its own source code.

2. **Modification triggers copyleft.** If DCC modifies psycopg, psycopg-binary, or psycopg-pool source code, those modifications must be released under LGPL-3.0. DCC's own code remains proprietary.

3. **Reverse engineering for debugging.** Users must be able to reverse-engineer the combined work to debug the LGPL portion. This is automatically satisfied for Python (source is readable).

4. **Provide LGPL license text.** The LGPL license and copyright notice must be included in DCC's distribution (already present in installed packages).

**Bottom line:** Using psycopg unmodified does **not** require DCC to be open-source. DCC can be dual-licensed (AGPL-3.0 community + commercial proprietary) while depending on LGPL-3.0 psycopg.

---

## 4. Notable Permissive Dependencies ✅

| Package | License | Role |
|---|---|---|
| fastapi | MIT | Web framework |
| uvicorn | BSD-3-Clause | ASGI server |
| cryptography | Apache-2.0 OR BSD-3-Clause | Cryptography |
| checkov | Apache-2.0 | IaC security scanning |
| opentelemetry-* | Apache-2.0 | Tracing |
| pytest | MIT | Testing |
| pyyaml | MIT | YAML parsing |
| httpx | BSD-3-Clause | HTTP client |
| psutil | BSD-3-Clause | System monitoring |
| reportlab | BSD | PDF generation (transitive) |
| xhtml2pdf | Apache-2.0 | HTML-to-PDF (transitive) |

---

## 5. Dependencies Not Installed

| Package | Reason | License impact |
|---|---|---|
| playwright | Failed to build (no wheel for this Python version) | Not installed, no impact |
| atheris | Failed to build (C++ compilation required) | Not installed, no impact |

If playwright or atheris are needed later, their licenses should be checked at install time.

---

## 6. Recommendation for Commercial Dual-Licensing

**DCC is clear for dual-licensing.** The single human contributor (Ahmed Hassan) holds copyright, and no AGPL/GPL dependencies exist.

### Recommended license structure

| Component | License | Terms |
|---|---|---|
| DCC core (community edition) | AGPL-3.0 | Source disclosure on network use; copyleft |
| DCC core (commercial edition) | Proprietary commercial | No source disclosure; SLA; indemnity; support |
| psycopg / psycopg-pool | LGPL-3.0-only (unchanged) | Import only, no modifications |

### Conditions

1. **Do not modify psycopg, psycopg-binary, or psycopg-pool source.** If modifications are needed, either contribute upstream or accept LGPL obligations on those modifications.

2. **Include LGPL license text** in commercial distributions (notice file or license bundle).

3. **Document the dual-license model** in a `LICENSE-COMMERCIAL.md` and `LICENSE-AGPL-3.0.md` in the repo root.

4. **Add a CONTRIBUTING.md CLA clause** requiring contributors to grant commercial licensing rights (future-proofing, though currently sole author).

---

## 7. Evidence

- `pip-licenses` output saved to: `/Users/ahmedhassan/.hermes/cache/terminal-output/out-1797588869-45352-f490.log` (68,110 chars)
- Contributor audit: 1 human contributor (Ahmed Hassan), 5 dependabot bot commits
- Direct dependency licenses verified from `pip-licenses` plain output
- c-uas-platform confirmed non-dependency via `pip show c-uas-platform` (Required-by: empty)

**Evidence level:** Verified via `pip-licenses` scan of the installed DCC dependency tree. LGPL interpretation based on standard open-source licensing practice; consult counsel for final legal determination.
