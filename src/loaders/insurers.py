
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# insurers.csv schema (uses res.partner as Insurer, is_company= True, supplier_rank=1)
# external_id,name,email,phone,street
# INS_RAMA,RAMA,,,

def load_insurers(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        vals = {
            "name": str(row["name"]).strip(),
            "is_company": True,
            "supplier_rank": 1,
            "email": str(row.get("email","")).strip() or False,
            "phone": str(row.get("phone","")).strip() or False,
            "street": str(row.get("street","")).strip() or False,
            "customer_rank": 0,
        }
        if dry_run:
            log.info(f"[DRY-RUN] insurer upsert {row['external_id']} -> {vals}")
            continue
        rec_id = client.upsert_by_external_id("res.partner", row["external_id"], vals)
        log.info(f"Insurer upserted id={rec_id} ext={row['external_id']}")
