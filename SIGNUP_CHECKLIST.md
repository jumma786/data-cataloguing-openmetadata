# OpenMetadata Setup Checklist

No cloud account needed — this runs entirely on your machine via Docker,
which is already installed (`docker --version` confirmed Docker 24.0.7).
Docker Desktop just needs to be **running** (its daemon wasn't active when
this project was built — start it from the Start Menu first).

1. **Start Docker Desktop** and wait for it to say "Engine running".
2. Install the OpenMetadata ingestion CLI (this also bundles the official
   Docker Compose quickstart command):
   ```bash
   pip install openmetadata-ingestion~=1.5
   ```
3. Deploy the full stack (server, UI, MySQL, Elasticsearch, Airflow —
   this pulls several GB of images on first run, so it takes a while and
   uses real disk/RAM; check Docker Desktop's resource settings if it's
   capped low):
   ```bash
   metadata docker deploy
   ```
4. Open http://localhost:8585 — default login `admin@openmetadata.org` /
   `admin`. **Change this password immediately** if you leave the stack
   running past a quick test, since it's reachable on your local network
   by default.
5. Get an ingestion JWT token: Settings → Bots → `ingestion-bot` → copy the
   JWT token. Set it as an environment variable:
   ```powershell
   $env:OPENMETADATA_JWT_TOKEN = "your_token_here"
   ```
6. Run the ingestion pipeline (catalogs the real SQLite database from the
   SaaS subscription metrics project):
   ```bash
   pip install "openmetadata-ingestion[sqlite]~=1.5"
   metadata ingest -c ingestion/sqlite_ingestion.yaml
   ```
7. Add the business glossary and column descriptions:
   ```bash
   pip install requests
   python ingestion/add_business_glossary.py
   ```
8. When you're done, tear the stack down (it's resource-heavy to leave
   running):
   ```bash
   metadata docker down
   ```
