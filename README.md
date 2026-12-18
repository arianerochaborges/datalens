# DataLens — Intelligent Data Quality & Analytics Platform

**Ariane Rocha** · [Português brasileiro](README.pt-BR.md)

DataLens helps reviewers find incomplete, repeated and inconsistent records, inspect the evidence and preview corrections before changing a table. The local demo runs on synthetic sales data. You can also import a CSV, XLSX worksheet or flat JSON array.

![DataLens dashboard with synthetic orders](docs/dashboard-1440.png)

## Run locally

With Docker and Compose, run the demo from the repository root and open [localhost:4200](http://127.0.0.1:4200). The demo uses synthetic data and starts without an account or database.

```sh
docker compose up --build
```

For development without Docker, use Linux, Python 3.12 with venv, Node.js 24, npm 11 and Make.

```sh
make install
make build
make serve
```

For corporate CA configuration, see [operations](docs/architecture.md). After frontend changes, run `make build`. To run the browser checks, leave the server running and open another terminal.

```sh
# Skip the browser download if chromium is on PATH.
.venv/bin/playwright install chromium
make e2e
```

## Try it

1. Open the audit and click a count to inspect affected rows. Review the [score methodology](docs/methodology.md) or use the information button.
2. Simulate duplicate removal, compare the versions, apply and undo. Other operations trim or change case, fill missing cells with a literal or remove incomplete rows.
3. Compare IQR, Z-score and Isolation Forest on the sales amount. Review outliers before deciding what they mean.
4. Export CSV, text-valued XLSX, structured JSON including audit and history, or original bytes. Print the report to PDF using the browser.

## Exploration and rules

Open **Explore** to inspect a histogram, a boxplot with linked extremes and monthly means. With two numeric measures you can compare paired rows and review a Pearson correlation heatmap. The single numeric measure in the demo supports the histogram and monthly analysis. Click a point or open the equivalent table to inspect records.

In **Audit**, add a range, category list or unique key. Check rule violations before and after cleanup. Mean, median and mode imputation and ISO date normalization require an explicit preview and confirmation. Read the [methodology](docs/methodology.md) before interpreting imputed data.

[Exploration screenshot](docs/exploration.png) · [Sample report in Portuguese](docs/sales-report.pdf)

## Reversible schema changes

In **Cleaning**, select **Rename column**, **Remove column**, **Replace exact value** or **Convert type**. Review the sample and rule impact before applying. In **Audit**, select **Unique key** and choose up to four additional columns. Rules follow the original column through renames. Removing a required field suspends its rules until the removal is undone.

[Removal preview with suspended rule](docs/schema-preview.png) · [Measurements on 10,000 rows](docs/performance.md)

On the Data page, search all columns or select one and choose 10, 25, 50 or 100 rows per page. Search is literal and case insensitive. Each page request replays the uploaded source and confirmed changes. Filters leave audit totals and exports unchanged. Wide printed reports include all columns in the audit table. Run `.venv/bin/python tests/load_local.py` for a separate local load test.

Angular 21, strict TypeScript, SCSS and Plotly use the same origin as FastAPI, Pydantic, Pandas, NumPy, OpenPyXL and scikit-learn. The server processes bounded requests without a shared dataset store. Reloading clears the current analysis. When accounts are enabled, users can retain private audit summaries.

Default limits are 2 MB, 10,000 rows, 80 columns, 200,000 cells including headers and 25 operations. CSV needs at least two columns. Use non-sensitive data only. Validation covers local development.

[Mobile screenshot](docs/dashboard-390.png) · [Architecture and API](docs/architecture.md) · [Security](SECURITY.md) · [Dependencies](docs/dependencies.md) · [Roadmap](ROADMAP.md) · [Validation status](PROJECT_STATUS.md)

## Optional accounts

Set DATALENS_DATABASE_URL to a dedicated PostgreSQL URL using the postgresql+psycopg driver and DATALENS_ORIGIN to the exact site origin. Run `make migrate` before `make serve`. See [account setup](docs/accounts.md) and [API details](docs/architecture.md). Account actions are private. File analysis remains public and transient. Accounts can save, compare and delete private summaries on the History page. Both settings are optional together.
