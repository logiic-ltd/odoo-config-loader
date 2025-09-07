
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    ODOO_URL = os.getenv("ODOO_URL")
    ODOO_DB = os.getenv("ODOO_DB")
    ODOO_USERNAME = os.getenv("ODOO_USERNAME")
    ODOO_PASSWORD = os.getenv("ODOO_PASSWORD")
    ODOO_TRANSPORT = os.getenv("ODOO_TRANSPORT", "jsonrpc")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    DEFAULT_CURRENCY = os.getenv("DEFAULT_CURRENCY", "RWF")
