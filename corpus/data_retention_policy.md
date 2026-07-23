# Data Retention and Disposal Policy

## Purpose
This policy defines how long different categories of data are retained, and how data is securely disposed of once it is no longer needed, in support of compliance obligations including GDPR data minimization requirements.

## Retention Schedules

| Data Category | Retention Period | Basis |
|---|---|---|
| Customer account data (active accounts) | Duration of the customer relationship + 90 days | Business need |
| Customer account data (post-termination) | 90 days after account closure, then deleted | GDPR data minimization |
| Financial and billing records | 7 years | Tax and regulatory requirements |
| Employee records | Duration of employment + 6 years | Legal/HR requirements |
| Security and access logs | 12 months | Incident investigation |
| Marketing consent records | Until consent is withdrawn, then 30 days | GDPR accountability |
| Support tickets containing PII | 24 months, then PII is redacted | Data minimization |
| Backup snapshots | 35 days rolling | Disaster recovery |

## Data Minimization
Systems and applications must not retain personal data longer than necessary for the purpose it was collected for. Where a specific business or legal justification for longer retention does not exist, data must default to the shortest applicable retention period in the table above.

## Secure Disposal
When data reaches the end of its retention period:
- Digital records are permanently deleted using secure deletion methods (not simply moved to a "deleted" folder) so that they cannot be recovered.
- Data stored in third-party SaaS or cloud environments must be deleted from all replicas and backups, not just the primary datastore.
- Physical media containing Restricted data must be destroyed using an approved data destruction vendor, and a certificate of destruction retained.

## Data Subject Deletion Requests
Under GDPR and similar regulations, individuals may request deletion of their personal data ("right to erasure"). Such requests must be fulfilled within 30 days, unless a legal basis exists to retain the data (for example, financial records required for tax compliance). Deletion requests and their outcomes must be logged for audit purposes.

## Legal Holds
Data subject to a legal hold (e.g., active litigation or regulatory investigation) is exempt from standard retention schedules and must not be deleted until the legal hold is formally lifted by Legal.

## Review
This policy and its retention schedules are reviewed annually by Legal, Security, and Data Protection teams, and updated to reflect changes in applicable law.
