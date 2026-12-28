from datetime import date, timedelta
from difflib import SequenceMatcher
from pathlib import Path
from typing import Optional

from config import DATA_DIR
from core.storage import read_json, write_json

PRODUCTS_FILE = DATA_DIR / "products.json"

def seed_products() -> list[dict]:
    today = date.today()
    items = [
        ("Rice", "బియ్యం", "चावल", "அரிசி", ["rice", "biyyam", "biyam", "chawal", "arisi"], "kg", 60, 42, 100, 20),
        ("Soap", "సబ్బు", "साबुन", "சோப்பு", ["soap", "sabbu", "sabbulu", "sabun", "soppu"], "piece", 35, 22, 50, 10),
        ("Sugar", "చక్కెర", "चीनी", "சர்க்கரை", ["sugar", "chakkera", "chini", "sakkarai"], "kg", 48, 38, 80, 15),
        ("Atta", "ఆటా", "आटा", "ஆட்டா மாவு", ["atta", "flour", "aata"], "kg", 52, 40, 60, 12),
        ("Dal", "పప్పు", "दाल", "பருப்பு", ["dal", "pappu", "paruppu"], "kg", 140, 112, 45, 10),
        ("Oil", "నూనె", "तेल", "எண்ணெய்", ["oil", "noone", "tel", "ennai"], "litre", 180, 150, 35, 8),
        ("Milk", "పాలు", "दूध", "பால்", ["milk", "paalu", "palu", "doodh", "pal"], "litre", 58, 48, 4, 10),
        ("Curd", "పెరుగు", "दही", "தயிர்", ["curd", "perugu", "dahi", "thayir"], "litre", 70, 55, 3, 8),
        ("Bread", "బ్రెడ్", "ब्रेड", "ரொட்டி", ["bread", "bred", "brade", "rotti"], "packet", 45, 32, 2, 8),
        ("Eggs", "గుడ్లు", "अंडे", "முட்டை", ["egg", "eggs", "gudlu", "ande", "muttai"], "piece", 9, 7, 120, 24),
        ("Tea Powder", "టీ పౌడర్", "चाय पत्ती", "தேயிலை தூள்", ["tea", "tea powder", "chai patti", "theiyilai"], "packet", 120, 95, 25, 5),
        ("Coffee", "కాఫీ", "कॉफी", "காபி", ["coffee", "kaapi", "kapi"], "packet", 180, 145, 15, 4),
        ("Salt", "ఉప్పు", "नमक", "உப்பு", ["salt", "uppu", "namak", "uppu tamil"], "packet", 24, 16, 40, 8),
        ("Turmeric", "పసుపు", "हल्दी", "மஞ்சள்", ["turmeric", "pasupu", "haldi", "manjal"], "packet", 38, 28, 30, 6),
        ("Chilli Powder", "ఎర్రగడ్డ పౌడర్", "मिर्च पाउडर", "மிளகாய் தூள்", ["chilli", "chilli powder", "mirchi", "milagai"], "packet", 55, 42, 28, 6),
        ("Onions", "ఉల్లిపాయలు", "प्याज", "வெங்காயம்", ["onion", "onions", "ullipayalu", "pyaz", "vengayam"], "kg", 42, 32, 50, 10),
        ("Potatoes", "బంగాళాదుంపలు", "आलू", "உருளைக்கிழங்கு", ["potato", "potatoes", "bangaladumpa", "aloo", "urulai"], "kg", 38, 28, 55, 10),
        ("Biscuits", "బిస్కట్లు", "बिस्कुट", "பிஸ்கட்", ["biscuit", "biscuits", "bisket", "bisketulu"], "packet", 20, 13, 60, 12),
        ("Shampoo", "షాంపూ", "शैम्पू", "ஷாம்பு", ["shampoo", "shampoo bottle", "shampu"], "piece", 95, 72, 20, 5),
        ("Detergent", "డిటర్జెంట్", "डिटर्जेंट", "சவர்க்காரம்", ["detergent", "savarakarai", "washing powder"], "packet", 110, 85, 24, 5),
    ]
    result = []
    for i, (name, te, hi, ta, aliases, unit, price, cost, qty, reorder) in enumerate(items, 1):
        expiry = None
        if name == "Milk": expiry = (today + timedelta(days=1)).isoformat()
        if name == "Curd": expiry = (today + timedelta(days=2)).isoformat()
        if name == "Bread": expiry = (today + timedelta(days=1)).isoformat()
        result.append({
            "id": f"P{i:03}", "name_en": name, "name_te": te, "name_hi": hi, "name_ta": ta,
            "aliases": aliases, "unit": unit, "price": price, "cost_price": cost,
            "quantity": qty, "reorder_level": reorder, "expiry_date": expiry,
        })
    return result

def get_products() -> list[dict]:
    return read_json(PRODUCTS_FILE, [])

def save_products(products: list[dict]) -> None:
    write_json(PRODUCTS_FILE, products, backup=True)

def reset_products() -> list[dict]:
    products = seed_products()
    save_products(products)
    return products

def find_product(query: str) -> Optional[dict]:
    query = (query or "").strip().lower()
    if not query:
        return None
    best = None
    best_score = 0.0
    for product in get_products():
        candidates = [product["name_en"], product["name_te"], product["name_hi"], product["name_ta"], *product["aliases"]]
        score = max(SequenceMatcher(None, query, str(candidate).lower()).ratio() for candidate in candidates)
        if query in [str(candidate).lower() for candidate in candidates]:
            score = 1.0
        if score > best_score:
            best_score = score
            best = product
    if best_score >= 0.72:
        return best
    return None

def check_stock(item: str) -> dict:
    product = find_product(item)
    if not product:
        return {"ok": False, "error": "unknown_product", "message": f"I could not identify '{item}'. Please clarify the product."}
    return {"ok": True, "product": product["name_en"], "quantity": product["quantity"],
            "unit": product["unit"], "selling_price": product["price"],
            "reorder_level": product["reorder_level"]}

def low_stock(limit: Optional[int] = None) -> dict:
    products = get_products()
    selected = [p for p in products if p["quantity"] < p["reorder_level"]]
    if limit is not None:
        selected = selected[:limit]
    return {"ok": True, "count": len(selected), "products": [
        {"name": p["name_en"], "quantity": p["quantity"], "unit": p["unit"],
         "price": p["price"], "reorder_level": p["reorder_level"],
         "suggested_quantity": max(p["reorder_level"] * 2 - p["quantity"], 1)}
        for p in selected
    ]}
