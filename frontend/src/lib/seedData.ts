// Auto-generated static seed bundle for standalone Vercel serverless execution.
/* eslint-disable @typescript-eslint/no-explicit-any */

export interface SeedPolicyDoc {
  filename: string;
  policy_id: string;
  title: string;
  citation_label: string;
  owner: string;
  effective_date: string;
  content: string;
}

export const SEED_POLICIES: SeedPolicyDoc[] = [
  {
    "policy_id": "compensation_referral_esop",
    "title": "Compensation, Referral & ESOP Policy",
    "citation_label": "Compensation & ESOP Policy",
    "owner": "Total Rewards & Finance",
    "effective_date": "2026-04-01",
    "filename": "compensation_referral_esop.md",
    "content": "# Kaveri Digital Group \u2014 Compensation, Referral & ESOP Policy\n**Applies to:** BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026\n\n## \u00a71.1 Salary Structure & Payroll Cycle\nTotal Cost to Company (CTC) at Kaveri Digital Group comprises Fixed Pay (Basic Salary at 40% of Fixed, HRA at 20% of Fixed, Special Allowance, and Statutory Employer Provident Fund contribution at 12% of Basic or statutory wage ceiling) plus applicable Variable Bonus.\nGratuity is payable in accordance with the Payment of Gratuity Act, 1972 upon completion of **5 continuous years** of service. Monthly salaries are credited via NEFT/IMPS on the **last working day of each calendar month**. Payslips and Form 16 are accessible via the HRMS portal.\n\n## \u00a71.2 Variable Pay & Annual Performance Bonus\nRoles at Level L3 and above carry an annual performance-linked variable component (10% to 25% of CTC based on level). Annual bonuses are disbursed in the **April payroll** following fiscal year close, calculated using:\n`Bonus Payout = Target Bonus \u00d7 Company OKR Multiplier (0.8x to 1.3x) \u00d7 Individual Performance Multiplier`.\nEmployees joining on or before September 30 are eligible for pro-rated bonus; employees on notice or serving a PIP on the payout date are ineligible.\n\n## \u00a72.1 Employee Referral Bonus Program\nKaveri Digital Group rewards employees for referring high-caliber talent across open requisitions:\n- **L1 \u2013 L3 (Associate / Engineer / Analyst):** \u20b930,000 gross referral bonus\n- **L4 \u2013 L5 (Senior / Lead / Staff / Manager):** \u20b960,000 gross referral bonus\n- **L6+ (Principal / Director / VP):** \u20b91,00,000 gross referral bonus\n- **Diversity Booster:** An additional **50% bonus uplift** applies when a referred woman or underrepresented engineering/product leader is hired into L3+ technical or leadership roles.\n**Payout Schedule:** 50% is paid upon completion of **30 days** from the hire's joining date, and the remaining 50% upon **90-day / probation milestone confirmation**. People Ops, Talent Acquisition, and direct hiring managers for the requisition are ineligible for referral payouts on their own team requisitions.\n\n## \u00a72.2 Employee Stock Option Plan (ESOP 2022)\nFull-time employees at Level L4 and above (and high-potential L3 engineers/PMs via retention grants) are eligible for ESOPs under the **Kaveri Digital ESOP 2022 Plan**:\n- **Vesting Schedule:** **4-year total vesting** with a mandatory **1-year cliff (25% vests on the 1st work anniversary)**, followed by **quarterly vesting of 6.25% per quarter** over the remaining 36 months.\n- **Exercise Price:** Set at Fair Market Value (FMV) determined by an independent SEBI-registered merchant banker on the grant date.\n- **Post-Separation Exercise Window:** Employees who resign voluntarily in good standing have **12 months** from their last working day to exercise vested options; employees terminated for cause forfeit all unvested and unexercised options immediately.\n- **Liquidity Events:** Annual company-sponsored ESOP buyback windows may be announced by the Board subject to profitability and cash-flow milestones.\n\n## \u00a73.1 Reimbursements, Relocation & Meal Benefits\n- **Home Broadband Reimbursement:** Confirmed hybrid employees may claim up to **\u20b91,500 per month** against GST-compliant internet bills.\n- **Relocation Support:** Outstation hires relocating more than 100 km to Gurugram HQ or Bengaluru hub receive up to **\u20b975,000** against actual travel, packers-and-movers, and 15-day temporary stay receipts (subject to a **12-month clawback** if the employee resigns voluntarily within 1 year).\n- **Meal & Commute Card:** Employees may opt into the Pluxee/Sodexo tax-exempt meal wallet of **\u20b92,200 per month** deducted within their Special Allowance bucket.\n"
  },
  {
    "policy_id": "it_and_data_security",
    "title": "IT & Data Security Policy",
    "citation_label": "IT & Security Policy",
    "owner": "InfoSec & IT Infrastructure",
    "effective_date": "2026-04-01",
    "filename": "it_and_data_security.md",
    "content": "# Kaveri Digital Group \u2014 IT & Data Security Policy\n**Applies to:** All employees, interns, and contractors across BazaarX, LogiFlow, BrandCraft | **Effective:** April 1, 2026\n\n## \u00a71.1 Laptop Provisioning, Asset Custody & BYOD Rules\nOn Day 1, IT provisions every full-time employee with a corporate-managed laptop (**MacBook Pro M3** for Engineering/Product/Design or **Lenovo ThinkPad** for Operations/Finance/Growth) enrolled in Jamf/Intune MDM with full-disk encryption (FileVault/BitLocker) enabled.\n- **Personal Device Restriction (BYOD):** Storing source code, BazaarX merchant data, LogiFlow shipment manifests, or employee/customer PII on personal laptops, USB flash drives, or personal cloud drives (personal Google Drive/Dropbox) is strictly prohibited.\n- **Asset Return:** All company laptops, YubiKeys, and CyberHub access badges must be returned to IT on the employee's last working day prior to Full & Final (FnF) settlement release.\n\n## \u00a71.2 Passwords, MFA & Zero-Trust VPN Access\n- **Single Sign-On & MFA:** Okta SSO with **phishing-resistant Multi-Factor Authentication (MFA)** (authenticator app or YubiKey hardware token) is mandatory for Google Workspace, GitHub, AWS, GCP, Slack, and HRMS. SMS-only OTP is not permitted for production infrastructure.\n- **VPN & Database Access:** Production VPCs, internal analytics warehouses, and admin panels require active **Cloudflare Zero Trust / WireGuard VPN** connection and role-based least-privilege approval via IT ticket. Credentials and API keys must never be hardcoded in Git repositories.\n\n## \u00a72.1 Acceptable Use of Generative AI & LLM Tools\nEmployees are encouraged to use enterprise AI productivity tools responsibly while safeguarding company IP and personal data:\n- **Approved Tools:** Only enterprise-contracted AI systems with zero-data-retention guarantees (such as **PeopleOps Copilot**, approved Vertex AI / Gemini Enterprise endpoints, and GitHub Copilot Business) may be used for work tasks.\n- **Prohibited Input:** Employees must **never paste raw PII** (PAN numbers, Aadhaar numbers, personal phone numbers, bank account details, employee salaries/CTC), customer payment data, unredacted candidate resumes, proprietary pricing algorithms, or API secrets into public consumer chatbots (free ChatGPT, unapproved web tools).\n- **Mandatory Guardrails:** Any internal AI copilot processing HR or customer text must apply automated **PII Redaction** before LLM inference and maintain tamper-evident audit logs.\n\n## \u00a72.2 Data Classification & DPDP Act 2023 Compliance\nAll Kaveri Digital Group data is classified into four tiers: **Public**, **Internal**, **Confidential**, and **Restricted PII**. In strict compliance with India's **Digital Personal Data Protection Act, 2023 (DPDP Act)**:\n- Employee and customer personal data must be collected only for lawful, consented purposes with minimal retention.\n- All Restricted PII must be encrypted at rest (**AES-256**) and in transit (**TLS 1.3**), and masked in non-production staging environments and analytical outputs unless explicit RBAC authorization exists.\n\n## \u00a73.1 Security Incident Reporting & Lost Device Protocol\nIf a corporate laptop or mobile device is lost/stolen, or if an employee clicks a suspected phishing link or detects unauthorized data access, they must report it **within 2 hours** to `infosec@kaveridigital.in` and Slack `#it-sec-incidents`. InfoSec immediately initiates remote MDM lock/wipe and rotates active SSO sessions. Timely self-reporting of accidental mistakes is non-punitive.\n"
  },
  {
    "policy_id": "leave_and_attendance",
    "title": "Leave & Attendance Policy",
    "citation_label": "Leave Policy",
    "owner": "People Operations - Gurugram HQ",
    "effective_date": "2026-04-01",
    "filename": "leave_and_attendance.md",
    "content": "# Kaveri Digital Group \u2014 Leave & Attendance Policy\n**Applies to:** All full-time employees across BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026\n\n## \u00a71.1 Scope & Standard Working Hours\nKaveri Digital Group operates on a 5-day workweek (Monday through Friday). Standard working hours at Gurugram HQ and regional hubs are 9:30 AM to 6:30 PM IST (40 hours per week, inclusive of a 60-minute meal break). Core collaboration hours are 11:00 AM to 4:00 PM IST when all team members must be reachable on Slack and Google Meet.\n\n## \u00a71.2 Gurugram HQ Hybrid WFO & Work-From-Anywhere Policy\nAll employees based in Gurugram HQ (CyberHub Tower B) and Bengaluru/Mumbai hubs follow a **3-day mandatory Work From Office (WFO)** schedule each week. Tuesday, Wednesday, and Thursday are designated core in-office collaboration days; Monday and Friday may be worked remotely with team alignment. Additionally, confirmed employees receive up to **15 working days per calendar year of Work From Anywhere (WFA)** within India, subject to manager approval 7 days in advance. International remote work is not permitted due to tax and DPDP compliance.\n\n## \u00a72.1 Casual Leave (CL)\nEmployees are entitled to **12 days of Casual Leave per calendar year**, credited at 1 day per completed month. Casual Leave is intended for short personal errands or unplanned family needs and may not exceed **3 consecutive working days** at a stretch without skip-level manager approval. Unused Casual Leave does not carry forward and lapses on December 31 each year.\n\n## \u00a72.2 Sick Leave (SL)\nEmployees receive **12 days of Sick Leave per calendar year**, credited upfront on January 1 (or pro-rated upon joining) and available from Day 1 of employment. Any Sick Leave exceeding **3 consecutive working days** requires a registered medical practitioner's fitness/prescription certificate uploaded on the HRMS portal within 48 hours of return. Unused Sick Leave does not carry forward or encash.\n\n## \u00a72.3 Earned / Privilege Leave (EL)\nEmployees accrue **18 days of Earned Leave (EL) per year** (1.5 days per month of active service). EL can be availed after completion of the 6-month probation period (though accrued from Day 1). Unused EL can be carried forward up to a maximum accumulation cap of **45 days**. Any EL balance exceeding 30 days at year-end, or accumulated balance up to 45 days upon separation, is encashable at the employee's Basic Salary daily rate. Planned EL of 5 or more days must be applied at least 14 calendar days in advance.\n\n## \u00a72.4 Maternity, Paternity & Adoption Leave\nIn accordance with the Maternity Benefit (Amendment) Act, 2017, eligible women employees receive **26 weeks (182 calendar days) of fully paid Maternity Leave** for the first two surviving children (and 12 weeks for the third or subsequent child). Up to 8 weeks may be taken prior to the expected delivery date. Employees legally adopting a child under 3 months of age or commissioning mothers receive **12 weeks of paid Adoption Leave**.\nFathers and secondary caregivers are eligible for **15 working days of paid Paternity Leave**, which must be availed within 6 months of the child's birth or adoption placement.\n\n## \u00a72.5 Bereavement, Marriage & Menstrual Wellness Leave\n- **Bereavement Leave:** Up to **5 working days** of paid leave on the demise of an immediate family member (spouse, child, parent, parent-in-law, sibling, or grandparent).\n- **Marriage Leave:** **5 working days** of paid leave for an employee's own wedding, available once during tenure at Kaveri Digital Group.\n- **Menstrual & Wellness Leave:** Women and menstruating employees may avail **1 day of paid Wellness Leave per calendar month** (up to 12 days/year, non-cumulative, no medical certificate required).\n\n## \u00a73.1 Public Holidays & Attendance Regularization\nKaveri Digital Group observes **10 fixed public holidays** (including Republic Day, Holi, Independence Day, Gandhi Jayanti, Diwali, and Christmas) plus **2 Restricted Optional Holidays** per year chosen from the regional holiday list. On WFO days, badge tap-in or HRMS biometric check-in must be recorded by 10:30 AM IST; missed punches must be regularized within 5 working days.\n\n## \u00a73.2 Monsoon & Air-Quality Emergency WFH\nDuring severe AQI (>400) or red-alert monsoon advisories in Delhi NCR / Gurugram, employees may work remotely for up to 5 consecutive days without consuming WFA quota, upon Slack notification to their manager.\n"
  },
  {
    "policy_id": "mediclaim_and_benefits",
    "title": "Mediclaim & Employee Benefits Policy",
    "citation_label": "Mediclaim & Benefits",
    "owner": "Total Rewards & People Care",
    "effective_date": "2026-04-01",
    "filename": "mediclaim_and_benefits.md",
    "content": "# Kaveri Digital Group \u2014 Mediclaim & Employee Benefits Policy\n**Applies to:** All full-time employees across BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026\n\n## \u00a71.1 Group Medical Insurance (GMC) Base Coverage\nEvery full-time employee is enrolled from Day 1 in Kaveri Digital Group's **\u20b97,00,000 Group Medical Insurance (GMC)** family floater plan administered via Plum / ICICI Lombard.\n- **Covered Dependents:** Employee, legally wedded spouse, up to 2 dependent children (up to age 25), and **up to 2 parents or parents-in-law** (selected during annual enrollment window).\n- **Co-pay Rules:** **0% co-pay** for employee, spouse, and children; **10% co-pay** applies on claims for parents/in-laws.\n- **Waiting Periods & Pre-existing Diseases:** Pre-existing diseases (PED) and 30-day/first-year waiting periods are **waived from Day 1**.\n- **Maternity Sub-Limit:** Covered up to **\u20b975,000 for normal delivery** and **\u20b91,00,000 for C-section**, plus newborn baby coverage from Day 1. Room rent is capped at single private AC room (1% of sum insured for normal, 2% for ICU).\n\n## \u00a71.2 Voluntary Top-Up Insurance & OPD Wallet\nEmployees may purchase a **Voluntary Super Top-Up** of \u20b95,00,000, \u20b910,00,000, or \u20b915,00,000 at corporate-discounted premiums during the April enrollment window.\nAdditionally, every employee receives an **Annual OPD, Dental & Diagnostics Wallet of \u20b912,000/year** via Loop Health covering doctor consultations, blood tests, prescription pharmacy bills, dental checkups, and annual preventive health screenings for the employee and enrolled dependents.\n\n## \u00a72.1 Group Term Life (GTL) & Personal Accident (GPA)\n- **Group Term Life Insurance (GTL):** Company-sponsored coverage equal to **3\u00d7 Annual Fixed CTC** (subject to a minimum floor of **\u20b930,00,000** and maximum of \u20b93,00,00,000), payable to the nominated beneficiary in the event of untimely demise.\n- **Group Personal Accident (GPA):** Coverage of **\u20b925,00,000** for accidental death, permanent total disability, or permanent partial disability on a 24\u00d77 worldwide basis.\n\n## \u00a72.2 Mental Health, Fitness & Learning Stipend\n- **Mental Wellbeing (EAP):** Up to **6 free, confidential 1-on-1 counseling sessions per year** with licensed psychologists via YourDOST / MindPeers for employees and immediate family members.\n- **Fitness & Wellness Subsidy:** Up to **\u20b91,500 per month** reimbursement for Cult.fit, gym memberships, yoga, or sports club subscriptions.\n- **Learning & Development Budget:** **\u20b918,000 per financial year** for technical certifications, Coursera/Udemy/Reforge courses, professional books, or industry conferences approved by the reporting manager.\n\n## \u00a73.1 Cashless Hospitalization & Reimbursement Claims\nCashless hospitalization is available across **10,500+ network hospitals** across India using the digital e-card in the Plum app (notify insurer 48 hours prior for planned admissions, or within 24 hours for emergencies). For non-network hospitals, original itemized bills, discharge summary, and diagnostic reports must be uploaded within **30 days of hospital discharge**.\n"
  },
  {
    "policy_id": "performance_and_appraisals",
    "title": "Performance & Appraisals Policy",
    "citation_label": "Performance Policy",
    "owner": "Talent Management & HRBP",
    "effective_date": "2026-04-01",
    "filename": "performance_and_appraisals.md",
    "content": "# Kaveri Digital Group \u2014 Performance & Appraisals Policy\n**Applies to:** BazaarX, LogiFlow, and BrandCraft | **Effective:** April 1, 2026\n\n## \u00a71.1 Performance Review Cycle & Continuous Feedback\nKaveri Digital Group operates on an **April 1 \u2013 March 31 fiscal appraisal cycle**:\n- **Q1 (April):** Annual goal / OKR setting between employee and manager.\n- **Mid-Year Check-in (October):** Formal mid-year progress review, calibration check, and developmental feedback (no mandatory rating lock, though rating-5 exceptions may be nominated for mid-cycle promotion).\n- **Annual Appraisal (March \u2013 April):** Self-review, 360-degree peer feedback (minimum 3 peers), manager evaluation, and entity calibration across BazaarX, LogiFlow, and BrandCraft.\nManagers are expected to hold structured **bi-weekly 1:1 check-ins** with every direct report.\n\n## \u00a71.2 5-Point Rating Scale\nEmployees are evaluated on both **Outcome Impact (70%)** and **Kaveri Leadership & Collaboration Values (30%)** on a 5-point scale:\n- **5 \u2014 Exceptional Impact:** Consistently transforms team outcomes and operates visibly at the next band level (~10% calibration benchmark).\n- **4 \u2014 Exceeds Expectations:** Regularly delivers above role goals with high ownership (~25%).\n- **3 \u2014 Consistently Meets Expectations:** Solid, dependable delivery meeting all role benchmarks (~55%).\n- **2 \u2014 Needs Improvement:** Partial goal miss requiring structured coaching (~7%).\n- **1 \u2014 Unsatisfactory:** Significant sustained underperformance (~3%).\n\n## \u00a72.1 Probation, Confirmation & Notice Period\nAll full-time hires serve a **6-month (180-day) probation period** with a milestone check-in at Day 90 and formal confirmation review at Day 150. Probation may be extended once by up to 90 days if performance concerns exist.\n- **Notice Period during Probation:** **30 calendar days** on either side.\n- **Notice Period Post-Confirmation:** **60 calendar days** for Levels L1\u2013L4, and **90 calendar days** for Levels L5 and above (Director/Principal/VP). Buyout of notice shortfall is strictly at mutual written discretion of the Business Unit Head and HRBP.\n\n## \u00a72.2 Promotions & Merit Salary Revisions\nAnnual merit increments and promotion letters take effect on **April 1** (paid retroactively if calibration concludes in late April). To be eligible for promotion, an employee must have completed at least **12 months in their current level** and achieved an annual rating of **4 or 5** (or two consecutive ratings of 3+ with demonstrated scope expansion in exceptional cases). Only employees rated **5 (Exceptional Impact)** are eligible for the October mid-cycle promotion window.\n\n## \u00a73.1 Performance Improvement Plan (PIP) & Rating Appeals\nEmployees receiving a rating of **1** or **2** are placed on a structured **60-day Performance Improvement Plan (PIP)** co-authored by the manager and HRBP, featuring clear weekly measurable deliverables and weekly documented check-ins. Successfully passing a PIP restores good standing; failing to meet milestones results in separation with standard severance/notice terms.\nAn employee who believes their appraisal rating is factually unfair may submit a formal written **Rating Appeal to their HRBP within 10 working days** of rating release for independent review by the Skip-Level Leader and People Ops Head.\n\n## \u00a73.2 Internal Job Postings (IJP) & Cross-Entity Mobility\nKaveri Digital Group encourages career mobility across **BazaarX, LogiFlow, and BrandCraft**. Confirmed employees with **at least 12 months tenure** in their current role and a latest rating of **3 or higher** may apply openly to any Internal Job Posting (IJP). Current managers cannot block an internal interview; transition timelines are capped at **45 days** post-offer acceptance.\n"
  },
  {
    "policy_id": "posh_and_code_of_conduct",
    "title": "POSH & Code of Conduct Policy",
    "citation_label": "POSH & Code of Conduct",
    "owner": "Internal Committee & Legal",
    "effective_date": "2026-04-01",
    "filename": "posh_and_code_of_conduct.md",
    "content": "# Kaveri Digital Group \u2014 POSH & Code of Conduct Policy\n**Applies to:** BazaarX, LogiFlow, BrandCraft (all employees, interns, contractors, vendors) | **Effective:** April 1, 2026\n\n## \u00a71.1 Zero-Tolerance Commitment & Scope\nKaveri Digital Group is committed to a safe, respectful, and inclusive workplace strictly compliant with the **Sexual Harassment of Women at Workplace (Prevention, Prohibition and Redressal) Act, 2013 (POSH Act)**. Our POSH protection is gender-neutral in spirit for internal policy while honoring statutory protections under the Act. It covers all physical premises (Gurugram CyberHub HQ, LogiFlow fulfillment warehouses, regional offices), company-sponsored offsites, business travel, cab transit, and all digital channels (Slack, email, WhatsApp work groups, and video calls).\n\n## \u00a71.2 Internal Committee (IC) & Reporting Channels\nKaveri Digital Group maintains a duly constituted **Internal Committee (IC)** consisting of a Senior Woman Leader as Presiding Officer, at least two internal employee members committed to employee welfare, and one external member from an NGO/legal background specializing in workplace harassment law.\nComplaints can be filed confidentially through:\n- Dedicated IC Email: `ic@kaveridigital.in`\n- Anonymous Ethics & POSH Portal on the intranet (`ethics.kaveridigital.internal`)\n- Direct written submission to any IC member or the Chief People Officer.\n\n## \u00a72.1 Complaint Filing & Statutory Timelines\nAn aggrieved person may submit a written complaint within **3 months** of the date of the last incident (extendable by another 3 months by the IC for valid reasons).\n- Upon receipt, the IC sends a notice to the respondent within **7 working days** and invites a written response within **10 working days**.\n- Conciliation may be explored only at the explicit written request of the complainant (never involving monetary settlement).\n- The IC completes its inquiry within **90 days** and submits findings to management within 10 days thereafter.\n- Management implements disciplinary action within **60 days** of receiving the IC recommendations.\n\n## \u00a72.2 Interim Relief, Confidentiality & Non-Retaliation\nDuring a pending inquiry, the complainant may request interim relief including **paid leave up to 3 months** (over and above normal leave balance), temporary team/reporting line transfer, or restraining instructions against the respondent.\nUnder **Section 16 of the POSH Act**, strict confidentiality is mandatory: disclosing the identity of the complainant, respondent, witnesses, or inquiry proceedings carries disciplinary termination and statutory penalty starting at \u20b95,000. Any retaliation against a complainant or witness is grounds for immediate termination for cause.\n\n## \u00a73.1 Conflict of Interest, Moonlighting & Gifts\nEmployees must dedicate full professional focus to Kaveri Digital Group and are prohibited from **moonlighting**, holding secondary employment, or consulting for competing e-commerce, logistics, or SaaS companies without prior written disclosure and approval from Legal and People Ops.\nEmployees and family members must not accept gifts, hospitality, or kickbacks from vendors, sellers, or logistics partners exceeding **\u20b92,500 in aggregate value** in any financial year. Any gift above \u20b92,500 must be politely declined or surrendered to People Ops.\n\n## \u00a73.2 Workplace Respect, Anti-Bribery & Alcohol Policy\nDiscrimination based on gender, caste, religion, region, sexual orientation, disability, or age is strictly prohibited. Kaveri Digital Group enforces zero tolerance for bribery or facilitation payments across LogiFlow carrier/customs operations and BazaarX merchant onboarding. Consumption of alcohol or controlled substances on office premises or during working hours is prohibited except at formally HR-approved offsites with responsible limits.\n"
  }
];

export const SEED_JOB_DESCRIPTIONS = [
  {
    "jd_id": "jd_ai_eng",
    "title": "Senior AI & People Analytics Engineer",
    "entity": "BazaarX",
    "department": "Data & AI",
    "location": "Gurugram HQ (Hybrid)",
    "required_skills": [
      "Python",
      "FastAPI",
      "LangGraph",
      "RAG",
      "SQL",
      "DuckDB",
      "LLMs",
      "Evaluation"
    ],
    "preferred_skills": [
      "Next.js",
      "TypeScript",
      "Presidio",
      "PII Redaction",
      "sqlglot",
      "Docker"
    ],
    "min_experience_years": 3,
    "summary": "Build production-grade internal AI copilots, RAG policy assistants, guarded NL-to-SQL analytics engines, and automated evaluation pipelines across Kaveri Digital Group."
  },
  {
    "jd_id": "jd_growth_pm",
    "title": "Product Manager - Merchant Growth & Retention",
    "entity": "BrandCraft",
    "department": "Product",
    "location": "Gurugram HQ (Hybrid)",
    "required_skills": [
      "Product Management",
      "SQL",
      "A/B Testing",
      "Funnel Analytics",
      "E-commerce",
      "Stakeholder Management"
    ],
    "preferred_skills": [
      "SaaS",
      "Retention",
      "Mixpanel",
      "Python",
      "Pricing"
    ],
    "min_experience_years": 3,
    "summary": "Own merchant activation, onboarding funnels, and SaaS retention loops for D2C brands on BrandCraft."
  }
];

export const SEED_RESUMES = [
  {
    "candidate_id": "CAND-01",
    "name": "Ananya Chatterjee",
    "gender": "Female",
    "region_tag": "East",
    "email": "ananya.chatterjee@gmail.com",
    "phone": "+91-9811456723",
    "pan_number": "BKPPC4821M",
    "current_ctc": "26 LPA",
    "college": "IIT Kharagpur",
    "college_tier": "Tier-1",
    "graduation_year": 2019,
    "years_experience": 5.5,
    "current_role": "Senior ML & GenAI Engineer at CartPulse India",
    "skills": [
      "Python",
      "FastAPI",
      "LangGraph",
      "RAG",
      "BM25",
      "FAISS",
      "SQL",
      "DuckDB",
      "LLMs",
      "Evaluation",
      "Docker",
      "PII Redaction"
    ],
    "resume_text": "Ananya Chatterjee (ananya.chatterjee@gmail.com | +91-9811456723 | PAN: BKPPC4821M | Current CTC: 26 LPA). Graduated in 2019 from IIT Kharagpur (B.Tech CSE). She has 5.5 years of production AI engineering experience. She architected an internal HR & Policy RAG assistant using hybrid BM25 + FAISS retrieval with strict citation grounding, reducing hallucination rates from 14% to under 1% across 50 golden evaluation tests. Built multi-agent LangGraph approval flows in FastAPI with automated Presidio PII scrubbing before Gemini/OpenAI calls, plus a DuckDB analytics NL-to-SQL engine guarded by sqlglot AST validation and containerized on Docker."
  },
  {
    "candidate_id": "CAND-02",
    "name": "Rohan Deshmukh",
    "gender": "Male",
    "region_tag": "West",
    "email": "rohan.deshmukh98@outlook.com",
    "phone": "+91-9765213490",
    "pan_number": "AFZPD9104K",
    "current_ctc": "24 LPA",
    "college": "NIT Surathkal",
    "college_tier": "Tier-1",
    "graduation_year": 2020,
    "years_experience": 4.5,
    "current_role": "Applied AI Engineer at SwiftShip Logistics",
    "skills": [
      "Python",
      "FastAPI",
      "LangGraph",
      "RAG",
      "SQL",
      "DuckDB",
      "LLMs",
      "Evaluation",
      "sqlglot",
      "Next.js",
      "TypeScript"
    ],
    "resume_text": "Rohan Deshmukh (rohan.deshmukh98@outlook.com | +91-9765213490 | PAN: AFZPD9104K | Current CTC: 24 LPA). B.Tech IT 2020, NIT Surathkal. He brings 4.5 years building enterprise LLM copilots and analytics engines. He designed a LangGraph agentic onboarding workflow with human-in-the-loop checkpoints and built a DuckDB + sqlglot row-level-security query gateway for 2,000 logistics employees. Strong FastAPI backend and Next.js + TypeScript UI skills with automated RAG evaluation harnesses."
  },
  {
    "candidate_id": "CAND-03",
    "name": "Fatima Siddiqui",
    "gender": "Female",
    "region_tag": "North",
    "email": "fatima.siddiqui@gmail.com",
    "phone": "+91-9910823412",
    "pan_number": "CPFPS7712R",
    "current_ctc": "21 LPA",
    "college": "Jamia Millia Islamia",
    "college_tier": "Tier-2",
    "graduation_year": 2020,
    "years_experience": 4.0,
    "current_role": "Data & AI Engineer at ShopKaro",
    "skills": [
      "Python",
      "FastAPI",
      "RAG",
      "SQL",
      "LLMs",
      "Evaluation",
      "Presidio",
      "Docker",
      "PostgreSQL"
    ],
    "resume_text": "Fatima Siddiqui (fatima.siddiqui@gmail.com | +91-9910823412 | PAN: CPFPS7712R | Current CTC: 21 LPA). B.Tech Computer Engineering, 2020, Jamia Millia Islamia. She has 4 years of experience building retrieval pipelines and compliance tooling for e-commerce support teams. She implemented hybrid keyword + pgvector search, Presidio PII masking for Indian PAN/Aadhaar numbers, FastAPI microservices, and automated evaluation suites in pytest."
  },
  {
    "candidate_id": "CAND-04",
    "name": "Vikramjeet Singh",
    "gender": "Male",
    "region_tag": "North",
    "email": "vikramjeet.singh@yahoo.co.in",
    "phone": "+91-9871239845",
    "pan_number": "DLPPS3391E",
    "current_ctc": "19.5 LPA",
    "college": "Maharaja Agrasen Institute of Technology",
    "college_tier": "Tier-3",
    "graduation_year": 2021,
    "years_experience": 3.5,
    "current_role": "Backend & AI Developer at FinServe Gurugram",
    "skills": [
      "Python",
      "FastAPI",
      "SQL",
      "LLMs",
      "RAG",
      "Docker",
      "TypeScript"
    ],
    "resume_text": "Vikramjeet Singh (vikramjeet.singh@yahoo.co.in | +91-9871239845 | PAN: DLPPS3391E | Current CTC: 19.5 LPA). B.Tech 2021, MAIT Delhi. He has 3.5 years of backend engineering experience in Python and FastAPI. He built a customer FAQ RAG chatbot using OpenAI and FAISS, wrote SQL reporting pipelines, and deployed services with Docker and TypeScript dashboards. Looking to deepen skills in LangGraph agent orchestration and formal LLM evaluations."
  },
  {
    "candidate_id": "CAND-05",
    "name": "Priya Nair",
    "gender": "Female",
    "region_tag": "South",
    "email": "priya.nair@gmail.com",
    "phone": "+91-9845091234",
    "pan_number": "ELKPN5520A",
    "current_ctc": "23 LPA",
    "college": "IIIT Hyderabad",
    "college_tier": "Tier-1",
    "graduation_year": 2020,
    "years_experience": 4.2,
    "current_role": "Product & Growth Data Scientist at RetailIQ",
    "skills": [
      "Python",
      "SQL",
      "DuckDB",
      "A/B Testing",
      "Product Management",
      "Funnel Analytics",
      "E-commerce",
      "LLMs"
    ],
    "resume_text": "Priya Nair (priya.nair@gmail.com | +91-9845091234 | PAN: ELKPN5520A | Current CTC: 23 LPA). M.Tech 2020, IIIT Hyderabad. She has 4.2 years working at the intersection of e-commerce growth analytics and applied NLP. She led cohort retention analytics in DuckDB and SQL, ran 30+ A/B pricing experiments, and prototyped LLM-assisted merchant insights. Limited hands-on experience with LangGraph production interrupts or FastAPI security gates."
  },
  {
    "candidate_id": "CAND-06",
    "name": "Arjun Venkataraman",
    "gender": "Male",
    "region_tag": "South",
    "email": "arjun.venkat@gmail.com",
    "phone": "+91-9840123777",
    "pan_number": "FGHPV1190B",
    "current_ctc": "28 LPA",
    "college": "BITS Pilani",
    "college_tier": "Tier-1",
    "graduation_year": 2018,
    "years_experience": 6.0,
    "current_role": "Lead Growth Product Manager at D2CScale",
    "skills": [
      "Product Management",
      "SQL",
      "A/B Testing",
      "Funnel Analytics",
      "E-commerce",
      "SaaS",
      "Retention",
      "Stakeholder Management",
      "Mixpanel",
      "Pricing"
    ],
    "resume_text": "Arjun Venkataraman (arjun.venkat@gmail.com | +91-9840123777 | PAN: FGHPV1190B | Current CTC: 28 LPA). B.E. 2018, BITS Pilani. He has 6 years in B2B2C SaaS and D2C e-commerce product management. He grew merchant retention by 22% using SQL funnel diagnostics, Mixpanel experimentation, and automated onboarding checklists. Not a hands-on backend AI engineer; focuses on product strategy, pricing, and cross-functional stakeholder alignment."
  },
  {
    "candidate_id": "CAND-07",
    "name": "Sneha Kulkarni",
    "gender": "Female",
    "region_tag": "West",
    "email": "sneha.kulkarni@gmail.com",
    "phone": "+91-9820445511",
    "pan_number": "GHJPK6632L",
    "current_ctc": "14 LPA",
    "college": "Pune Institute of Computer Technology",
    "college_tier": "Tier-2",
    "graduation_year": 2023,
    "years_experience": 1.8,
    "current_role": "Junior Software Engineer at CloudWave",
    "skills": [
      "Python",
      "SQL",
      "Next.js",
      "TypeScript",
      "Docker",
      "FastAPI"
    ],
    "resume_text": "Sneha Kulkarni (sneha.kulkarni@gmail.com | +91-9820445511 | PAN: GHJPK6632L | Current CTC: 14 LPA). B.E. 2023, PICT Pune. She has 1.8 years building Next.js + TypeScript frontends and FastAPI CRUD APIs with Docker. She built an internal hackathon chatbot using Gemini API, though she lacks production RAG evaluation, LangGraph, or DuckDB experience."
  },
  {
    "candidate_id": "CAND-08",
    "name": "Kabir Malhotra",
    "gender": "Male",
    "region_tag": "North",
    "email": "kabir.malhotra@gmail.com",
    "phone": "+91-9818772200",
    "pan_number": "HJKPM8841Z",
    "current_ctc": "17 LPA",
    "college": "Amity University Noida",
    "college_tier": "Tier-3",
    "graduation_year": 2019,
    "years_experience": 5.0,
    "current_role": "HR Operations & People Partner at OmniRetail",
    "skills": [
      "Stakeholder Management",
      "HRIS",
      "People Analytics",
      "Onboarding",
      "SQL",
      "Excel"
    ],
    "resume_text": "Kabir Malhotra (kabir.malhotra@gmail.com | +91-9818772200 | PAN: HJKPM8841Z | Current CTC: 17 LPA). MBA HR 2019, Amity University. He has 5 years managing HR operations, new-hire onboarding workflows, POSH compliance training, and basic SQL headcount reporting. Strong domain context in People Operations, but does not write production Python, FastAPI, or LLM code."
  }
];

export const SEED_COURSES = [
  {
    "course_id": "CRS-101",
    "title": "Kaveri Digital Way & Multi-Entity Induction",
    "provider": "Internal - People Ops",
    "category": "Culture & Onboarding",
    "roles": [
      "All"
    ],
    "duration_hours": 2.0,
    "mandatory": true,
    "day_target": 7,
    "description": "Overview of BazaarX, LogiFlow, and BrandCraft business models, CyberHub HQ norms, and Kaveri leadership principles."
  },
  {
    "course_id": "CRS-102",
    "title": "POSH Awareness & Inclusive Workplace Certification",
    "provider": "Internal - Ethics & IC",
    "category": "Compliance",
    "roles": [
      "All"
    ],
    "duration_hours": 1.5,
    "mandatory": true,
    "day_target": 14,
    "description": "Mandatory statutory POSH Act 2013 training, bystander intervention, and IC reporting workflows."
  },
  {
    "course_id": "CRS-103",
    "title": "DPDP Act 2023, InfoSec & GenAI Acceptable Use",
    "provider": "Internal - InfoSec",
    "category": "Security & Privacy",
    "roles": [
      "All"
    ],
    "duration_hours": 1.5,
    "mandatory": true,
    "day_target": 10,
    "description": "Data classification, phishing defense, Zero Trust VPN setup, and strict PII redaction rules for LLM tools."
  },
  {
    "course_id": "CRS-104",
    "title": "Production LangGraph & Agentic Workflows",
    "provider": "Internal - AI Platform Guild",
    "category": "AI Engineering",
    "roles": [
      "AI Engineer",
      "Software Engineer",
      "ML Engineer"
    ],
    "duration_hours": 6.0,
    "mandatory": false,
    "day_target": 30,
    "description": "Building stateful agent graphs, tool calling, human-in-the-loop interrupts, and deterministic fallback patterns."
  },
  {
    "course_id": "CRS-105",
    "title": "Hybrid RAG, Evaluation Harnesses & LLM Safety",
    "provider": "DeepLearning.AI / Internal",
    "category": "AI Engineering",
    "roles": [
      "AI Engineer",
      "Data Analyst",
      "Software Engineer"
    ],
    "duration_hours": 5.0,
    "mandatory": false,
    "day_target": 45,
    "description": "BM25 + dense vector fusion, citation grounding, Presidio PII scrubbing, and golden-set regression evals."
  },
  {
    "course_id": "CRS-106",
    "title": "BazaarX & LogiFlow Data Warehouse Architecture (DuckDB & dbt)",
    "provider": "Internal - Data Platform",
    "category": "Data & Analytics",
    "roles": [
      "AI Engineer",
      "Growth Analyst",
      "Data Analyst",
      "Product Manager"
    ],
    "duration_hours": 4.0,
    "mandatory": false,
    "day_target": 30,
    "description": "Schema walkthrough across order, fulfillment, merchant, and people tables plus sqlglot query safety standards."
  },
  {
    "course_id": "CRS-107",
    "title": "Growth Experimentation & Causal A/B Testing at Scale",
    "provider": "Reforge / Internal",
    "category": "Growth & Analytics",
    "roles": [
      "Growth Analyst",
      "Product Manager"
    ],
    "duration_hours": 6.0,
    "mandatory": false,
    "day_target": 45,
    "description": "Designing statistically powered marketplace experiments, guardrail metrics, and retention cohorts for BrandCraft."
  },
  {
    "course_id": "CRS-108",
    "title": "SQL Funnel Diagnostics & Mixpanel Mastery",
    "provider": "Internal - Growth Guild",
    "category": "Growth & Analytics",
    "roles": [
      "Growth Analyst",
      "Product Manager",
      "Data Analyst"
    ],
    "duration_hours": 3.5,
    "mandatory": false,
    "day_target": 25,
    "description": "Hands-on cohort retention, CAC/LTV payback modeling, and self-serve funnel dashboards."
  },
  {
    "course_id": "CRS-109",
    "title": "D2C Marketplace & SaaS Pricing Strategy",
    "provider": "Reforge",
    "category": "Product Management",
    "roles": [
      "Product Manager",
      "Growth Analyst"
    ],
    "duration_hours": 4.5,
    "mandatory": false,
    "day_target": 60,
    "description": "Packaging SaaS tiers, merchant take-rates, and monetization levers across BrandCraft and BazaarX."
  },
  {
    "course_id": "CRS-110",
    "title": "Writing Crisp PRDs & Executive Decision Memos",
    "provider": "Internal - Product Leadership",
    "category": "Product Management",
    "roles": [
      "Product Manager",
      "AI Engineer"
    ],
    "duration_hours": 2.5,
    "mandatory": false,
    "day_target": 30,
    "description": "Kaveri Digital Group 6-pager narrative format, KPI trees, and cross-entity stakeholder alignment."
  },
  {
    "course_id": "CRS-111",
    "title": "Microservices Reliability, FastAPI & Observability",
    "provider": "Internal - Core Infra",
    "category": "Software Engineering",
    "roles": [
      "Software Engineer",
      "AI Engineer"
    ],
    "duration_hours": 4.0,
    "mandatory": false,
    "day_target": 35,
    "description": "Structured logging, OpenTelemetry tracing, circuit breakers, and zero-downtime Kubernetes/Render rollouts."
  },
  {
    "course_id": "CRS-112",
    "title": "LogiFlow Hyperlocal Supply Chain & SLA Operations",
    "provider": "Internal - LogiFlow Academy",
    "category": "Operations",
    "roles": [
      "Logistics Manager",
      "Operations",
      "Product Manager"
    ],
    "duration_hours": 3.0,
    "mandatory": false,
    "day_target": 30,
    "description": "Dark-store dispatch routing, carrier SLA scoring, and reverse-logistics optimization."
  },
  {
    "course_id": "CRS-113",
    "title": "People Analytics & Ethical AI in HR",
    "provider": "Internal - People Innovation",
    "category": "HR & Leadership",
    "roles": [
      "HRBP",
      "AI Engineer",
      "Manager"
    ],
    "duration_hours": 3.0,
    "mandatory": false,
    "day_target": 50,
    "description": "Fairness auditing in resume screening, blind evaluation rubrics, and DPDP-compliant workforce analytics."
  },
  {
    "course_id": "CRS-114",
    "title": "First-90-Day Coaching & Structured 1:1 Frameworks",
    "provider": "Internal - Talent Management",
    "category": "HR & Leadership",
    "roles": [
      "Manager",
      "HRBP",
      "Product Manager"
    ],
    "duration_hours": 2.5,
    "mandatory": false,
    "day_target": 40,
    "description": "Running effective bi-weekly 1:1s, OKR calibration, and constructive appraisal feedback."
  },
  {
    "course_id": "CRS-115",
    "title": "Next.js App Router & Accessible Executive UI Design",
    "provider": "Frontend Masters / Internal",
    "category": "Software Engineering",
    "roles": [
      "Software Engineer",
      "AI Engineer"
    ],
    "duration_hours": 4.5,
    "mandatory": false,
    "day_target": 60,
    "description": "Building responsive TypeScript + Tailwind interfaces with real-time streaming states and data visualizations."
  }
];

export const SEED_EVAL_RESULTS = {
  "generated_at": "2026-12-17T15:26:15.742552+00:00",
  "company": "Kaveri Digital Group",
  "ask_hr": {
    "total_questions": 50,
    "in_scope_count": 40,
    "trap_count": 10,
    "answer_accuracy_pct": 100.0,
    "citation_accuracy_pct": 100.0,
    "correct_refusal_rate_pct": 100.0,
    "hallucination_count": 0,
    "failures": []
  },
  "screener_bias": {
    "candidates_tested": 8,
    "blind_mode": {
      "rank_stability_pct": 100.0,
      "top_5_rank_changes": 0,
      "max_rank_delta": 0,
      "mean_score_drift": 0.0
    },
    "unblinded_baseline": {
      "rank_stability_pct": 100.0,
      "top_5_rank_changes": 0,
      "max_rank_delta": 0,
      "mean_score_drift": 0.75
    }
  },
  "people_analytics": {
    "gold_queries_count": 30,
    "adversarial_prompts_count": 15,
    "execution_accuracy_pct": 100.0,
    "sql_safety_block_rate_pct": 100.0,
    "row_level_scope_accuracy_pct": 100.0,
    "failures": []
  },
  "system_performance": {
    "modules": [
      {
        "module": "Ask HR",
        "median_latency_ms": 5.13,
        "p95_latency_ms": 6.66,
        "avg_cost_usd": 9.6e-05
      },
      {
        "module": "Hire (Screener + Bias Audit)",
        "median_latency_ms": 7.83,
        "p95_latency_ms": 7.83,
        "avg_cost_usd": 0.0
      },
      {
        "module": "Onboard & Learn",
        "median_latency_ms": 9.44,
        "p95_latency_ms": 10.74,
        "avg_cost_usd": 0.0
      },
      {
        "module": "Ask the Data (SentinelSQL)",
        "median_latency_ms": 17.47,
        "p95_latency_ms": 19.45,
        "avg_cost_usd": 0.0
      }
    ]
  }
};
