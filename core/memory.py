class SessionMemory:
    def __init__(self):
        self.sessions: dict[str, dict] = {}

    def get(self, session_id: str) -> dict:
        return self.sessions.setdefault(session_id, {
            "language": "en", "last_bill_id": None, "last_product": None,
            "pending_bill_id": None, "history": []
        })

    def remember(self, session_id: str, **values):
        memory = self.get(session_id)
        memory.update(values)

    def add_history(self, session_id: str, role: str, text: str):
        memory = self.get(session_id)
        memory["history"].append({"role": role, "text": text})
        memory["history"] = memory["history"][-20:]
