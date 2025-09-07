
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# patients.csv schema (res.partner customer)
# external_id,name,phone,email,pricelist_external_id
# PT_0001,John Doe,0788...,john@example.com,PL_RAMA

def load_patients(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        pricelist_id = None
        if row.get("pricelist_external_id",""):
            pl = client.search("product.pricelist", [("x_external_id", "=", row["pricelist_external_id"])], fields=["id"], limit=1)
            pricelist_id = pl[0]["id"] if pl else None
        vals = {
            "name": str(row["name"]).strip(),
            "customer_rank": 1,
            "phone": str(row.get("phone","")).strip() or False,
            "email": str(row.get("email","")).strip() or False,
            "property_product_pricelist": pricelist_id,
        }
        if dry_run:
            log.info(f"[DRY-RUN] patient upsert {row['external_id']} -> {vals}")
            continue
        rec_id = client.upsert_by_external_id("res.partner", row["external_id"], vals)
        log.info(f"Patient upserted id={rec_id} ext={row['external_id']}")
