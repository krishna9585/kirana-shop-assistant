from datetime import date
from core.inventory import get_products

def expiry_alerts() -> dict:
    today = date.today()
    soon = []
    expired = []
    for product in get_products():
        if not product["expiry_date"]:
            continue
        expiry = date.fromisoformat(product["expiry_date"])
        delta = (expiry - today).days
        entry = {"name": product["name_en"], "expiry_date": product["expiry_date"], "days": delta}
        if delta < 0:
            expired.append(entry)
        elif delta <= 2:
            soon.append(entry)
    return {"ok": True, "expired": expired, "expiring_soon": soon}
