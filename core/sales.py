from datetime import date, datetime, timezone
from config import DATA_DIR
from core.storage import read_json, write_json

SALES_FILE = DATA_DIR / "sales.json"

def get_sales() -> list[dict]:
    return read_json(SALES_FILE, [])

def reset_sales() -> list[dict]:
    write_json(SALES_FILE, [])
    return []

def sales_summary(date_value: str | None = None) -> dict:
    if not date_value:
        date_value = date.today().isoformat()
    try:
        datetime.strptime(date_value, "%Y-%m-%d")
    except ValueError:
        return {"ok": False, "error": "invalid_date", "message": "Date must use YYYY-MM-DD format."}
    sales = [s for s in get_sales() if s["timestamp"][:10] == date_value]
    totals = {}
    for sale in sales:
        for line in sale["items"]:
            totals[line["name"]] = totals.get(line["name"], 0) + line["quantity"]
    top = sorted(totals.items(), key=lambda value: (-value[1], value[0]))
    total_sales = sum(s["total"] for s in sales)
    total_cost = sum(s["cost_total"] for s in sales)
    return {"ok": True, "date": date_value, "total_sales": total_sales,
            "number_of_bills": len(sales), "total_cost": total_cost,
            "profit": total_sales - total_cost,
            "top_selling_products": [{"name": name, "quantity": qty} for name, qty in top[:5]]}
