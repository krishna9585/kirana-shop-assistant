import ast
from pathlib import Path

from core.inventory import reset_products, low_stock, find_product
from core.billing import create_bill, approve_bill
from core.sales import reset_sales
from core.khata import reset_khata, add_credit, record_payment, get_khata
from core.expiry import expiry_alerts
from core.supplier import draft_supplier_message

def setup_function():
    reset_products()
    reset_sales()
    reset_khata()

def test_bill_225_pending_no_stock_change():
    before = find_product("Rice")["quantity"]
    result = create_bill([{"name": "Rice", "quantity": 2}, {"name": "Soap", "quantity": 3}])
    assert result["ok"] and result["total"] == 225
    assert find_product("Rice")["quantity"] == before

def test_approve_reduces_stock_and_duplicate_is_blocked():
    result = create_bill([{"name": "Rice", "quantity": 2}, {"name": "Soap", "quantity": 3}])
    approved = approve_bill(result["bill_id"], "yes")
    assert approved["ok"] and approved["status"] == "completed"
    assert find_product("Rice")["quantity"] == 98
    assert find_product("Soap")["quantity"] == 47
    duplicate = approve_bill(result["bill_id"], "yes")
    assert not duplicate["ok"] and duplicate["error"] == "duplicate_approval"

def test_reject_no_change():
    before = find_product("Rice")["quantity"]
    bill = create_bill([{"name": "Rice", "quantity": 2}])
    result = approve_bill(bill["bill_id"], "no")
    assert result["status"] == "rejected"
    assert find_product("Rice")["quantity"] == before

def test_insufficient_and_invalid_quantities():
    assert not create_bill([{"name": "Rice", "quantity": 101}])["ok"]
    assert not create_bill([{"name": "Rice", "quantity": 0}])["ok"]
    assert not create_bill([{"name": "Rice", "quantity": -1}])["ok"]
    assert not create_bill([])["ok"]

def test_unknown_and_fuzzy_product_safe():
    assert not create_bill([{"name": "Moon Dust", "quantity": 1}])["ok"]
    assert find_product("biyyam")["name_en"] == "Rice"

def test_initial_low_stock_exactly_three():
    result = low_stock()
    assert result["count"] == 3
    names = {p["name"] for p in result["products"]}
    assert names == {"Milk", "Curd", "Bread"}

def test_sales_profit_and_summary():
    bill = create_bill([{"name": "Rice", "quantity": 2}, {"name": "Soap", "quantity": 3}])
    approve_bill(bill["bill_id"], "yes")
    from core.sales import sales_summary
    result = sales_summary()
    assert result["total_sales"] == 225
    assert result["number_of_bills"] == 1
    assert result["profit"] == 225 - (2 * 42 + 3 * 22)
    assert result["top_selling_products"]

def test_supplier_draft_does_not_send():
    draft = draft_supplier_message("en")
    assert "Supplier order:" in draft["draft"]
    assert draft["sent"] is False
    assert "Milk" in draft["draft"] and "Curd" in draft["draft"] and "Bread" in draft["draft"]

def test_khata_credit_and_payment():
    assert add_credit("Ramesh", 500)["balance"] == 500
    assert record_payment("Ramesh", 200)["balance"] == 300
    assert get_khata()["customers"][0]["transactions"][1]["type"] == "payment"

def test_expiry_milk_curd_bread():
    result = expiry_alerts()
    names = {p["name"] for p in result["expiring_soon"]}
    assert {"Milk", "Curd", "Bread"} <= names

def test_mcp_source_exposes_exactly_four_tools():
    path = Path(__file__).resolve().parents[1] / "server.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    tools = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr == "tool"
                   for d in node.decorator_list):
                tools.append(node.name)
    assert sorted(tools) == ["check_stock", "create_bill", "low_stock", "sales_summary"]
