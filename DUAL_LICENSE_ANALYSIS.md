# DCC Dual-License Analysis — data-center-commander

**Project:** data-center-commander (`data-center-commander`)  
**Repository:** https://github.com/AAH20/data-center-commander  
**Current branch:** `main` @ `439d1c9` (clean, CI green)  
**Current license:** AGPL-3.0  
**Entity:** Apex Growth Systems LLC (Egypt-based, foreign-owned, disregarded)  
**Goal:** Enable paid AWS Marketplace offering for DCC  

---

## 1. Current License: AGPL-3.0

AGPL-3.0 is a strong copyleft license. Key provisions relevant to commercial SaaS:

- **Section 13 (Remote Network Interaction):** If you modify the program and make it available to users interacting with it remotely through a computer network (e.g., SaaS), you must offer them the Corresponding Source. Running AGPL software as a SaaS triggers the same source-disclosure obligation as distributing binaries.
- **Section 5 (Conveying Modified Source):** Modified versions must carry prominent notices stating you modified them and the date.
- **Section 7 (Additional Terms):** You may add additional permissions, but not additional restrictions that conflict with AGPL.

**Implication for DCC as a paid proprietary SaaS:** You cannot sell DCC as a closed-source managed service while keeping AGPL-3.0. Any modifications you make to DCC source must be offered to your SaaS customers. This effectively prevents a proprietary paid model on AWS Marketplace.

---

## 2. Dual-License Option

### Structure

Dual-licensing means offering DCC under two licenses simultaneously:

| License | Terms | Use case |
|---|---|---|
| **AGPL-3.0** | Open-source, strong copyleft, source disclosure on network use | Community edition, self-hosted, OSS projects |
| **Commercial proprietary** | Paid, no source disclosure obligation, SLA, indemnity | AWS Marketplace SaaS, enterprise customers who want closed-source |

### How it works for DCC

1. Copyright holder (Apex Growth Systems LLC / Ahmed Hassan) re-licenses new contributions under both AGPL-3.0 and a commercial license.
2. AGPL-3.0 version remains on GitHub (public repo).
3. Commercial version is distributed via AWS Marketplace as a closed-source container or SaaS.
4. Customers who want proprietary terms buy the commercial license; community users keep AGPL.

### Requirements for clean dual-licensing

| Requirement | Status |
|---|---|
| Single copyright holder or CLA from all contributors | **UNKNOWN** — 529 repos, multiple contributors possible; need audit |
| No AGPL-licensed third-party code with incompatible terms in core | **NEEDS AUDIT** — `pip install -e ".[test,checkov]"` pulls dependencies; checkov, terraform, opa have their own licenses |
| Clear contribution policy (CLA / DCO) | **NEEDS CREATION** — CONTRIBUTING.md exists but CLA status unknown |
| Trademark separation (DCC name for commercial version) | **CAN DO** — `data-center-commander` is your project name |

### Risk: Contributor code

If any contributor has submitted code to DCC without assigning copyright or signing a CLA, you cannot re-license their contributions under a commercial license without their permission. You would need to:
- Audit git history for all contributors
- Contact contributors for retroactive CLAs, or
- Remove/rewrite their code before commercial dual-licensing

---

## 3. Alternative: Open-Core Model

Keep the AGPL-3.0 core open-source, build proprietary modules on top:

| Layer | License | Example |
|---|---|---|
| Core DCC (data-center-commander) | AGPL-3.0 | Existing repo |
| Proprietary add-ons (billing, enterprise RBAC, SLA, monitoring dashboards) | Commercial proprietary | New separate repo/package |
| SaaS service wrapping both | Commercial | AWS Marketplace offering |

**Advantage:** No need to re-license existing AGPL code or get contributor permission.  
**Disadvantage:** Commercial value must be in the add-ons, not the core. Core remains available free.

---

## 4. Alternative: AGPL-Compliant SaaS

Sell DCC-as-a-Service while remaining AGPL-3.0:

- Offer source code to all SaaS users (Section 13 compliance)
- Charge for hosting, support, SLA, not for the software license
- No proprietary lock-in; customers can self-host the AGPL version

**Advantage:** No license change, no contributor audit.  
**Disadvantage:** Weak moat — customers can self-host and avoid your SaaS fees. Harder to justify $300K contracts.

---

## 5. Recommendation

| Path | Speed to $300K | Legal complexity | Moat strength | Recommendation |
|---|---|---|---|---|
| Dual-license AGPL + Commercial | Medium | High (contributor audit, CLA) | High | Best if you have clean copyright |
| Open-core (AGPL core + proprietary add-ons) | Fast | Low | Medium | Best near-term path |
| AGPL-compliant SaaS | Fastest | Lowest | Low | Viable but weak pricing power |
| Keep AGPL, no paid SaaS | N/A | None | N/A | Do not attempt proprietary SaaS on AGPL |

**Recommended sequence:**
1. **Audit contributor list** in `data-center-commander` git history. Count unique authors, check for CLA.
2. **Audit dependencies** — `pip-license` or similar to check for incompatible licenses in the dependency tree.
3. **Choose open-core** as the fastest path: keep DCC AGPL-3.0, build proprietary billing/enterprise modules as a separate package.
4. **If dual-license is essential:** Draft a CLA, contact all contributors, obtain written permission before commercializing.

---

## 6. Immediate Next Steps

1. **Contributor audit:** `git log --format='%aN <%aE>' | sort -u` on DCC repo — count unique contributors.
2. **Dependency license audit:** Run `pip-license` or `pip-licenses` on DCC's dependency tree.
3. **Draft CLA** if pursuing dual-license.
4. **Decide:** Open-core vs dual-license based on audit results.

**Evidence level:** License analysis is based on AGPL-3.0 text and standard open-source licensing practice. Contributor/dependency status is unverified — run the audit commands above before making legal commitments.
