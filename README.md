
# Odoo Config Loader (CSV → API)

CSV-driven automation to configure Odoo for hospital billing (self‑pay + insured), aligned to Bahmni workflows.

## What it does
- Loads **Chart of Accounts & Journals**
- Creates/updates **Products/Services** (Consultation, Lab, Imaging, Inpatient, Drugs)
- Sets up **Pricelists & Pricelist Items** (per insurer tariff)
- Optionally loads **Insurers & Coverage Rules** (co‑pay %, exclusions)
- Idempotent **upsert** (safe to re-run)
- Dry‑run mode

## Quick start
1. Copy `.env.example` to `.env` and fill values.
2. Put your CSVs in `data/` (see sample files).
3. Create a venv, install deps:
   ```bash
   python -m venv .venv && . .venv/bin/activate
   pip install -r requirements.txt
   ```
4. Run (dry-run first):
   ```bash
   python -m src.main sync-all --dry-run
   python -m src.main sync-all
   ```

## CSVs
See `data/*.csv` for schemas and samples.

## Notes
- Uses **JSON‑RPC** (native Odoo API). If you have a REST plugin, you can implement a REST transport in `odoo_client.py` and switch via `.env` (`ODOO_TRANSPORT=rest`).
- Upsert key is `external_id` (your stable key). Avoid relying on DB ids.
