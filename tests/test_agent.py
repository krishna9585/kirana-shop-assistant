import pytest
from types import SimpleNamespace

import agent as agent_module
from agent import KiranaAgent
from core.billing import approve_bill
from core.inventory import reset_products
from core.khata import add_credit, reset_khata
from core.sales import reset_sales

REAL_MODEL_ATTEMPT = KiranaAgent._model_attempt


@pytest.fixture(autouse=True)
def isolate_data_and_disable_network(monkeypatch):
    reset_products()
    reset_sales()
    reset_khata()
    monkeypatch.setattr(KiranaAgent, "_model_attempt", lambda self, message, language: (None, None))


@pytest.mark.parametrize(
    ("language", "message", "script"),
    [
        ("te", "2 kg biyyam, 3 sabbulu bill chey", "రూ."),
        ("hi", "2 किलो चावल और 3 साबुन का बिल बनाओ", "₹"),
        ("ta", "2 கிலோ அரிசி மற்றும் 3 சோப்பு பில் செய்யவும்", "₹"),
        ("en", "Bill 2 kg rice and 3 soaps", "Rs225"),
    ],
)
def test_bill_reply_uses_selected_language_and_exact_total(language, message, script):
    result = KiranaAgent().process(message, language, f"bill-{language}")
    assert result["bill_card"]["total"] == 225
    assert result["approval_pending"] is True
    assert script in result["reply"]
    if language == "te":
        assert "ఆమోదించండి" in result["reply"]
    if language == "hi":
        assert "स्वीकृति" in result["reply"]
    if language == "ta":
        assert "ஒப்புதல்" in result["reply"]


@pytest.mark.parametrize(
    ("language", "message", "expected"),
    [
        ("te", "బియ్యం స్టాక్ ఎంత ఉంది?", "నిల్వ"),
        ("hi", "चावल का स्टॉक कितना है?", "स्टॉक"),
        ("ta", "அரிசி இருப்பு எவ்வளவு?", "இருப்பு"),
        ("en", "How much rice stock is available?", "stock"),
    ],
)
def test_stock_reply_uses_selected_language(language, message, expected):
    result = KiranaAgent().process(message, language, f"stock-{language}")
    assert result["language"] == language
    assert expected in result["reply"]
    assert result["tool_used"] == ["check_stock"]


@pytest.mark.parametrize(
    ("language", "expected"),
    [("te", "తక్కువ నిల్వ"), ("hi", "कम स्टॉक"), ("ta", "குறைந்த இருப்பு"), ("en", "Low-stock")],
)
def test_low_stock_reply_uses_selected_language(language, expected):
    result = KiranaAgent().process("Which products are low stock?", language, f"low-{language}")
    assert expected in result["reply"]
    assert result["tool_used"] == ["low_stock"]


@pytest.mark.parametrize(
    ("language", "expected"),
    [("te", "అమ్మకాలు"), ("hi", "बिक्री"), ("ta", "விற்பனை"), ("en", "sales")],
)
def test_sales_reply_uses_selected_language(language, expected):
    result = KiranaAgent().process("What are today's sales?", language, f"sales-{language}")
    assert expected in result["reply"]
    assert result["tool_used"] == ["sales_summary"]


@pytest.mark.parametrize(
    ("language", "message", "expected"),
    [
        ("te", "Ramesh udhari entha?", "రమేష్"),
        ("hi", "Ramesh ka udhaar kitna hai?", "रमेश"),
        ("ta", "Ramesh கடன் எவ்வளவு?", "ரமேஷ்"),
        ("en", "How much does Ramesh owe?", "Ramesh"),
    ],
)
def test_khata_reply_uses_selected_language(language, message, expected):
    add_credit("Ramesh", 500)
    result = KiranaAgent().process(message, language, f"khata-{language}")
    assert expected in result["reply"]
    assert "500" in result["reply"]


@pytest.mark.parametrize(
    ("language", "message", "expected"),
    [
        ("te", "100 కిలో బియ్యం బిల్ చేయి", "మాత్రమే"),
        ("hi", "100 किलो चावल का बिल बनाओ", "केवल"),
        ("ta", "100 கிலோ அரிசி பில் செய்யவும்", "மட்டுமே"),
        ("en", "Bill 100 kg rice", "Only"),
    ],
)
def test_oversell_error_localized_after_225_sale(language, message, expected):
    agent = KiranaAgent()
    bill = agent.process("Bill 2 kg rice and 3 soaps", "en", f"first-{language}")
    assert bill["bill_card"]["total"] == 225
    assert approve_bill(bill["bill_card"]["bill_id"], "yes")["ok"]
    result = agent.process(message, language, f"oversell-{language}")
    assert result["bill_card"] is None
    assert expected in result["reply"]
    assert result["language"] == language


def test_model_status_and_provider_success_state_without_real_network(monkeypatch):
    monkeypatch.setattr(agent_module, "GEMINI_API_KEY", "test-key-not-used")
    monkeypatch.setattr(agent_module, "GROQ_API_KEY", "")
    instance = KiranaAgent()
    monkeypatch.setattr(instance, "_model_attempt", REAL_MODEL_ATTEMPT.__get__(instance, KiranaAgent))
    monkeypatch.setattr(instance, "_provider_call", lambda provider, prompt: '{"tool":"check_stock","arguments":{"item":"Rice"}}')
    parsed, provider = instance._model_attempt("rice stock?", "te")
    assert parsed["tool"] == "check_stock"
    assert provider == "gemini"
    assert instance.status()["label"] == "Gemini Ready"


def test_groq_fallback_when_gemini_fails(monkeypatch):
    monkeypatch.setattr(agent_module, "GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.setattr(agent_module, "GROQ_API_KEY", "fake-groq-key")
    instance = KiranaAgent()
    monkeypatch.setattr(instance, "_model_attempt", REAL_MODEL_ATTEMPT.__get__(instance, KiranaAgent))

    def provider_call(provider, prompt):
        if provider == "gemini":
            raise RuntimeError("simulated provider outage")
        return '{"tool":"check_stock","arguments":{"item":"Rice"}}'

    monkeypatch.setattr(instance, "_provider_call", provider_call)
    parsed, provider = instance._model_attempt("rice stock?", "en")
    assert parsed["tool"] == "check_stock"
    assert provider == "groq"
    assert instance.status()["label"] == "Groq Ready"


def test_deterministic_status_when_all_configured_models_fail(monkeypatch):
    monkeypatch.setattr(agent_module, "GEMINI_API_KEY", "fake-gemini-key")
    monkeypatch.setattr(agent_module, "GROQ_API_KEY", "fake-groq-key")
    instance = KiranaAgent()
    monkeypatch.setattr(instance, "_model_attempt", REAL_MODEL_ATTEMPT.__get__(instance, KiranaAgent))
    monkeypatch.setattr(instance, "_provider_call", lambda provider, prompt: (_ for _ in ()).throw(RuntimeError()))
    parsed, provider = instance._model_attempt("rice stock?", "en")
    assert parsed is None and provider is None
    assert instance.status()["label"] == "Deterministic fallback"


def test_groq_retries_supported_model_when_configured_model_is_retired(monkeypatch):
    import groq

    calls = []

    class ModelNotFound(Exception):
        status_code = 404

    class FakeCompletions:
        def create(self, **kwargs):
            calls.append(kwargs["model"])
            if len(calls) == 1:
                raise ModelNotFound()
            return SimpleNamespace(choices=[
                SimpleNamespace(message=SimpleNamespace(content='{"tool":null,"arguments":{}}'))
            ])

    fake_client = SimpleNamespace(chat=SimpleNamespace(completions=FakeCompletions()))
    monkeypatch.setattr(groq, "Groq", lambda api_key: fake_client)
    monkeypatch.setattr(agent_module, "GROQ_API_KEY", "test-key-not-used")
    monkeypatch.setattr(agent_module, "GROQ_MODEL", "retired-model")
    assert KiranaAgent()._provider_call("groq", "test") == '{"tool":null,"arguments":{}}'
    assert calls == ["retired-model", "openai/gpt-oss-20b"]
