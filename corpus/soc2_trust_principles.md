# SOC 2 Trust Services Criteria — Internal Overview

## Purpose
This document summarizes how the organization's controls map to the SOC 2 Trust Services Criteria, for internal reference ahead of annual SOC 2 Type II audits.

## The Five Trust Services Criteria

**Security (required for all SOC 2 reports).** Protection of systems against unauthorized access, both physical and logical. This is supported by the Access Control Policy (MFA, least privilege, RBAC), the Encryption Policy, and continuous monitoring for anomalous access.

**Availability.** Systems are available for operation and use as committed. Supported by infrastructure redundancy, monitored uptime SLAs, and documented disaster recovery and business continuity plans, tested at least annually.

**Processing Integrity.** System processing is complete, valid, accurate, timely, and authorized. Supported by change management controls, code review requirements, and automated testing pipelines before production deployment.

**Confidentiality.** Information designated as confidential is protected as committed. Directly supported by the Data Classification Policy's Confidential and Restricted tiers, and by DPAs governing vendor handling of confidential information.

**Privacy.** Personal information is collected, used, retained, and disclosed in conformity with the organization's privacy commitments. Supported by the GDPR Data Subject Rights process, the Data Retention Policy, and DPIAs for new processing activities.

## Type I vs Type II
A SOC 2 Type I report assesses whether controls are suitably designed at a single point in time. A SOC 2 Type II report assesses whether those controls operated effectively over an observation period (typically 6–12 months), which requires sustained evidence — access logs, review records, incident tickets — rather than a one-time snapshot.

## Evidence Collection
Throughout the audit period, the following evidence is continuously collected to support SOC 2 Type II testing:
- Quarterly access reviews (Access Control Policy).
- Incident response tickets and postmortems (Incident Response Policy).
- Vendor risk assessments and signed DPAs (Third-Party Vendor Policy).
- Key rotation and certificate renewal logs (Encryption Policy).
- Data classification scan results (Data Classification Policy).

## Vendor SOC 2 Reports
When evaluating vendors that will handle Confidential or Restricted data, the vendor's own SOC 2 Type II report (or ISO 27001 certificate) is reviewed as part of the vendor risk assessment, with particular attention to any noted exceptions or qualified opinions from the auditor.

## Continuous Compliance
Rather than treating SOC 2 as a point-in-time audit event, controls are monitored continuously throughout the year so that evidence is always current and audit preparation does not require retroactive reconstruction of records.
