FALLBACK = "Ask me about solar panels, inverters, batteries, sizing, pricing, installation, warranty, net metering or system type."

KNOWLEDGE = []


def find_answer(message: str):
    return {"answer": FALLBACK, "topic": "legacy", "sources": []}
