"""
Adds a small business glossary (MRR, ARR, NRR, GRR, churn terms) to
OpenMetadata via its REST API, and attaches column-level descriptions to the
subscription_events table ingested by sqlite_ingestion.yaml.

This is the part of "data cataloguing" that a raw schema-scan can't do on
its own: a catalog with table/column names but no business definitions just
tells you *where* the data is, not *what it means* — the glossary is what
lets a non-technical stakeholder self-serve instead of asking an analyst
"what does GRR mean" every time.

Requires OpenMetadata running locally (see ../SIGNUP_CHECKLIST.md) and the
sqlite_ingestion.yaml pipeline to have already run once, so the table exists
in the catalog to attach descriptions to.

Install:  pip install requests
"""
import os
import requests

HOST = os.environ.get("OPENMETADATA_HOST", "http://localhost:8585/api/v1")
TOKEN = os.environ.get("OPENMETADATA_JWT_TOKEN")
if not TOKEN:
    raise SystemExit("Set OPENMETADATA_JWT_TOKEN (Settings -> Bots -> ingestion-bot -> JWT Token in the OpenMetadata UI)")

HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

GLOSSARY_NAME = "SaaSRevenueMetrics"
GLOSSARY_TERMS = [
    {
        "name": "MRR",
        "displayName": "Monthly Recurring Revenue",
        "description": "The predictable monthly subscription revenue a business can count on, "
                        "excluding one-off or usage-based charges.",
    },
    {
        "name": "ARR",
        "displayName": "Annual Recurring Revenue",
        "description": "MRR annualised (MRR x 12) — the standard headline metric SaaS "
                        "businesses report to investors.",
    },
    {
        "name": "NRR",
        "displayName": "Net Revenue Retention",
        "description": "(Starting MRR + Expansion + Reactivation - Contraction - Churn) / Starting MRR. "
                        "Above 100% means expansion revenue is outpacing churn within the existing "
                        "customer base, independent of new sales.",
    },
    {
        "name": "GRR",
        "displayName": "Gross Revenue Retention",
        "description": "(Starting MRR - Contraction - Churn) / Starting MRR. Never includes "
                        "expansion, so it's always <= 100% — a cleaner read on churn/downgrade "
                        "risk in isolation from upsell performance.",
    },
    {
        "name": "LogoChurn",
        "displayName": "Logo Churn Rate",
        "description": "Customers churned / customers active at the start of the period. "
                        "Distinct from revenue churn: a low-value customer churning counts the "
                        "same as a high-value one, unlike $ churn metrics.",
    },
]

COLUMN_DESCRIPTIONS = {
    "customer_id": "Unique identifier for a customer account. Grain of the customers table.",
    "month": "Calendar month (YYYY-MM) the event occurred in. Grain of subscription_events, "
             "one row per customer per month.",
    "event_type": "The MRR movement type for this customer-month: new, expansion, contraction, "
                  "churn, reactivation, or no_change. Drives every metric in the glossary above.",
    "mrr_before": "Customer's MRR immediately before this month's event.",
    "mrr_after": "Customer's MRR immediately after this month's event. mrr_after - mrr_before "
                 "is the movement amount used in the MRR waterfall.",
    "segment": "Customer segment (SMB / Mid-Market / Enterprise) — behaviour (churn, expansion "
               "rates) differs materially by segment, see the SaaS metrics project README.",
}


def get(path):
    r = requests.get(f"{HOST}{path}", headers=HEADERS)
    r.raise_for_status()
    return r.json()


def post(path, payload):
    r = requests.post(f"{HOST}{path}", headers=HEADERS, json=payload)
    if r.status_code not in (200, 201):
        print(f"  Warning: POST {path} -> {r.status_code}: {r.text[:200]}")
        return None
    return r.json()


def create_glossary():
    payload = {
        "name": GLOSSARY_NAME,
        "displayName": "SaaS Revenue Metrics",
        "description": "Standard subscription-revenue metric definitions used across the "
                        "SaaS subscription metrics project and its downstream dashboards.",
    }
    print(f"Creating glossary '{GLOSSARY_NAME}'...")
    return post("/glossaries", payload)


def create_terms():
    for term in GLOSSARY_TERMS:
        payload = {
            "name": term["name"],
            "displayName": term["displayName"],
            "description": term["description"],
            "glossary": GLOSSARY_NAME,
        }
        print(f"  Adding term: {term['displayName']}")
        post("/glossaryTerms", payload)


def annotate_table_columns():
    # Table FQN follows OpenMetadata's <service>.<database>.<schema>.<table> convention
    table_fqn = "local_saas_metrics_db.subscription_metrics.main.subscription_events"
    print(f"Fetching table {table_fqn}...")
    try:
        table = get(f"/tables/name/{table_fqn}?fields=columns")
    except requests.HTTPError:
        print("  Table not found yet — run sqlite_ingestion.yaml first, then re-run this script.")
        return

    patch_ops = []
    for i, col in enumerate(table.get("columns", [])):
        desc = COLUMN_DESCRIPTIONS.get(col["name"])
        if desc:
            patch_ops.append({"op": "add", "path": f"/columns/{i}/description", "value": desc})

    if patch_ops:
        r = requests.patch(
            f"{HOST}/tables/{table['id']}",
            headers={**HEADERS, "Content-Type": "application/json-patch+json"},
            json=patch_ops,
        )
        print(f"  Patched {len(patch_ops)} column descriptions -> HTTP {r.status_code}")


if __name__ == "__main__":
    create_glossary()
    create_terms()
    annotate_table_columns()
    print("\nDone. Check the OpenMetadata UI -> Glossary -> SaaSRevenueMetrics, and the "
          "subscription_events table's column descriptions.")
