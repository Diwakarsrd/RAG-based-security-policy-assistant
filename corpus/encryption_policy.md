# Encryption and Key Management Policy

## Purpose
This policy defines minimum encryption standards for data at rest, data in transit, and cryptographic key management.

## Encryption at Rest
- All Restricted data (see Data Classification Policy) must be encrypted at rest using AES-256 or an equivalent approved algorithm.
- Confidential data must be encrypted at rest wherever the underlying storage platform supports it.
- Full-disk encryption is mandatory on all company-issued laptops and mobile devices.
- Database-level encryption must be enabled for any datastore containing PII, payment data, or authentication credentials.

## Encryption in Transit
- All data in transit between services, and between clients and company systems, must use TLS 1.2 or higher.
- Plaintext protocols (e.g., unencrypted HTTP, FTP, Telnet) are prohibited for any system handling Confidential or Restricted data.
- Internal service-to-service traffic carrying Restricted data must also be encrypted, even within a private network.

## Key Management
- Encryption keys must be stored in an approved key management system (KMS), never hardcoded in source code, configuration files, or committed to version control.
- Keys used to encrypt Restricted data must be rotated at least annually, or immediately upon suspected compromise.
- Access to key management systems is restricted to a small named group and requires MFA, consistent with the Access Control Policy's privileged access requirements.
- Key usage is logged, and any use of a key outside its expected access pattern triggers an automated alert.

## Application-Level Encryption
For the most sensitive fields — such as government ID numbers, payment card numbers, and authentication secrets — application-level (field-level) encryption is required in addition to storage-level encryption, so that the data remains protected even if underlying storage access controls are bypassed.

## Certificate Management
TLS certificates must be issued by an approved certificate authority, monitored for expiration, and renewed at least 14 days before expiry to avoid service disruption.

## Exceptions
Any exception to this policy (for example, a legacy system that cannot support TLS 1.2) must be documented, risk-assessed, and approved by the Security team, with a remediation timeline of no more than 12 months.
