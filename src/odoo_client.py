
import requests
from typing import List, Dict, Any, Optional
from .config import Settings
from .utils.logging import get_logger

log = get_logger(__name__)

class OdooClient:
    def __init__(self):
        self.url = Settings.ODOO_URL.rstrip('/')
        self.db = Settings.ODOO_DB
        self.username = Settings.ODOO_USERNAME
        self.password = Settings.ODOO_PASSWORD
        self.uid = None
        self.session = requests.Session()
        if Settings.ODOO_TRANSPORT.lower() != "jsonrpc":
            log.warning("REST transport selected, but only JSON-RPC is implemented in this starter. "
                        "Please extend OdooClient with REST if you have a REST plugin.")
        self._authenticate()

    def _json_rpc(self, endpoint: str, method: str, params: Dict[str, Any]) -> Any:
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": params,
            "id": 1,
        }
        resp = self.session.post(f"{self.url}{endpoint}", json=payload, timeout=60)
        resp.raise_for_status()
        res = resp.json()
        if "error" in res:
            raise RuntimeError(res["error"])
        return res["result"]

    def _authenticate(self):
        log.info("Authenticating to Odoo...")
        result = self._json_rpc(
            "/web/session/authenticate",
            "call",
            {"db": self.db, "login": self.username, "password": self.password}
        )
        self.uid = result.get("uid")
        if not self.uid:
            raise RuntimeError("Authentication failed")
        log.info(f"Authenticated uid={self.uid}")

    def call_kw(self, model: str, method: str, args: List[Any], kwargs: Optional[Dict[str, Any]] = None) -> Any:
        return self._json_rpc(
            "/web/dataset/call_kw",
            "call",
            {"model": model, "method": method, "args": args, "kwargs": kwargs or {}}
        )

    # Helpers
    def search(self, model: str, domain: List[Any], fields: Optional[List[str]] = None, limit: int = 0) -> Any:
        return self.call_kw(model, "search_read", [domain], {"fields": fields or [], "limit": limit})

    def create(self, model: str, vals: Dict[str, Any]) -> int:
        return self.call_kw(model, "create", [[vals]], {})

    def write(self, model: str, rec_id: int, vals: Dict[str, Any]) -> bool:
        return self.call_kw(model, "write", [[rec_id], vals], {})

    def upsert_by_external_id(self, model: str, external_id: str, vals: Dict[str, Any], external_field: str = "x_external_id") -> int:
        # Ensure the model has a custom field (Char) named external_field and it's unique.
        found = self.search(model, [(external_field, "=", external_id)], fields=["id"])
        if found:
            rec_id = found[0]["id"]
            self.write(model, rec_id, vals)
            return rec_id
        else:
            vals[external_field] = external_id
            return self.create(model, vals)

    def get_m2o_id(self, model: str, name: str, name_field: str = "name") -> Optional[int]:
        res = self.search(model, [(name_field, "=", name)], fields=["id"], limit=1)
        return res[0]["id"] if res else None
