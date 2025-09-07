
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# pricelist_items.csv schema:
# external_id,pricelist_external_id,product_external_id,compute_price,fixed_price,percent_price
# PLI_RAMA_CONSULT,PL_RAMA,PRD_CONSULT_OPD,fixed,5000,
# PLI_RAMA_CBC,PL_RAMA,PRD_LAB_CBC,fixed,10000,
# PLI_RAMA_XRAY,PL_RAMA,PRD_IMG_XRAY,fixed,15000,
# PLI_SELF_CONSULT,PL_SELF_PAY,PRD_CONSULT_OPD,fixed,5000,

def load_pricelist_items(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        # Resolve pricelist
        pl = client.search("product.pricelist", [("x_external_id", "=", row["pricelist_external_id"])], fields=["id"], limit=1)
        prd = client.search("product.product", [("x_external_id", "=", row["product_external_id"])], fields=["id"], limit=1)
        pricelist_id = pl[0]["id"] if pl else None
        product_id = prd[0]["id"] if prd else None

        compute_price = str(row.get("compute_price", "fixed")).strip()  # fixed or percentage

        vals = {
            "pricelist_id": pricelist_id,
            "applied_on": "0_product_variant",
            "product_id": product_id,
            "compute_price": compute_price,
        }
        if compute_price == "fixed":
            vals["fixed_price"] = float(row.get("fixed_price", 0) or 0)
        else:
            vals["percent_price"] = float(row.get("percent_price", 0) or 0)

        if dry_run:
            log.info(f"[DRY-RUN] pricelist item upsert {row['external_id']} -> {vals}")
            continue
        rec_id = client.upsert_by_external_id("product.pricelist.item", row["external_id"], vals)
        log.info(f"Pricelist item upserted id={rec_id} ext={row['external_id']}")
