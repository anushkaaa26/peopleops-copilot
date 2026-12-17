"""Seed realistic HR policy handbooks for Kaveri Digital Group."""
from __future__ import annotations

from pathlib import Path
from app.config import get_settings

POLICY_METADATA: dict[str, dict[str, str]] = {
    "leave_and_attendance.md": {
        "policy_id": "leave_and_attendance",
        "title": "Leave & Attendance Policy",
        "citation_label": "Leave Policy",
        "owner": "People Operations - Gurugram HQ",
        "effective_date": "2026-04-01",
    },
    "posh_and_code_of_conduct.md": {
        "policy_id": "posh_and_code_of_conduct",
        "title": "POSH & Code of Conduct Policy",
        "citation_label": "POSH & Code of Conduct",
        "owner": "Internal Committee & Legal",
        "effective_date": "2026-04-01",
    },
    "compensation_referral_esop.md": {
        "policy_id": "compensation_referral_esop",
        "title": "Compensation, Referral & ESOP Policy",
        "citation_label": "Compensation & ESOP Policy",
        "owner": "Total Rewards & Finance",
        "effective_date": "2026-04-01",
    },
    "mediclaim_and_benefits.md": {
        "policy_id": "mediclaim_and_benefits",
        "title": "Mediclaim & Employee Benefits Policy",
        "citation_label": "Mediclaim & Benefits",
        "owner": "Total Rewards & People Care",
        "effective_date": "2026-04-01",
    },
    "performance_and_appraisals.md": {
        "policy_id": "performance_and_appraisals",
        "title": "Performance & Appraisals Policy",
        "citation_label": "Performance Policy",
        "owner": "Talent Management & HRBP",
        "effective_date": "2026-04-01",
    },
    "it_and_data_security.md": {
        "policy_id": "it_and_data_security",
        "title": "IT & Data Security Policy",
        "citation_label": "IT & Security Policy",
        "owner": "InfoSec & IT Infrastructure",
        "effective_date": "2026-04-01",
    },
}


POLICY_DOCUMENTS: dict[str, str] = {
    "leave_and_attendance.md": """# Kaveri Digital Group — Leave & Attendance Policy
**Applies to:** All full-time employees across BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026

## §1.1 Scope & Standard Working Hours
Kaveri Digital Group operates on a 5-day workweek (Monday through Friday). Standard working hours at Gurugram HQ and regional hubs are 9:30 AM to 6:30 PM IST (40 hours per week, inclusive of a 60-minute meal break). Core collaboration hours are 11:00 AM to 4:00 PM IST when all team members must be reachable on Slack and Google Meet.

## §1.2 Gurugram HQ Hybrid WFO & Work-From-Anywhere Policy
All employees based in Gurugram HQ (CyberHub Tower B) and Bengaluru/Mumbai hubs follow a **3-day mandatory Work From Office (WFO)** schedule each week. Tuesday, Wednesday, and Thursday are designated core in-office collaboration days; Monday and Friday may be worked remotely with team alignment. Additionally, confirmed employees receive up to **15 working days per calendar year of Work From Anywhere (WFA)** within India, subject to manager approval 7 days in advance. International remote work is not permitted due to tax and DPDP compliance.

## §2.1 Casual Leave (CL)
Employees are entitled to **12 days of Casual Leave per calendar year**, credited at 1 day per completed month. Casual Leave is intended for short personal errands or unplanned family needs and may not exceed **3 consecutive working days** at a stretch without skip-level manager approval. Unused Casual Leave does not carry forward and lapses on December 31 each year.

## §2.2 Sick Leave (SL)
Employees receive **12 days of Sick Leave per calendar year**, credited upfront on January 1 (or pro-rated upon joining) and available from Day 1 of employment. Any Sick Leave exceeding **3 consecutive working days** requires a registered medical practitioner's fitness/prescription certificate uploaded on the HRMS portal within 48 hours of return. Unused Sick Leave does not carry forward or encash.

## §2.3 Earned / Privilege Leave (EL)
Employees accrue **18 days of Earned Leave (EL) per year** (1.5 days per month of active service). EL can be availed after completion of the 6-month probation period (though accrued from Day 1). Unused EL can be carried forward up to a maximum accumulation cap of **45 days**. Any EL balance exceeding 30 days at year-end, or accumulated balance up to 45 days upon separation, is encashable at the employee's Basic Salary daily rate. Planned EL of 5 or more days must be applied at least 14 calendar days in advance.

## §2.4 Maternity, Paternity & Adoption Leave
In accordance with the Maternity Benefit (Amendment) Act, 2017, eligible women employees receive **26 weeks (182 calendar days) of fully paid Maternity Leave** for the first two surviving children (and 12 weeks for the third or subsequent child). Up to 8 weeks may be taken prior to the expected delivery date. Employees legally adopting a child under 3 months of age or commissioning mothers receive **12 weeks of paid Adoption Leave**.
Fathers and secondary caregivers are eligible for **15 working days of paid Paternity Leave**, which must be availed within 6 months of the child's birth or adoption placement.

## §2.5 Bereavement, Marriage & Menstrual Wellness Leave
- **Bereavement Leave:** Up to **5 working days** of paid leave on the demise of an immediate family member (spouse, child, parent, parent-in-law, sibling, or grandparent).
- **Marriage Leave:** **5 working days** of paid leave for an employee's own wedding, available once during tenure at Kaveri Digital Group.
- **Menstrual & Wellness Leave:** Women and menstruating employees may avail **1 day of paid Wellness Leave per calendar month** (up to 12 days/year, non-cumulative, no medical certificate required).

## §3.1 Public Holidays & Attendance Regularization
Kaveri Digital Group observes **10 fixed public holidays** (including Republic Day, Holi, Independence Day, Gandhi Jayanti, Diwali, and Christmas) plus **2 Restricted Optional Holidays** per year chosen from the regional holiday list. On WFO days, badge tap-in or HRMS biometric check-in must be recorded by 10:30 AM IST; missed punches must be regularized within 5 working days.
""",
    "posh_and_code_of_conduct.md": """# Kaveri Digital Group — POSH & Code of Conduct Policy
**Applies to:** BazaarX, LogiFlow, BrandCraft (all employees, interns, contractors, vendors) | **Effective:** April 1, 2026

## §1.1 Zero-Tolerance Commitment & Scope
Kaveri Digital Group is committed to a safe, respectful, and inclusive workplace strictly compliant with the **Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013 (POSH Act)**. Our POSH protection is gender-neutral in spirit for internal policy while honoring statutory protections under the Act. It covers all physical premises (Gurugram CyberHub HQ, LogiFlow fulfillment warehouses, regional offices), company-sponsored offsites, business travel, cab transit, and all digital channels (Slack, email, WhatsApp work groups, and video calls).

## §1.2 Internal Committee (IC) & Reporting Channels
Kaveri Digital Group maintains a duly constituted **Internal Committee (IC)** consisting of a Senior Woman Leader as Presiding Officer, at least two internal employee members committed to employee welfare, and one external member from an NGO/legal background specializing in workplace harassment law.
Complaints can be filed confidentially through:
- Dedicated IC Email: `ic@kaveridigital.in`
- Anonymous Ethics & POSH Portal on the intranet (`ethics.kaveridigital.internal`)
- Direct written submission to any IC member or the Chief People Officer.

## §2.1 Complaint Filing & Statutory Timelines
An aggrieved person may submit a written complaint within **3 months** of the date of the last incident (extendable by another 3 months by the IC for valid reasons).
- Upon receipt, the IC sends a notice to the respondent within **7 working days** and invites a written response within **10 working days**.
- Conciliation may be explored only at the explicit written request of the complainant (never involving monetary settlement).
- The IC completes its inquiry within **90 days** and submits findings to management within 10 days thereafter.
- Management implements disciplinary action within **60 days** of receiving the IC recommendations.

## §2.2 Interim Relief, Confidentiality & Non-Retaliation
During a pending inquiry, the complainant may request interim relief including **paid leave up to 3 months** (over and above normal leave balance), temporary team/reporting line transfer, or restraining instructions against the respondent.
Under **Section 16 of the POSH Act**, strict confidentiality is mandatory: disclosing the identity of the complainant, respondent, witnesses, or inquiry proceedings carries disciplinary termination and statutory penalty starting at ₹5,000. Any retaliation against a complainant or witness is grounds for immediate termination for cause.

## §3.1 Conflict of Interest, Moonlighting & Gifts
Employees must dedicate full professional focus to Kaveri Digital Group and are prohibited from **moonlighting**, holding secondary employment, or consulting for competing e-commerce, logistics, or SaaS companies without prior written disclosure and approval from Legal and People Ops.
Employees and family members must not accept gifts, hospitality, or kickbacks from vendors, sellers, or logistics partners exceeding **₹2,500 in aggregate value** in any financial year. Any gift above ₹2,500 must be politely declined or surrendered to People Ops.

## §3.2 Workplace Respect, Anti-Bribery & Alcohol Policy
Discrimination based on gender, caste, religion, region, sexual orientation, disability, or age is strictly prohibited. Kaveri Digital Group enforces zero tolerance for bribery or facilitation payments across LogiFlow carrier/customs operations and BazaarX merchant onboarding. Consumption of alcohol or controlled substances on office premises or during working hours is prohibited except at formally HR-approved offsites with responsible limits.
""",
    "compensation_referral_esop.md": """# Kaveri Digital Group — Compensation, Referral & ESOP Policy
**Applies to:** BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026

## §1.1 Salary Structure & Payroll Cycle
Total Cost to Company (CTC) at Kaveri Digital Group comprises Fixed Pay (Basic Salary at 40% of Fixed, HRA at 20% of Fixed, Special Allowance, and Statutory Employer Provident Fund contribution at 12% of Basic or statutory wage ceiling) plus applicable Variable Bonus.
Gratuity is payable in accordance with the Payment of Gratuity Act, 1972 upon completion of **5 continuous years** of service. Monthly salaries are credited via NEFT/IMPS on the **last working day of each calendar month**. Payslips and Form 16 are accessible via the HRMS portal.

## §1.2 Variable Pay & Annual Performance Bonus
Roles at Level L3 and above carry an annual performance-linked variable component (10% to 25% of CTC based on level). Annual bonuses are disbursed in the **April payroll** following fiscal year close, calculated using:
`Bonus Payout = Target Bonus × Company OKR Multiplier (0.8x to 1.3x) × Individual Performance Multiplier`.
Employees joining on or before September 30 are eligible for pro-rated bonus; employees on notice or serving a PIP on the payout date are ineligible.

## §2.1 Employee Referral Bonus Program
Kaveri Digital Group rewards employees for referring high-caliber talent across open requisitions:
- **L1 – L3 (Associate / Engineer / Analyst):** ₹30,000 gross referral bonus
- **L4 – L5 (Senior / Lead / Staff / Manager):** ₹60,000 gross referral bonus
- **L6+ (Principal / Director / VP):** ₹1,00,000 gross referral bonus
- **Diversity Booster:** An additional **50% bonus uplift** applies when a referred woman or underrepresented engineering/product leader is hired into L3+ technical or leadership roles.
**Payout Schedule:** 50% is paid upon completion of **30 days** from the hire's joining date, and the remaining 50% upon **90-day / probation milestone confirmation**. People Ops, Talent Acquisition, and direct hiring managers for the requisition are ineligible for referral payouts on their own team requisitions.

## §2.2 Employee Stock Option Plan (ESOP 2022)
Full-time employees at Level L4 and above (and high-potential L3 engineers/PMs via retention grants) are eligible for ESOPs under the **Kaveri Digital ESOP 2022 Plan**:
- **Vesting Schedule:** **4-year total vesting** with a mandatory **1-year cliff (25% vests on the 1st work anniversary)**, followed by **quarterly vesting of 6.25% per quarter** over the remaining 36 months.
- **Exercise Price:** Set at Fair Market Value (FMV) determined by an independent SEBI-registered merchant banker on the grant date.
- **Post-Separation Exercise Window:** Employees who resign voluntarily in good standing have **12 months** from their last working day to exercise vested options; employees terminated for cause forfeit all unvested and unexercised options immediately.
- **Liquidity Events:** Annual company-sponsored ESOP buyback windows may be announced by the Board subject to profitability and cash-flow milestones.

## §3.1 Reimbursements, Relocation & Meal Benefits
- **Home Broadband Reimbursement:** Confirmed hybrid employees may claim up to **₹1,500 per month** against GST-compliant internet bills.
- **Relocation Support:** Outstation hires relocating more than 100 km to Gurugram HQ or Bengaluru hub receive up to **₹75,000** against actual travel, packers-and-movers, and 15-day temporary stay receipts (subject to a **12-month clawback** if the employee resigns voluntarily within 1 year).
- **Meal & Commute Card:** Employees may opt into the Pluxee/Sodexo tax-exempt meal wallet of **₹2,200 per month** deducted within their Special Allowance bucket.
""",
    "mediclaim_and_benefits.md": """# Kaveri Digital Group — Mediclaim & Employee Benefits Policy
**Applies to:** All full-time employees across BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026

## §1.1 Group Medical Insurance (GMC) Base Coverage
Every full-time employee is enrolled from Day 1 in Kaveri Digital Group's **₹7,00,000 Group Medical Insurance (GMC)** family floater plan administered via Plum / ICICI Lombard.
- **Covered Dependents:** Employee, legally wedded spouse, up to 2 dependent children (up to age 25), and **up to 2 parents or parents-in-law** (selected during annual enrollment window).
- **Co-pay Rules:** **0% co-pay** for employee, spouse, and children; **10% co-pay** applies on claims for parents/in-laws.
- **Waiting Periods & Pre-existing Diseases:** Pre-existing diseases (PED) and 30-day/first-year waiting periods are **waived from Day 1**.
- **Maternity Sub-Limit:** Covered up to **₹75,000 for normal delivery** and **₹1,00,000 for C-section**, plus newborn baby coverage from Day 1. Room rent is capped at single private AC room (1% of sum insured for normal, 2% for ICU).

## §1.2 Voluntary Top-Up Insurance & OPD Wallet
Employees may purchase a **Voluntary Super Top-Up** of ₹5,00,000, ₹10,00,000, or ₹15,00,000 at corporate-discounted premiums during the April enrollment window.
Additionally, every employee receives an **Annual OPD, Dental & Diagnostics Wallet of ₹12,000/year** via Loop Health covering doctor consultations, blood tests, prescription pharmacy bills, dental checkups, and annual preventive health screenings for the employee and enrolled dependents.

## §2.1 Group Term Life (GTL) & Personal Accident (GPA)
- **Group Term Life Insurance (GTL):** Company-sponsored coverage equal to **3× Annual Fixed CTC** (subject to a minimum floor of **₹30,00,000** and maximum of ₹3,00,00,000), payable to the nominated beneficiary in the event of untimely demise.
- **Group Personal Accident (GPA):** Coverage of **₹25,00,000** for accidental death, permanent total disability, or permanent partial disability on a 24×7 worldwide basis.

## §2.2 Mental Health, Fitness & Learning Stipend
- **Mental Wellbeing (EAP):** Up to **6 free, confidential 1-on-1 counseling sessions per year** with licensed psychologists via YourDOST / MindPeers for employees and immediate family members.
- **Fitness & Wellness Subsidy:** Up to **₹1,500 per month** reimbursement for Cult.fit, gym memberships, yoga, or sports club subscriptions.
- **Learning & Development Budget:** **₹18,000 per financial year** for technical certifications, Coursera/Udemy/Reforge courses, professional books, or industry conferences approved by the reporting manager.

## §3.1 Cashless Hospitalization & Reimbursement Claims
Cashless hospitalization is available across **10,500+ network hospitals** across India using the digital e-card in the Plum app (notify insurer 48 hours prior for planned admissions, or within 24 hours for emergencies). For non-network hospitals, original itemized bills, discharge summary, and diagnostic reports must be uploaded within **30 days of hospital discharge**.
""",
    "performance_and_appraisals.md": """# Kaveri Digital Group — Performance & Appraisals Policy
**Applies to:** BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026

## §1.1 Performance Review Cycle & Continuous Feedback
Kaveri Digital Group operates on an **April 1 – March 31 fiscal appraisal cycle**:
- **Q1 (April):** Annual goal / OKR setting between employee and manager.
- **Mid-Year Check-in (October):** Formal mid-year progress review, calibration check, and developmental feedback (no mandatory rating lock, though rating-5 exceptions may be nominated for mid-cycle promotion).
- **Annual Appraisal (March – April):** Self-review, 360-degree peer feedback (minimum 3 peers), manager evaluation, and entity calibration across BazaarX, LogiFlow, and BrandCraft.
Managers are expected to hold structured **bi-weekly 1:1 check-ins** with every direct report.

## §1.2 5-Point Rating Scale
Employees are evaluated on both **Outcome Impact (70%)** and **Kaveri Leadership & Collaboration Values (30%)** on a 5-point scale:
- **5 — Exceptional Impact:** Consistently transforms team outcomes and operates visibly at the next band level (~10% calibration benchmark).
- **4 — Exceeds Expectations:** Regularly delivers above role goals with high ownership (~25%).
- **3 — Consistently Meets Expectations:** Solid, dependable delivery meeting all role benchmarks (~55%).
- **2 — Needs Improvement:** Partial goal miss requiring structured coaching (~7%).
- **1 — Unsatisfactory:** Significant sustained underperformance (~3%).

## §2.1 Probation, Confirmation & Notice Period
All full-time hires serve a **6-month (180-day) probation period** with a milestone check-in at Day 90 and formal confirmation review at Day 150. Probation may be extended once by up to 90 days if performance concerns exist.
- **Notice Period during Probation:** **30 calendar days** on either side.
- **Notice Period Post-Confirmation:** **60 calendar days** for Levels L1–L4, and **90 calendar days** for Levels L5 and above (Director/Principal/VP). Buyout of notice shortfall is strictly at mutual written discretion of the Business Unit Head and HRBP.

## §2.2 Promotions & Merit Salary Revisions
Annual merit increments and promotion letters take effect on **April 1** (paid retroactively if calibration concludes in late April). To be eligible for promotion, an employee must have completed at least **12 months in their current level** and achieved an annual rating of **4 or 5** (or two consecutive ratings of 3+ with demonstrated scope expansion in exceptional cases). Only employees rated **5 (Exceptional Impact)** are eligible for the October mid-cycle promotion window.

## §3.1 Performance Improvement Plan (PIP) & Rating Appeals
Employees receiving a rating of **1** or **2** are placed on a structured **60-day Performance Improvement Plan (PIP)** co-authored by the manager and HRBP, featuring clear weekly measurable deliverables and weekly documented check-ins. Successfully passing a PIP restores good standing; failing to meet milestones results in separation with standard severance/notice terms.
An employee who believes their appraisal rating is factually unfair may submit a formal written **Rating Appeal to their HRBP within 10 working days** of rating release for independent review by the Skip-Level Leader and People Ops Head.

## §3.2 Internal Job Postings (IJP) & Cross-Entity Mobility
Kaveri Digital Group encourages career mobility across **BazaarX, LogiFlow, and BrandCraft**. Confirmed employees with **at least 12 months tenure** in their current role and a latest rating of **3 or higher** may apply openly to any Internal Job Posting (IJP). Current managers cannot block an internal interview; transition timelines are capped at **45 days** post-offer acceptance.
""",
    "it_and_data_security.md": """# Kaveri Digital Group — IT & Data Security Policy
**Applies to:** All employees, interns, and contractors across BazaarX, LogiFlow, BrandCraft | **Effective:** April 1, 2026

## §1.1 Laptop Provisioning, Asset Custody & BYOD Rules
On Day 1, IT provisions every full-time employee with a corporate-managed laptop (**MacBook Pro M3** for Engineering/Product/Design or **Lenovo ThinkPad** for Operations/Finance/Growth) enrolled in Jamf/Intune MDM with full-disk encryption (FileVault/BitLocker) enabled.
- **Personal Device Restriction (BYOD):** Storing source code, BazaarX merchant data, LogiFlow shipment manifests, or employee/customer PII on personal laptops, USB flash drives, or personal cloud drives (personal Google Drive/Dropbox) is strictly prohibited.
- **Asset Return:** All company laptops, YubiKeys, and CyberHub access badges must be returned to IT on the employee's last working day prior to Full & Final (FnF) settlement release.

## §1.2 Passwords, MFA & Zero-Trust VPN Access
- **Single Sign-On & MFA:** Okta SSO with **phishing-resistant Multi-Factor Authentication (MFA)** (authenticator app or YubiKey hardware token) is mandatory for Google Workspace, GitHub, AWS, GCP, Slack, and HRMS. SMS-only OTP is not permitted for production infrastructure.
- **VPN & Database Access:** Production VPCs, internal analytics warehouses, and admin panels require active **Cloudflare Zero Trust / WireGuard VPN** connection and role-based least-privilege approval via IT ticket. Credentials and API keys must never be hardcoded in Git repositories.

## §2.1 Acceptable Use of Generative AI & LLM Tools
Employees are encouraged to use enterprise AI productivity tools responsibly while safeguarding company IP and personal data:
- **Approved Tools:** Only enterprise-contracted AI systems with zero-data-retention guarantees (such as **PeopleOps Copilot**, approved Vertex AI / Gemini Enterprise endpoints, and GitHub Copilot Business) may be used for work tasks.
- **Prohibited Input:** Employees must **never paste raw PII** (PAN numbers, Aadhaar numbers, personal phone numbers, bank account details, employee salaries/CTC), customer payment data, unredacted candidate resumes, proprietary pricing algorithms, or API secrets into public consumer chatbots (free ChatGPT, unapproved web tools).
- **Mandatory Guardrails:** Any internal AI copilot processing HR or customer text must apply automated **PII Redaction** before LLM inference and maintain tamper-evident audit logs.

## §2.2 Data Classification & DPDP Act 2023 Compliance
All Kaveri Digital Group data is classified into four tiers: **Public**, **Internal**, **Confidential**, and **Restricted PII**. In strict compliance with India's **Digital Personal Data Protection Act, 2023 (DPDP Act)**:
- Employee and customer personal data must be collected only for lawful, consented purposes with minimal retention.
- All Restricted PII must be encrypted at rest (**AES-256**) and in transit (**TLS 1.3**), and masked in non-production staging environments and analytical outputs unless explicit RBAC authorization exists.

## §3.1 Security Incident Reporting & Lost Device Protocol
If a corporate laptop or mobile device is lost/stolen, or if an employee clicks a suspected phishing link or detects unauthorized data access, they must report it **within 2 hours** to `infosec@kaveridigital.in` and Slack `#it-sec-incidents`. InfoSec immediately initiates remote MDM lock/wipe and rotates active SSO sessions. Timely self-reporting of accidental mistakes is non-punitive.
""",
}


def seed_policies(force: bool = False) -> list[Path]:
    """Write the 6 Kaveri Digital Group policy markdown handbooks to disk."""
    settings = get_settings()
    settings.policies_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, content in POLICY_DOCUMENTS.items():
        path = settings.policies_dir / filename
        if force or not path.exists():
            path.write_text(content.strip() + "\n", encoding="utf-8")
        written.append(path)
    return written
