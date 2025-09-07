
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# coverage_rules.csv (generic example; storing rules in a custom model x_insurance_rule)
# external_id,insurer_external_id,product_external_id,coverage_percent,is_excluded
# COV_RAMA_CONSULT,INS_RAMA,PRD_CONSULT_OPD,80,False
# COV_RAMA_DRUG_X,INS_RAMA,PRD_DRUG_AMOX,0,True

def load_coverage_rules(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        insurer = client.search("res.partner", [("x_external_id", "=", row["insurer_external_id"])], fields=["id"], limit=1)
        product = client.search("product.product", [("x_external_id", "=", row["product_external_id"])], fields=["id"], limit=1)
        vals = {
            "insurer_id": insurer[0]["id"] if insurer else None,
            "product_id": product[0]["id"] if product else None,
            "coverage_percent": float(row.get("coverage_percent", 0) or 0),
            "is_excluded": str(row.get("is_excluded","")).lower() in ("true","1","yes"),
        }
        if dry_run:
            log.info(f"[DRY-RUN] coverage rule upsert {row['external_id']} -> {vals}")
            continue
        # Requires a custom model x_insurance_rule with fields: insurer_id (m2o res.partner), product_id (m2o product.product),
        # coverage_percent (float), is_excluded (bool), x_external_id (char unique).
        rec_id = client.upsert_by_external_id("x_insurance_rule", row["external_id"], vals)
        log.info(f"Coverage rule upserted id={rec_id} ext={row['external_id']}")
