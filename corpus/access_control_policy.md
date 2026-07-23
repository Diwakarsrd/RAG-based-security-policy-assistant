# Access Control Policy

## Purpose
This policy establishes the rules for granting, reviewing, and revoking access to company systems and data, in line with the principle of least privilege.

## Principle of Least Privilege
Employees and contractors are granted the minimum level of access required to perform their job function. Standing access to Confidential or Restricted data (see Data Classification Policy) requires manager and data-owner approval and is reviewed quarterly.

## Role-Based Access Control (RBAC)
Access is assigned through predefined roles rather than individually per user wherever possible. Each role maps to a specific set of systems and permission levels. Custom, one-off access grants outside of defined roles must be time-bound and automatically expire after 90 days unless renewed.

## Authentication Requirements
- All employee accounts require multi-factor authentication (MFA) for access to internal systems, cloud infrastructure, and SaaS applications handling Confidential or Restricted data.
- Service accounts and API keys must be rotated at least every 180 days and must never be shared between environments (e.g., a production key must not be reused in staging).
- Single sign-on (SSO) is required for all SaaS applications that support it.

## Privileged Access
Administrative or "break-glass" access to production systems requires:
1. A documented business justification.
2. Approval from the relevant system owner.
3. Session logging, which is retained for 12 months and reviewed monthly by the security team.

Standing administrative access ("always-on admin") is prohibited except for a small, named list of break-glass accounts, which are audited weekly.

## Offboarding
Access for departing employees and contractors must be revoked within 4 hours of their last working day. This includes SSO, VPN, SaaS application access, and any local credentials. HR system offboarding triggers automated deprovisioning workflows across connected SaaS applications.

## Third-Party and Vendor Access
External vendors granted access to internal systems must go through the same RBAC and MFA requirements as employees, and their access must be explicitly time-bound to the duration of the engagement (see Third-Party Vendor Policy for data-sharing specific requirements).

## Monitoring
All access to systems containing Restricted data is logged, including read access, and anomalous access patterns (e.g., access outside normal working hours, unusual data volume, access from an unrecognized location) are flagged for security review through automated behavioral monitoring.

## Access Reviews
Data owners must certify that all users with access to their systems still require that access on a quarterly basis. Unconfirmed access is automatically revoked 14 days after the review period closes.
