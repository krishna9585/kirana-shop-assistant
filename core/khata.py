from datetime import datetime, timezone
from pathlib import Path
from config import DATA_DIR
from core.storage import read_json, write_json

KHATA_FILE = DATA_DIR / "khata.json"

def get_khata() -> dict:
    return read_json(KHATA_FILE, {"customers": []})

def reset_khata() -> dict:
    data = {"customers": []}
    write_json(KHATA_FILE, data)
    return data

def _find(data: dict, name: str) -> dict | None:
    for customer in data["customers"]:
        if customer["name"].strip().lower() == name.strip().lower():
            return customer
    return None

def add_credit(name: str, amount: int) -> dict:
    if not name.strip():
        return {"ok": False, "error": "invalid_customer", "message": "Customer name is required."}
    if amount <= 0:
        return {"ok": False, "error": "invalid_amount", "message": "Credit amount must be positive."}
    data = get_khata()
    customer = _find(data, name)
    if not customer:
        customer = {"name": name.strip(), "balance": 0, "transactions": []}
        data["customers"].append(customer)
    entry = {"type": "credit", "amount": amount,
             "timestamp": datetime.now(timezone.utc).isoformat()}
    customer["transactions"].append(entry)
    customer["balance"] += amount
    write_json(KHATA_FILE, data, backup=True)
    return {"ok": True, "customer": customer["name"], "balance": customer["balance"], "transaction": entry}

def record_payment(name: str, amount: int) -> dict:
    if amount <= 0:
        return {"ok": False, "error": "invalid_amount", "message": "Payment amount must be positive."}
    data = get_khata()
    customer = _find(data, name)
    if not customer:
        return {"ok": False, "error": "customer_not_found", "message": f"No khata record found for {name}."}
    if amount > customer["balance"]:
        return {"ok": False, "error": "payment_exceeds_balance", "message": "Payment cannot exceed the outstanding balance."}
    entry = {"type": "payment", "amount": amount,
             "timestamp": datetime.now(timezone.utc).isoformat()}
    customer["transactions"].append(entry)
    customer["balance"] -= amount
    write_json(KHATA_FILE, data, backup=True)
    return {"ok": True, "customer": customer["name"], "balance": customer["balance"], "transaction": entry}
