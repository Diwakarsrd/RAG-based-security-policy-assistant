# ISO 27001 — Information Security Management System Overview

## Purpose
This document summarizes how the organization's Information Security Management System (ISMS) aligns with ISO 27001, the international standard for managing information security risk.

## Core Structure
ISO 27001 requires an organization to establish, implement, maintain, and continually improve an ISMS. The standard is built around risk assessment: identifying information assets, assessing risks to their confidentiality, integrity, and availability, and applying controls proportionate to that risk.

## Risk Assessment Process
Information assets (systems, data stores, applications) are inventoried and assigned a sensitivity level consistent with the Data Classification Policy. Each asset is assessed for risk based on likelihood and impact of a security event, and a risk treatment plan (accept, mitigate, transfer, or avoid) is documented and reviewed at least annually.

## Annex A Control Domains (Selected)
ISO 27001's Annex A control set maps closely to existing internal policies:
- **A.5 Organizational controls** — policies for information security, supplier relationships (Third-Party Vendor Policy), and incident management (Incident Response Policy).
- **A.6 People controls** — screening, terms of employment, and security awareness training.
- **A.7 Physical controls** — secure areas, equipment security, and clear desk/clear screen practices.
- **A.8 Technological controls** — access control (Access Control Policy), cryptography (Encryption Policy), logging and monitoring, and secure development.

## Statement of Applicability (SoA)
The SoA documents which Annex A controls are applicable to the organization, which are implemented, and justification for any controls marked as not applicable. This document is maintained by the Security team and reviewed whenever significant changes are made to systems or the risk environment.

## Internal Audits and Management Review
ISO 27001 requires regular internal audits of the ISMS and periodic management review of its performance, including review of incidents, audit findings, and risk assessment updates, to drive continual improvement of the security program.

## Relationship to SOC 2
ISO 27001 and SOC 2 overlap significantly in the controls they require (access control, encryption, incident response, vendor management), but ISO 27001 is a certifiable management-system standard with a formal Statement of Applicability, while SOC 2 is an attestation report against a defined set of Trust Services Criteria. Many controls implemented for one directly satisfy requirements of the other, which is why evidence collection (see SOC 2 Trust Principles document) is designed to serve both frameworks simultaneously.
