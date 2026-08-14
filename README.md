# Data Cataloguing — OpenMetadata

Sets up a real data catalog (OpenMetadata, open-source) over a database from
an earlier project in this portfolio, because "data cataloguing" tools
(OpenMetadata, DataHub, Collibra, Purview) show up as a requirement on
Business/Data Analyst roles at larger, more governed organisations, and I
hadn't set one up before.

**Honesty note:** OpenMetadata needs Docker running to actually stand up —
see [`SIGNUP_CHECKLIST.md`](SIGNUP_CHECKLIST.md). Docker itself is already
installed on my machine, just not running at the time this was built. The
ingestion config and glossary script are written and ready to run the
moment the stack is up; I haven't yet run them against a live instance.

## Why catalog this specific database

Rather than a synthetic schema built just to have something to catalog, this
points OpenMetadata at the real SQLite database
(`../saas-subscription-metrics/data/subscription_metrics.db`) from the SaaS
metrics project earlier in this portfolio — so the exercise demonstrates the
*point* of a data catalog: making a real dataset's tables, columns, and
business meaning discoverable to someone who didn't build it.

## What's here

| File | Purpose |
|---|---|
| [`ingestion/sqlite_ingestion.yaml`](ingestion/sqlite_ingestion.yaml) | OpenMetadata ingestion pipeline config — scans the SQLite database's schema into the catalog |
| [`ingestion/add_business_glossary.py`](ingestion/add_business_glossary.py) | Creates a "SaaS Revenue Metrics" glossary (MRR/ARR/NRR/GRR/Logo Churn definitions) and attaches column-level descriptions to `subscription_events` via OpenMetadata's REST API |
| [`SIGNUP_CHECKLIST.md`](SIGNUP_CHECKLIST.md) | Docker startup + OpenMetadata deployment steps |

## What a data catalog adds beyond a schema browser

A raw schema scan tells you a table has a column called `mrr_after` — it
doesn't tell you that's the number NRR and GRR are both computed from, or
what NRR *means* to someone in Finance who's never seen the SQL. The
glossary + column-description step is what turns "here are some tables"
into "here's what the business actually means by these numbers" — that
distinction is the actual value data cataloguing tools are bought to solve,
and it's why this project includes the glossary step, not just the schema
ingestion.

## Tech

OpenMetadata (Docker Compose), SQLite, Python (requests, for the glossary
REST calls).
