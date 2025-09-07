
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# accounts.csv schema:
# external_id,code,name,user_type,deprecated
# ACC_CONSULT,7001,Consultation Revenue,Income,false

def load_accounts(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        vals = {
            "code": str(row["code"]).strip(),
            "name": str(row["name"]).strip(),
            "user_type_id": client.get_m2o_id("account.account.type", str(row["user_type"]).strip(), name_field="name"),
            "deprecated": str(row.get("deprecated", "")).lower() in ("true", "1", "yes"),
        }
        if dry_run:
            log.info(f"[DRY-RUN] account upsert {row['external_id']} -> {vals}")
            continue
        rec_id = client.upsert_by_external_id("account.account", row["external_id"], vals)
        log.info(f"Account upserted id={rec_id} ext={row['external_id']}")
