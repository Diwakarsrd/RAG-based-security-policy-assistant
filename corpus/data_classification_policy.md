# Data Classification Policy

## Purpose
This policy defines how the organization classifies data based on sensitivity, so that appropriate handling, storage, and access controls can be applied consistently across cloud, SaaS, and endpoint environments.

## Classification Levels

**Level 1 — Public.** Information intended for public release, such as marketing material or published documentation. No special handling required.

**Level 2 — Internal.** Information meant for employees only, such as internal wikis, org charts, and non-sensitive project plans. Must not be shared outside the company without approval.

**Level 3 — Confidential.** Business-sensitive information such as financial forecasts, unreleased product plans, and contracts. Access is restricted to employees with a defined business need. Confidential data must not be stored on personal devices or unmanaged cloud storage.

**Level 4 — Restricted.** The highest sensitivity tier, covering personally identifiable information (PII), payment card data, health records, authentication credentials, and encryption keys. Restricted data must be encrypted at rest and in transit, access must be logged, and it may only be stored in approved, monitored systems.

## Handling Requirements by Level

Restricted data may never be:
- Emailed to external parties without encryption and prior authorization from the Data Protection Officer.
- Copied to local laptops, USB drives, or personal cloud storage (e.g., personal Google Drive or Dropbox accounts).
- Included in logs, error messages, or debugging output in plaintext.

Confidential and Restricted data shared with third-party vendors must be covered by a signed Data Processing Agreement (see the Third-Party Vendor Policy) and must go through the approved secure transfer channel.

## Data Discovery and Labeling
All new data stores (databases, SaaS applications, cloud buckets) must be scanned and classified within 30 days of provisioning. Automated data discovery tooling is used to continuously identify and label sensitive data across cloud, SaaS, and endpoint environments, and to flag data that has drifted from its expected classification (for example, a spreadsheet in a "Public" folder that contains customer SSNs).

## Ownership
Each data classification level has a designated data owner responsible for approving access requests and reviewing access logs on a quarterly basis. Data owners must be notified automatically when Restricted data is accessed by a party outside its normal access pattern.

## Violations
Mishandling of Confidential or Restricted data — including unauthorized sharing, storage in unapproved locations, or failure to encrypt as required — is treated as a security incident and must be reported per the Incident Response Policy within 24 hours of discovery.
