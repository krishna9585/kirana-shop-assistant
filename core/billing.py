import threading
import uuid
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Optional

from config import DATA_DIR
from core.inventory import get_products, save_products
from core.storage import read_json, write_json

PENDING_FILE = DATA_DIR / "pending_bills.json"
SALES_FILE = DATA_DIR / "sales.json"
_bill_lock = threading.RLock()

def _money(value) -> int:
    return int(Decimal(str(value)))

def get_pending() -> dict:
    return read_json(PENDING_FILE, {})

def create_bill(items: list[dict]) -> dict:
    if not items:
        return {"ok": False, "error": "empty_bill", "message": "A bill must contain at least one product."}
    if len(items) > 50:
        return {"ok": False, "error": "too_many_items", "message": "A bill cannot contain more than 50 lines."}

    with _bill_lock:
        products = get_products()
        product_map = {p["id"]: p for p in products}
        alias_map = {}
        for p in products:
            for name in [p["name_en"], p["name_te"], p["name_hi"], p["name_ta"], *p["aliases"]]:
                alias_map[str(name).lower()] = p

        lines = []
        for raw in items:
            name = str(raw.get("name", "")).strip().lower()
            quantity = raw.get("quantity")
            try:
                qty = Decimal(str(quantity))
            except Exception:
                return {"ok": False, "error": "invalid_quantity", "message": "Quantity must be a positive number."}
            if qty <= 0 or not qty.is_finite():
                return {"ok": False, "error": "invalid_quantity", "message": "Quantity must be positive."}
            product = alias_map.get(name)
            if not product:
                from core.inventory import find_product
                product = find_product(name)
            if not product:
                return {"ok": False, "error": "unknown_product",
                        "message": f"I could not identify '{raw.get('name', '')}'. Please clarify.",
                        "name": str(raw.get("name", ""))}
            if qty > Decimal(str(product["quantity"])):
                return {"ok": False, "error": "insufficient_stock",
                        "message": f"Only {product['quantity']} {product['unit']} of {product['name_en']} is available.",
                        "product": product["name_en"], "available_quantity": product["quantity"],
                        "unit": product["unit"]}
            subtotal = _money(Decimal(str(product["price"])) * qty)
            lines.append({"product_id": product["id"], "name": product["name_en"], "quantity": float(qty),
                          "unit": product["unit"], "unit_price": product["price"], "subtotal": subtotal})

        bill_id = f"BILL-{uuid.uuid4().hex[:10].upper()}"
        total = sum(line["subtotal"] for line in lines)
        pending = get_pending()
        pending[bill_id] = {"bill_id": bill_id, "items": lines, "total": total,
                            "status": "pending", "created_at": datetime.now(timezone.utc).isoformat(),
                            "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()}
        write_json(PENDING_FILE, pending)
        return {"ok": True, "bill_id": bill_id, "items": lines, "total": total,
                "status": "pending", "approval_required": True}

def approve_bill(bill_id: str, decision: str) -> dict:
    decision = decision.lower()
    if decision not in ("yes", "approve", "no", "reject", "cancel"):
        return {"ok": False, "error": "invalid_decision", "message": "Decision must be approve or reject."}
    if decision in ("no", "reject", "cancel"):
        with _bill_lock:
            pending = get_pending()
            bill = pending.pop(bill_id, None)
            write_json(PENDING_FILE, pending)
            if not bill:
                return {"ok": False, "error": "bill_not_found", "message": "No pending bill with that ID was found."}
            bill["status"] = "rejected"
            return {"ok": True, "bill_id": bill_id, "status": "rejected", "message": "Bill rejected. No stock or sale changed."}

    with _bill_lock:
        pending = get_pending()
        bill = pending.get(bill_id)
        if not bill:
            sales = read_json(SALES_FILE, [])
            if any(sale["bill_id"] == bill_id for sale in sales):
                return {"ok": False, "error": "duplicate_approval", "message": "This bill was already approved."}
            return {"ok": False, "error": "bill_not_found", "message": "No pending bill with that ID was found."}
        expires = datetime.fromisoformat(bill["expires_at"])
        if datetime.now(timezone.utc) > expires:
            pending.pop(bill_id, None)
            write_json(PENDING_FILE, pending)
            return {"ok": False, "error": "bill_expired", "message": "The pending bill expired. Please create it again."}

        products = get_products()
        product_map = {p["id"]: p for p in products}
        for line in bill["items"]:
            product = product_map.get(line["product_id"])
            if not product or Decimal(str(product["quantity"])) < Decimal(str(line["quantity"])):
                return {"ok": False, "error": "insufficient_stock",
                        "message": f"Stock changed before approval. {line['name']} no longer has enough quantity."}
        for line in bill["items"]:
            product = product_map[line["product_id"]]
            if product["unit"] in ("kg", "litre"):
                remaining = Decimal(str(product["quantity"])) - Decimal(str(line["quantity"]))
                product["quantity"] = float(remaining)
            else:
                product["quantity"] = int(Decimal(str(product["quantity"])) - Decimal(str(line["quantity"])))
        save_products(products)
        cost_total = sum(_money(Decimal(str(product_map[line["product_id"]]["cost_price"])) * Decimal(str(line["quantity"])))
                         for line in bill["items"])
        sale = {"bill_id": bill_id, "items": bill["items"], "total": bill["total"],
                "cost_total": cost_total, "profit": bill["total"] - cost_total,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "completed"}
        sales = read_json(SALES_FILE, [])
        sales.append(sale)
        write_json(SALES_FILE, sales, backup=True)
        pending.pop(bill_id, None)
        write_json(PENDING_FILE, pending)
        return {"ok": True, "bill_id": bill_id, "status": "completed", "receipt": sale,
                "updated_inventory": products}
