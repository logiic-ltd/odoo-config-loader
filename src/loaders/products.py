
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# products.csv schema:
# external_id,name,type,sales_price,income_account_external_id,uom,category,taxes
# PRD_CONSULT_OPD,Consultation (OPD),service,5000,ACC_CONSULT,Units,Healthcare,Tax 0%

def load_products(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        # Map income account
        income_acc_id = None
        if row.get("income_account_external_id", ""):
            res = client.search("account.account", [("x_external_id", "=", row["income_account_external_id"])], fields=["id"], limit=1)
            income_acc_id = res[0]["id"] if res else None

        # Map UoM
        uom_id = client.get_m2o_id("uom.uom", str(row.get("uom", "Units")).strip(), name_field="name")
        categ_id = client.get_m2o_id("product.category", str(row.get("category", "Healthcare")).strip(), name_field="name")

        # Taxes (comma-separated names)
        tax_ids = []
        taxes = [t.strip() for t in str(row.get("taxes", "")).split(",") if t.strip()]
        for t in taxes:
            tid = client.get_m2o_id("account.tax", t, name_field="name")
            if tid:
                tax_ids.append(tid)

        vals = {
            "name": str(row["name"]).strip(),
            "type": "service" if str(row["type"]).lower().strip() == "service" else "product",
            "list_price": float(row["sales_price"]),
            "categ_id": categ_id,
            "uom_id": uom_id,
            "taxes_id": [(6, 0, tax_ids)] if tax_ids else False,
            "property_account_income_id": income_acc_id,
            "sale_ok": True,
            "purchase_ok": False,
        }
        if dry_run:
            log.info(f"[DRY-RUN] product upsert {row['external_id']} -> {vals}")
            continue
        rec_id = client.upsert_by_external_id("product.product", row["external_id"], vals)
        log.info(f"Product upserted id={rec_id} ext={row['external_id']}")
