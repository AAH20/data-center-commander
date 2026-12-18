# Data Center Commander — Commercial License

**Version:** 1.0  
**Effective date:** December 2026  
**Licensor:** Apex Growth Systems LLC (single-member LLC, Cairo, Egypt, disregarded entity for U.S. tax purposes — files W-8BEN-E, not W-9)  
**Software:** Data Center Commander (DCC), including source code, object code, documentation, and related materials located at https://github.com/AAH20/data-center-commander  
**Community edition license:** AGPL-3.0  
**Commercial edition license:** This document  

---

## 1. Definitions

**"Software"** means Data Center Commander (DCC), in source code or object code form, including all modifications, updates, and derivatives made by Licensor.

**"You" or "Licensee"** means the entity or individual executing a commercial license agreement with Licensor, or using the Software under a commercial license key or AWS Marketplace subscription.

**"Open Source Components"** means third-party software distributed with the Software under open source licenses, including but not limited to psycopg, psycopg-binary, psycopg-pool (LGPL-3.0-only), fastapi (MIT), uvicorn (BSD-3-Clause), cryptography (Apache-2.0 OR BSD-3-Clause), and checkov (Apache-2.0). A complete list is in `DEPENDENCY_LICENSE_AUDIT.md`.

**"Commercial Edition"** means the Software licensed under this Commercial License, as opposed to the Community Edition licensed under AGPL-3.0.

---

## 2. Grant of Commercial License

Subject to Your payment of applicable fees and Your compliance with this Agreement, Licensor grants You a non-exclusive, non-transferable, non-sublicensable (except as provided in Section 6), limited license to:

- **(a)** Install and run the Commercial Edition on systems You own or control, including cloud infrastructure (AWS, Azure, GCP, on-premises);
- **(b)** Use the Software as a hosted SaaS offering for Your internal business operations and for Your end customers, if You are a managed service provider;
- **(c)** Make copies of the Software solely for backup, disaster recovery, and deployment scaling within Your environment;
- **(d)** Create derivative works for Your internal use, provided such derivative works are not distributed to third parties without Licensor's written consent.

**No source disclosure obligation.** Unlike the AGPL-3.0 Community Edition, the Commercial Edition imposes no obligation to disclose source code to remote network users, regardless of how the Software is made available over a network.

---

## 3. Open Source Components

The Software includes Open Source Components listed in `DEPENDENCY_LICENSE_AUDIT.md`, including psycopg, psycopg-binary, and psycopg-pool licensed under LGPL-3.0-only.

- **(a)** You may use the Open Source Components in accordance with their respective licenses.
- **(b)** Licensor makes no modifications to LGPL-3.0-licensed components. If You modify any LGPL-3.0 component, You must comply with LGPL-3.0 Section 4 and 6 for those modifications.
- **(c)** Source code for Open Source Components is available from their respective upstream projects and from Licensor upon written request for the cost of distribution.
- **(d)** Nothing in this Commercial License restricts Your rights under the applicable open source licenses, nor does it grant Licensor any rights to Your modifications of Open Source Components made solely for Your internal use.

---

## 4. Restrictions

You may not:

- **(a)** Sublicense, rent, lease, or sell access to the Software as a standalone offering, except as expressly permitted under Section 2(b) for managed service providers using the Software to deliver managed services to end customers;
- **(b)** Remove, obscure, or alter Licensor's copyright, trademark, or other proprietary notices from the Software;
- **(c)** Reverse engineer, decompile, or disassemble the Software, except as strictly necessary to interoperate with the LGPL-3.0 components under applicable law, and only to the extent permitted by such law;
- **(d)** Use the Software to develop or operate weapons systems, surveillance targeting systems, or any application designed to cause physical harm to persons;
- **(e)** Use the Software in violation of applicable export control laws, including U.S. EAR and EU dual-use regulations;
- **(f)** Publish benchmark results comparing the Software to third-party products without Licensor's prior written consent.

---

## 5. Fees and Payment

- **(a)** Fees are set forth in Your order form, AWS Marketplace listing, or written quote from Licensor.
- **(b)** Fees are payable in advance, in U.S. dollars, via AWS Marketplace billing or Stripe invoice, as applicable.
- **(c)** Overdue amounts accrue interest at 1.5% per month or the maximum lawful rate, whichever is lower.
- **(d)** Licensor may adjust fees upon 30 days' written notice for renewal periods.

---

## 6. Subcontractors and Managed Service Providers

If You are a managed service provider or systems integrator, You may deploy the Commercial Edition on behalf of Your end customers, provided:

- **(a)** Each end customer executes an end-user license agreement with terms no less protective of Licensor than this Agreement;
- **(b)** You do not grant end customers rights to the Software source code or to distribute the Software independently;
- **(c)** You remain responsible for Your end customers' compliance with this Agreement.

---

## 7. Intellectual Property

- **(a)** Licensor retains all right, title, and interest in and to the Software, including all intellectual property rights.
- **(b)** No trademark rights are granted. "Data Center Commander," "DCC," "Apex Growth Systems," and related marks are trademarks of Licensor.
- **(c)** You retain all right, title, and interest in Your data and Your derivative works created for internal use under Section 2(d).

---

## 8. Warranty Disclaimer

THE SOFTWARE AND OPEN SOURCE COMPONENTS ARE PROVIDED "AS IS," WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING WITHOUT LIMITATION WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, TITLE, NON-INFRINGEMENT, OR ABSENCE OF DEFECTS. LICENSOR DOES NOT WARRANT THAT THE SOFTWARE WILL BE ERROR-FREE OR UNINTERRUPTED, OR THAT IT WILL MEET YOUR REQUIREMENTS.

---

## 9. Limitation of Liability

TO THE MAXIMUM EXTENT PERMITTED BY APPLICABLE LAW, LICENSOR'S AGGREGATE LIABILITY ARISING OUT OF OR RELATED TO THIS AGREEMENT OR THE SOFTWARE SHALL NOT EXCEED THE AMOUNT YOU PAID TO LICENSOR FOR THE SOFTWARE IN THE TWELVE (12) MONTHS PRECEDING THE CLAIM. IN NO EVENT SHALL LICENSOR BE LIABLE FOR INDIRECT, INCIDENTAL, SPECIAL, CONSEQUENTIAL, OR PUNITIVE DAMAGES, INCLUDING LOST PROFITS, LOST DATA, OR BUSINESS INTERRUPTION, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.

---

## 10. Term and Termination

- **(a)** This Agreement commences on the date of Your first payment or license key activation and continues for the term specified in Your order form.
- **(b)** Either party may terminate this Agreement upon 30 days' written notice if the other party materially breaches and fails to cure within the notice period.
- **(c)** Upon termination, You must cease all use of the Software, destroy all copies in Your possession, and certify compliance in writing upon Licensor's request.
- **(d)** Sections 7, 8, 9, 11, and 12 survive termination.

---

## 11. Indemnification

Licensor will defend, indemnify, and hold harmless You from third-party claims that the Software, as provided by Licensor and used in accordance with this Agreement, infringes a third-party intellectual property right, provided You promptly notify Licensor in writing and grant Licensor sole control of the defense. Licensor's obligation does not apply to claims arising from Your modifications, combination with non-Licensor software, or use outside the scope of this Agreement.

---

## 12. Governing Law and Disputes

- **(a)** This Agreement is governed by the laws of the State of Arizona, United States, without regard to conflict-of-law principles.
- **(b)** The Licensor is a foreign-owned single-member LLC organized in Arizona; disputes may be resolved in the state or federal courts located in Maricopa County, Arizona, and the parties consent to such jurisdiction.
- **(c)** The United Nations Convention on Contracts for the International Sale of Goods (CISG) is expressly excluded.

---

## 13. Export Control

You represent that You are not located in, under the control of, or a national or resident of any country or territory subject to U.S. sanctions or export embargoes. You will not export, re-export, or transfer the Software in violation of U.S. export control laws, including the Export Administration Regulations (EAR), or any applicable EU dual-use regulation.

---

## 14. Entire Agreement

This Agreement, together with Your order form or AWS Marketplace subscription terms, constitutes the entire agreement between the parties regarding the Software and supersedes all prior or contemporaneous understandings. If any provision is held unenforceable, the remaining provisions remain in full force and effect.

---

## 15. Contact

Licensor: Apex Growth Systems LLC  
Contact: aah@a2zsoc.com  
Address: c/o Northwest Registered Agent, Arizona (principal office per Arizona Corporation Commission records)

---

**Community Edition:** The Software remains available under AGPL-3.0 at https://github.com/AAH20/data-center-commander. This Commercial License applies only to executions of a commercial agreement with Licensor.
