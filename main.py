import io
import mimetypes
import uuid
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from agent import KiranaAgent
from core.inventory import get_products, reset_products, low_stock, find_product
from core.billing import approve_bill
from core.sales import reset_sales, sales_summary
from core.khata import get_khata, reset_khata, add_credit, record_payment
from core.expiry import expiry_alerts
from core.supplier import draft_supplier_message

app = FastAPI(title="Mana Kirana AI", version="1.0")
agent = KiranaAgent()

@app.on_event("startup")
def initialize_demo_data():
    from core.inventory import get_products, reset_products
    if not get_products():
        reset_products()
    agent.start_provider_probe()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost", "http://127.0.0.1"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    language: str = "en"
    session_id: str | None = None

class ApproveRequest(BaseModel):
    bill_id: str = Field(min_length=1, max_length=100)
    decision: str

class KhataRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    amount: int = Field(gt=0)

class RestockRequest(BaseModel):
    product_id: str
    quantity: float = Field(gt=0)

@app.get("/health")
def health():
    return {"status": "healthy", "mcp": "connected", "ai": agent.status()}

@app.get("/tools")
def tools():
    return {"ok": True, "count": 4, "tools": agent.mcp.discover()}

@app.post("/chat")
def chat(request: ChatRequest):
    session_id = request.session_id or str(uuid.uuid4())
    result = agent.process(request.message, request.language, session_id)
    return result

@app.post("/approve")
def approve(request: ApproveRequest):
    result = approve_bill(request.bill_id, request.decision)
    if not result["ok"]:
        raise HTTPException(status_code=409 if result["error"] in ("bill_not_found", "duplicate_approval") else 400, detail=result)
    return result

@app.get("/stock")
def stock():
    return {"ok": True, "products": get_products()}

@app.get("/low-stock")
def low_stock_api():
    return low_stock()

@app.get("/sales-summary")
def summary(date: str | None = None):
    return sales_summary(date)

@app.get("/expiry-alerts")
def expiry():
    return expiry_alerts()

@app.get("/khata")
def khata():
    data = get_khata()
    outstanding = sum(customer["balance"] for customer in data["customers"])
    return {"ok": True, "customers": data["customers"], "total_outstanding": outstanding}

@app.post("/khata")
def khata_credit(request: KhataRequest):
    result = add_credit(request.name, request.amount)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result)
    return result

@app.post("/khata/payment")
def khata_payment(request: KhataRequest):
    result = record_payment(request.name, request.amount)
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result)
    return result

@app.post("/photo")
async def photo(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail={"ok": False, "error": "invalid_image", "message": "No image uploaded."})
    content_type = file.content_type or mimetypes.guess_type(file.filename)[0]
    if content_type not in ("image/jpeg", "image/png", "image/webp"):
        raise HTTPException(status_code=400, detail={"ok": False, "error": "invalid_image", "message": "Only JPEG, PNG, or WebP images are allowed."})
    content = await file.read(5 * 1024 * 1024 + 1)
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail={"ok": False, "error": "image_too_large", "message": "Image must be 5MB or smaller."})
    if len(content) < 100:
        raise HTTPException(status_code=400, detail={"ok": False, "error": "invalid_image", "message": "The uploaded image is invalid."})
    return {"ok": False, "error": "vision_not_configured",
            "message": "Vision is unavailable. No product was identified and no bill was created."}

@app.post("/inventory/restock")
def restock(request: RestockRequest):
    products = get_products()
    product = next((p for p in products if p["id"] == request.product_id), None)
    if not product:
        raise HTTPException(status_code=404, detail={"ok": False, "error": "product_not_found"})
    product["quantity"] += request.quantity
    from core.inventory import save_products
    save_products(products)
    return {"ok": True, "product": product}

@app.post("/demo-reset")
def demo_reset():
    products = reset_products()
    reset_sales()
    reset_khata()
    from core.billing import PENDING_FILE
    from core.storage import write_json
    write_json(PENDING_FILE, {})
    return {"ok": True, "message": "Demo data reset.", "products": len(products)}

@app.get("/supplier-draft")
def supplier_draft(language: str = "en"):
    return draft_supplier_message(language)

static_dir = Path(__file__).resolve().parent / "static"
app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
