
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# pricelists.csv schema:
# external_id,name,currency,discount_policy
# PL_SELF_PAY,Self-Pay,RWF,without_discount
# PL_RAMA,RAMA Tariff,RWF,without_discount

def load_pricelists(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        currency_id = client.get_m2o_id("res.currency", str(row.get("currency", "RWF")).strip(), name_field="name")
        vals = {
            "name": str(row["name"]).strip(),
            "currency_id": currency_id,
            "discount_policy": str(row.get("discount_policy", "without_discount")).strip(),
        }
        if dry_run:
            log.info(f"[DRY-RUN] pricelist upsert {row['external_id']} -> {vals}")
            continue
        rec_id = client.upsert_by_external_id("product.pricelist", row["external_id"], vals)
        log.info(f"Pricelist upserted id={rec_id} ext={row['external_id']}")
