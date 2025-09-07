
import argparse
from .odoo_client import OdooClient
from .loaders.accounts import load_accounts
from .loaders.journals import load_journals
from .loaders.products import load_products
from .loaders.pricelists import load_pricelists
from .loaders.pricelist_items import load_pricelist_items
from .loaders.insurers import load_insurers
from .loaders.coverage_rules import load_coverage_rules
from .loaders.patients import load_patients
from .utils.logging import get_logger

log = get_logger(__name__)

def parse_args():
    p = argparse.ArgumentParser(description="Odoo Config Loader (CSV → API)")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_common(sp):
        sp.add_argument("--csv", help="Path to CSV", required=False)
        sp.add_argument("--dry-run", action="store_true", help="Do not write to Odoo")

    add_common(sub.add_parser("load-accounts"))
    add_common(sub.add_parser("load-journals"))
    add_common(sub.add_parser("load-products"))
    add_common(sub.add_parser("load-pricelists"))
    add_common(sub.add_parser("load-pricelist-items"))
    add_common(sub.add_parser("load-insurers"))
    add_common(sub.add_parser("load-coverage-rules"))
    add_common(sub.add_parser("load-patients"))

    sp_all = sub.add_parser("sync-all")
    sp_all.add_argument("--dry-run", action="store_true")

    return p.parse_args()

def main():
    args = parse_args()
    client = OdooClient()

    if args.cmd == "load-accounts":
        load_accounts(client, args.csv or "data/accounts.csv", dry_run=args.dry_run)
    elif args.cmd == "load-journals":
        load_journals(client, args.csv or "data/journals.csv", dry_run=args.dry_run)
    elif args.cmd == "load-products":
        load_products(client, args.csv or "data/products.csv", dry_run=args.dry_run)
    elif args.cmd == "load-pricelists":
        load_pricelists(client, args.csv or "data/pricelists.csv", dry_run=args.dry_run)
    elif args.cmd == "load-pricelist-items":
        load_pricelist_items(client, args.csv or "data/pricelist_items.csv", dry_run=args.dry_run)
    elif args.cmd == "load-insurers":
        load_insurers(client, args.csv or "data/insurers.csv", dry_run=args.dry_run)
    elif args.cmd == "load-coverage-rules":
        load_coverage_rules(client, args.csv or "data/coverage_rules.csv", dry_run=args.dry_run)
    elif args.cmd == "load-patients":
        load_patients(client, args.csv or "data/patients.csv", dry_run=args.dry_run)
    elif args.cmd == "sync-all":
        # Order matters (FK dependencies)
        load_accounts(client, "data/accounts.csv", dry_run=args.dry_run)
        load_journals(client, "data/journals.csv", dry_run=args.dry_run)
        load_products(client, "data/products.csv", dry_run=args.dry_run)
        load_pricelists(client, "data/pricelists.csv", dry_run=args.dry_run)
        load_pricelist_items(client, "data/pricelist_items.csv", dry_run=args.dry_run)
        load_insurers(client, "data/insurers.csv", dry_run=args.dry_run)
        # coverage rules use a custom model x_insurance_rule
        load_coverage_rules(client, "data/coverage_rules.csv", dry_run=args.dry_run)
        load_patients(client, "data/patients.csv", dry_run=args.dry_run)
    else:
        raise SystemExit("Unknown command")

if __name__ == "__main__":
    main()
