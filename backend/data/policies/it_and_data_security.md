# Kaveri Digital Group — IT & Data Security Policy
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
