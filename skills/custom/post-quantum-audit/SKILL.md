---
name: post-quantum-audit
description: Audit a project's cryptography against applicable requirements and current post-quantum guidance. Use for PQC readiness reviews, crypto inventories, or migration advice across apps, APIs, and infrastructure.
---

# Post-quantum audit

Give the project owner a dated verdict, the evidence behind it, and an ordered plan. Work read-only unless the user separately requests implementation.

## Establish the baseline

- The [CISA, NSA and ONCD statement](https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities) explains why AI advances increase the urgency of migration. The [industry statement](https://www.anthropic.com/news/joint-statement-post-quantum-cryptography) endorses the transition to NIST standards. The [overfl0w video](https://www.youtube.com/watch?v=aKc8zS7A_-8) illustrates why someone might retain encrypted traffic for later decryption. Use these as context. Evidence of exposure or compromise must come from the project.
- At audit time, check the [NIST PQC project](https://csrc.nist.gov/projects/post-quantum-cryptography), the applicable jurisdiction's guidance (for example, [ANSSI](https://cyber.gouv.fr/enjeux-technologiques/cryptographie-post-quantique/faq-pqc/) in France), and the relevant protocol and vendor documentation. Verify publication status, effective date, and scope. A finalized algorithm standard specifies how to implement an algorithm. A mandate to deploy it needs its own basis.
- Reserve **noncompliant** for an evidenced failure against a specific applicable clause, policy, or contract. Cite the requirement and explain whom it binds. Otherwise report a migration recommendation or an open question. Never infer a product deadline from a government advisory aimed at a different audience.

## Trace what protects the data

- Identify the environments, sensitive data, and how long disclosure would matter. Follow each relevant path from client through CDN, proxy, API, database or external provider. Record encryption, peer verification, and the key exchange at each hop. Identify which component controls each choice.
- Inventory the algorithms, libraries or providers used to sign and verify tokens, certificates, app updates and other artifacts where applicable. Inspect key storage, rotation and the lifetime of signatures. Distinguish public-key crypto from symmetric encryption, hashes and password hashing. Classify each use by purpose.
- For recorded traffic, assess whether the original key exchange would keep session keys secret. For signed tokens or updates, assess future forgery and how long verifiers will trust the signing key. An RSA certificate can accompany a hybrid key exchange; record the two results independently.
- Read code, lockfiles, native networking libraries and deployment configuration. Distinguish **declared**, **observed** and **unknown**. A vendor capability, a TLS version, or a certificate signature cannot establish the key exchange a production client negotiated. Use authorized read-only settings or existing telemetry where available. For missing access, specify the smallest observation that would resolve the question. Keep secrets and personal data out of evidence.

## Return decisions

Lead with what to fix now, what to plan, and what is already covered. For each material finding give the affected path and environment, evidence (file and line or dated observation), applicable requirement or guidance, consequence, owner, next action, and a concrete acceptance check. List unverified paths explicitly. Separate ordinary transport or key-management defects from PQ migration work.

Prioritize by exposure, confidentiality lifetime, signature lifetime and migration lead time. Recommend changes at the layer that controls the risk. For browser and mobile API traffic, the network stack usually negotiates TLS outside application JavaScript. Recommend a library only when the application owns that cryptographic operation and a compatible maintained implementation exists. For protocol migrations, account for older clients, negotiated fallback, and how to measure rollout.

For example, Terraform configures HTTPS to the CDN and HTTP from the CDN to the API. Report the second hop as a transport finding in the declared environment. Recommend origin TLS with certificate verification. Check the first hop's negotiated key exchange separately using a representative release client.
