# Security Incident Response Policy

## Purpose
This policy defines how the organization detects, responds to, and reports security incidents, including data breaches involving personal data as required under GDPR.

## What Counts as an Incident
A security incident includes, but is not limited to:
- Unauthorized access to or exfiltration of Confidential or Restricted data.
- Loss or theft of a device containing company data.
- Malware or ransomware affecting company systems.
- Misconfigured cloud storage or SaaS permissions that exposed data externally.
- Suspicious or anomalous data access flagged by monitoring tooling.

## Severity Levels
- **SEV-1 (Critical):** Confirmed exposure or exfiltration of Restricted data (e.g., customer PII, credentials, payment data), or a system-wide outage of security controls.
- **SEV-2 (High):** Suspected but unconfirmed exposure of Confidential or Restricted data, or a significant control failure.
- **SEV-3 (Moderate):** Policy violations or misconfigurations that create risk but have no evidence of data exposure.
- **SEV-4 (Low):** Minor issues with no material risk, tracked for trend analysis.

## Response Process
1. **Detection** — via automated monitoring, employee report, or third-party disclosure.
2. **Triage** — the on-call security responder assesses severity within 1 hour of detection for SEV-1/SEV-2 incidents.
3. **Containment** — affected systems are isolated, compromised credentials are revoked, and the scope of exposure is assessed.
4. **Investigation** — root cause analysis, including which data was accessed, by whom, and when, using access logs and data lineage records.
5. **Notification** — see below.
6. **Remediation and post-incident review** — a blameless postmortem is conducted within 5 business days of resolution for all SEV-1 and SEV-2 incidents.

## Regulatory Notification Requirements
For incidents involving personal data of EU residents, GDPR requires notification to the relevant supervisory authority within 72 hours of the organization becoming aware of the breach, where the breach is likely to result in a risk to individuals' rights and freedoms. If the risk is high, affected individuals must also be notified without undue delay.

Notification to affected customers is coordinated by Legal and Security leadership and must include: the nature of the breach, categories and approximate number of records affected, likely consequences, and measures taken or proposed to address it.

## Internal Escalation
SEV-1 incidents are escalated immediately to the CISO and Legal. SEV-2 incidents are escalated within 4 hours. All incidents, regardless of severity, are logged in the incident tracking system for trend analysis and compliance audit purposes.

## Post-Incident Actions
Following any incident involving Confidential or Restricted data, the affected data owner must review and, if necessary, update access controls, and the Data Classification Policy scanning tooling must re-scan the affected system to confirm no further exposure.
