
from ..utils.csvio import read_csv
from ..odoo_client import OdooClient
from ..utils.logging import get_logger

log = get_logger(__name__)

# journals.csv schema:
# external_id,name,type,code,default_account_external_id
# JRN_OUTPAT,Outpatient Services,sale,OUTP,ACC_CONSULT

def load_journals(client: OdooClient, csv_path: str, dry_run: bool = False):
    df = read_csv(csv_path)
    for _, row in df.iterrows():
        default_acc_id = None
        if row.get("default_account_external_id", ""):
            # find account by external id
            res = client.search("account.account", [("x_external_id", "=", row["default_account_external_id"])], fields=["id"], limit=1)
            default_acc_id = res[0]["id"] if res else None

        vals = {
            "name": str(row["name"]).strip(),
            "type": str(row["type"]).strip(),  # sale, purchase, cash, bank, general
            "code": str(row["code"]).strip(),
            "default_account_id": default_acc_id,
        }
        if dry_run:
            log.info(f"[DRY-RUN] journal upsert {row['external_id']} -> {vals}")
            continue
        rec_id = client.upsert_by_external_id("account.journal", row["external_id"], vals)
        log.info(f"Journal upserted id={rec_id} ext={row['external_id']}")
