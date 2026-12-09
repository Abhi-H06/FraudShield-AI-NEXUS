# FraudShield AI 7
Educational prototype. Fresh database; does not migrate V6 or retain its TOTP/WebSocket functionality. Python 3.12 recommended for SHAP compatibility, Node.js 22 LTS or newer compatible release.

PowerShell from extracted project root:
```
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cd frontend
npm install
npm run build
cd ..
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8013
```
Open http://127.0.0.1:8013. First account becomes admin. Use a unique password (10+ chars). SQLite is default for easy demo. To use MySQL, install MySQL 8, create database fraudshield7 and a dedicated local user with privileges on that database, then before launching set `$env:DATABASE_URL='mysql+pymysql://shield:YOUR_URL_ENCODED_PASSWORD@127.0.0.1:3306/fraudshield7'`. Never commit credentials. Restart server after changes.

PaySim: obtain the public synthetic dataset from https://www.kaggle.com/datasets/ealaxi/paysim1 and save CSV as datasets/paysim.csv. Restart to train; default first 1 million rows; random stratified holdout, not chronological validation. Demo fallback uses generated data. Payment channels are approximated to PaySim types and balances are illustrative; scores are not calibrated or validated for Indian banking. SHAP values are log-odds contributions. Network is observed simulated account links, not a fraud-ring classifier. Profiles cover recent 500 transactions. Assistant is rule-based and ignores free-form question semantics. PDF contains recent transaction summary and table.

SMTP: set SMTP_HOST, SMTP_PORT, SMTP_FROM, SMTP_USER, SMTP_PASSWORD, ALERT_TO as PowerShell environment variables before launch. Manual simulated payments scoring >=70 trigger email; batch generation does not. Use a test mailbox. No real payments. Local-only demo: no production hardening, no MFA, no live streaming, no durable sessions. Do not expose publicly.

## X edition additions
Use a fresh database (default shieldx.db). Start with port 8016 instead of 8013. First local registration is admin; subsequent registrations are customers. Admin can cycle roles to analyst/admin/customer. Customer payments are scoped to the signed-in sender. Case Center supports graph cycles, shared recipients, PageRank and review decisions. Threat Lab accepts simulated device and region labels; try two different devices and regions. Dashboard polls every five seconds. Docker: `docker build -t fraudshield-x .` then `docker run --rm -p 127.0.0.1:8016:8016 fraudshield-x` (ephemeral database unless mounted). All payments are simulations, not actual fund transfers. No LLM, TOTP, Kafka, Redis, Neo4j, deep learning or actual threat feed in this build. Do not expose publicly. No runtime or frontend build verification performed.

## X Pro frontend refresh
Responsive compact navigation, live-data risk and channel charts, searchable transaction preview, risk filtering and SHAP navigation. The default database is shieldxpro.db; previous installations are not modified. Run on port 8016. The existing backend remains a simulated educational prototype; no LLM, TOTP or real bank integration is added by this UI refresh.

## Nexus edition
Use port 8016 instead of the previous port. New SQLite database: shieldnexus.db. Start live simulation from Overview (admin only); it generates 30 demo payments every 8 seconds while the page is open. WebSocket checks database changes every 2 seconds, with 10-second polling fallback. The schematic map assigns cities by transaction ID, not real geolocation. High-risk new simulated payments are marked held; others approved. No actual funds move.

Optional genuine local LLM: install Ollama, run `ollama pull llama3.2`, then in PowerShell set `$env:OLLAMA_MODEL='llama3.2'` before starting uvicorn. The assistant sends the latest 30 authorized records to the configured Ollama endpoint. Without Ollama it explicitly returns a database summary. Docker: `docker compose up --build` (local only; no Ollama service included). Do not expose this demo publicly: first account becomes admin, sessions are in memory, TLS and production hardening are not included.
