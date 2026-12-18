# DataLens · Architecture and operations

A single Linux service serves the compiled Angular application and versioned FastAPI endpoints. Hash routes keep reloads on the same origin. The synthetic orders exercise the same pipeline as other imports.

```mermaid
flowchart LR
    A[Browser file or synthetic CSV] --> B[Angular session]
    B -->|Base64 plus ordered steps| C[FastAPI and Pydantic]
    C --> D[Bounded worker process]
    D --> E[Parser and DataFrame]
    E --> F[Replay transformations]
    F --> G[Preview, audit, detection or export]
    G -->|JSON| B
```

## Data model and API

The original bytes remain in browser memory. The data model is one ordered table of strings, zero-based original row IDs, column profiles, issue lists, an ordered transformation log and optional anomaly results. The UI shows one-based data row numbers, excluding headers. No server-side dataset IDs. Refreshing clears the analysis. The browser retains language and theme.

- GET /api/v1/health checks process availability. GET /api/v1/ready checks the configured account database and release schema before accepting traffic. See [health and readiness](readiness.md). GET /api/v1/demo returns the synthetic CSV. GET /openapi.json provides the schema.
- POST /api/v1/analyze accepts application/json with Content-Length. Send data as Base64, ext as csv, json or xlsx, optional sheet, steps and at most one of preview, detection, exploration, page or export. The normal response includes rows, columns, dimensions, score, duplicates and history. Preview limits rows to ten. Export returns a Base64 file. Detection returns eligible and excluded counts, limits, parameters and flagged records. See backend/main.py for parameter ranges.
- Example body for a two-column CSV with one row

```json
{"data":"YSxiCjEsMgo=","ext":"csv","steps":[{"op":"dedupe"}]}
```

- 408 and 413 indicate resource limits, 415 indicates a request format or origin issue, 422 indicates rejected input and 429 indicates load. Analysis accepts at most two simultaneous jobs, 54 jobs per minute per peer address and 60 per minute per process. Account mutations have independent admission limits. Use one worker for local use.
- CSV input requires a unique header and at least two fields. Separator inference uses the most frequent comma, semicolon, tab or pipe on the first line. Quoted header punctuation can be ambiguous. UTF-8 with optional BOM falls back to Windows-1252. JSON accepts an array of flat objects. The first XLSX sheet must be readable to reach selection. Formulas in the selected sheet are rejected. Type metadata, styles, null versus empty and Excel display formats are not preserved in treated data. Download the original for byte fidelity.

## Operations

Use the root README for installation. Docker Compose binds to loopback. Where package traffic passes through an enterprise proxy, use a trusted public CA bundle as an ephemeral BuildKit secret with the command below. Do not copy credentials or private keys into the build context.

```sh
docker build --secret id=ca,src=/etc/ssl/certs/ca-certificates.crt -t datalens-local .
docker run --rm -p 127.0.0.1:4200:4200 datalens-local
```

For a controlled staging deployment, use a tested immutable image behind HTTPS, restrict ingress, enforce resource quotas, enforce shared quotas before scaling to multiple workers, check health, then smoke-test the demo. Roll back to the last tested image if checks fail. No deployment is automated. There is no durable dataset to back up. Retain source, dependency locks and image digests and independently protect originals and intentional exports. Restore by rebuilding the service and reimporting originals. Automatic log replay from exported JSON is not supported. Require tested encrypted database backups and migrations before running account mode outside local development.

## Validation

Run make check for lint, formatting, API, numerical fixtures, importer and export tests, Angular tests and strict production compilation. Run make e2e with the server running for browser integration, downloads, modal flows, print rendering and viewport checks. This also regenerates screenshots. Use npm audit --omit=dev in frontend and pip-audit -r backend/requirements.txt. Review findings individually. Run make accessibility for the Chromium keyboard and axe regression. Formal accessibility, browser compatibility, data protection review and penetration testing remain open. See [accessibility checks](accessibility.md).

## Phase 2 API extensions

The analyze endpoint validates mutually exclusive preview, exploration, detection and export modes. Its OpenAPI response union covers tables, previews, distributions, detection results and encoded files. Worker output is checked against the selected schema before serialization.

Use the same Base64 payload and ordered steps as the initial analysis. For the demo CSV, add the following property for a focused histogram and monthly aggregates.

```json
{"exploration":{"column":"Valor","bins":10,"central":true,"calendar":"Data"}}
```

The optional other field selects a second numeric measure for pairwise Pearson correlations and scatter data. Bins and monthly groups carry zero-based original row IDs. The browser holds the latest analysis and discards it when a version changes. The full JSON download includes that analysis, ranked advice and current findings.

For an audit with explicit rules, add the following property to a regular analysis request.

```json
{"rules":[{"kind":"range","column":"Valor","low":0,"high":900},{"kind":"allowed","column":"Status","allowed":["Entregue","Pendente","Enviado"]},{"kind":"key","column":"Pedido"}]}
```

Each finding includes the rule, checked count and original IDs. Steps now also accept meanFill, medianFill, modeFill and isoDate, each with a key naming the column. The replacements array aligns with history. A null entry means no statistical substitution. See [methodology](methodology.md) and [ADR 003](adr/003.md).

## Schema changes and composite keys

Use ordered steps in POST /api/v1/analyze. Keys in steps refer to column labels at that point in the replay. In contrast, rule.column and each member of rule.additional use original headers. The following fragment assumes a table with sku, lot, cost and notes.

```json
{
  "steps": [
    {"op":"rename","key":"sku","value":"item"},
    {"op":"convert","key":"cost","value":"number"},
    {"op":"replace","key":"cost","match":"5","value":"25"},
    {"op":"removeColumn","key":"notes"}
  ],
  "rules": [{"kind":"key","column":"sku","additional":["lot"]}]
}
```

For each index i, origins[i] is the source of headers[i]. A finding carries the original rule, current labels, checked row count, IDs and active flag. Suspended findings have zero checked rows and an empty ID list. They must not be displayed as passing. The explicit flag on column profiles indicates a type chosen by the operator. See [ADR 004](adr/004.md).

Run `make e2e` to exercise the original workflow and tests/schema_browser.py. The second scenario verifies cancellation, rule suspension, download, undo and the restoration of leading zeros. It writes docs/schema-preview.png using synthetic records only.

## Stateless page reads

Use `compact: true` with normal analysis to receive up to ten rows and matching IDs, a full row count in `total`, global audit metrics and up to five examples of the last value change. Omitting compact preserves the complete audit response. For subsequent reads send the same source and steps to POST /api/v1/analyze with a page object.

```json
{"data":"YSxiCjEsMgo=","ext":"csv","page":{"offset":0,"limit":25,"query":"2","column":"b","ids":[0]}}
```

Offset starts at zero, limit ranges from 1 to 100 and defaults to 10. Omit column to search all current columns. Search uses literal Unicode case folding with up to 160 characters. Omit ids for unrestricted reads. An empty array matches nothing. The response includes headers, rows, original ids, filtered total, offset and limit. See [ADR 005](adr/005.md). The third make e2e scenario checks page navigation, scoped search, off-page changes, export and A4 printing. Install Poppler's pdftotext for the PDF text assertions.

## Optional identity service

See [local account setup](accounts.md) and [ADR 006](adr/006.md). SQLAlchemy Core handles PostgreSQL transactions. Alembic revision 0001 creates users, credentials and sessions. The analysis worker receives a restricted environment without database credentials. It has no account lookup path.

GET /api/v1/auth/session returns enabled and, for an active session, name, email and a CSRF nonce. The browser keeps this nonce in memory. All account POST requests require JSON, an exact configured Origin and X-DataLens set to 1. Protected mutations also require X-CSRF matching the session. The browser never receives a database identifier or a password hash.

| POST under /api/v1/auth/ | JSON keys | Effect |
|---|---|---|
| register | email, name, password | Creates an account and issues a cookie |
| login | email, password | Replaces the current session |
| profile | name | Changes the current user's display name |
| password | password, replacement | Changes the credential and revokes all sessions |
| logout | empty object | Revokes the current session |
| delete | password | Deletes the current account and its credentials and sessions |

Cookies carry 256 bits of random entropy. The database stores the SHA-256 digest of the cookie. HTTPS uses a Secure, HttpOnly, SameSite=Lax __Host- cookie. Loopback HTTP uses a separate development cookie. Public analysis and export are stateless and remain available without authentication. Accounts can save an aggregate summary through POST /api/v1/history/save, list active summaries through POST /api/v1/auth/history, and delete a summary through POST /api/v1/auth/history/delete. Each operation verifies the session, CSRF nonce and configured Origin. See [ADR 007](adr/007.md).

See [HTTPS and reverse proxy validation](proxy.md) for the supported trust boundary and the local smoke test.
