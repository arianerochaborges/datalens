# Security and privacy

Use synthetic or non-sensitive files in a trusted local environment. Report suspected vulnerabilities privately to the repository owner, using GitHub private vulnerability reporting if available. Include versions, impact and synthetic reproduction steps. Never post personal data, original uploads or secrets.

| Threat | Control | Residual risk |
|---|---|---|
| Resource exhaustion | Size and dimension limits, ZIP checks, subprocess memory and CPU budgets, timeout, global concurrency and rate limit | Shared availability, slow uploads and parser vulnerabilities require gateway limits and monitoring |
| Active content | CSP, Angular interpolation, restricted chart labels, rejection of workbook formulas and binary entries, literal XLSX output and guarded CSV fields | No malware scanner. Original downloads are exact untrusted bytes. Spreadsheet software may reinterpret re-saved files |
| Data disclosure | Optional account database, no shared dataset storage, no cross-origin API access, no-store responses, no access logs in supplied launch commands | Browser memory, downloads, OS swap, crash dumps, process administrators and external proxies are trust boundaries |
| Dependency compromise | Pinned dependencies, lockfiles and CI audits | Scanner coverage is incomplete. Review updates, provenance and licenses before distribution |

Uploads are processed on the server and retransmitted for each operation. Processing uses volatile memory and may use OS temporary files during XLSX writing. Clean temporary space on abnormal process exit. There are no dataset lookup routes. The application makes no LGPD compliance claim. Before any public service, define retention, deletion, security contacts, legal basis, user controls, monitoring, incident response and access policies. See PROJECT_SPEC.md section 20.

Optional account mode stores email, display name, Argon2id hash and session metadata. Use synthetic identities for local development. Session expiry and revocation apply to private API requests. Public processing endpoints remain open. The development limiter has per-address, per-account and per-process budgets and account registration can reveal an existing address through conflict responses. Email ownership verification, operational backup retention, distributed rate limiting and independent security review remain outstanding. See [account setup](docs/accounts.md).
