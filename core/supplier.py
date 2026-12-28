from core.inventory import low_stock
from core.language import product_name, unit_name

def draft_supplier_message(language: str = "en") -> dict:
    result = low_stock()
    intro = {
        "te": "సరఫరాదారుకి ఆర్డర్:", "hi": "आपूर्तिकर्ता ऑर्डर:",
        "ta": "சப்ளையர் ஆர்டர்:", "en": "Supplier order:"
    }[language if language in ("te", "hi", "ta", "en") else "en"]
    lines = [intro]
    for item in result["products"]:
        lines.append(f"- {product_name(item['name'], language)}: {item['suggested_quantity']} {unit_name(item['unit'], language)}")
    lines.append({
        "te": "లభ్యత మరియు డెలివరీని దయచేసి నిర్ధారించండి.",
        "hi": "कृपया उपलब्धता और डिलीवरी की पुष्टि करें।",
        "ta": "கிடைக்கும் நிலை மற்றும் விநியோகத்தை உறுதிப்படுத்தவும்.",
        "en": "Please confirm availability and delivery.",
    }[language if language in ("te", "hi", "ta", "en") else "en"])
    return {"ok": True, "draft": "\n".join(lines), "items": result["products"], "sent": False}
