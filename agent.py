"""Gemini function-calling agent. Tool results always come from the backend."""
import json
import os
from google import genai
from google.genai import types
from tools import TOOL_FUNCTIONS

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
SYSTEM_INSTRUCTION = """You are a bilingual (Arabic/English) e-commerce WhatsApp assistant. Reply in the customer's language. You MUST call backend tools before stating product prices, stock, cart totals, order status, or claiming an action succeeded. Never invent IDs, prices, stock, or shipment facts. For multi-part requests, call all required tools in the same agent turn when possible. Ask a concise clarification only when a required value is missing. Do not checkout or cancel unless the customer clearly asks. A WhatsApp phone number is the customer_name identifier. Be concise and use light formatting."""


def _schema_from_function(fn):
    """Build Gemini declarations from Python annotations and docstrings."""
    hints = fn.__annotations__
    properties = {}
    required = []
    for name, annotation in hints.items():
        if name == "return": continue
        typ = "INTEGER" if annotation is int else "BOOLEAN" if annotation is bool else "STRING"
        properties[name] = types.Schema(type=typ)
        if name not in ("keyword", "category_id", "in_stock_only", "quantity"):
            required.append(name)
    return types.FunctionDeclaration(name=fn.__name__, description=fn.__doc__ or fn.__name__, parameters=types.Schema(type="OBJECT", properties=properties, required=required))

DECLARATIONS = [_schema_from_function(fn) for fn in TOOL_FUNCTIONS]
TOOL_BY_NAME = {fn.__name__: fn for fn in TOOL_FUNCTIONS}

class EcommerceAgent:
    """Maintain one Gemini chat per WhatsApp sender."""
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key: raise RuntimeError("GEMINI_API_KEY is missing. Set it in .env")
        self.client = genai.Client(api_key=api_key, http_options=types.HttpOptions(api_version="v1beta"))
        self.sessions: dict[str, object] = {}

    def reply(self, customer_id: str, message: str) -> str:
        """Process a user message and execute sequential tool calls in one response cycle."""
        chat = self.sessions.get(customer_id)
        if chat is None:
            chat = self.client.chats.create(model=MODEL, config=types.GenerateContentConfig(system_instruction=SYSTEM_INSTRUCTION, tools=[types.Tool(function_declarations=DECLARATIONS)], temperature=0.2))
            self.sessions[customer_id] = chat
        response = chat.send_message(message)
        # Continue the same turn while Gemini requests tools; cap loops defensively.
        for _ in range(8):
            calls = []
            for part in response.candidates[0].content.parts:
                if part.function_call:
                    calls.append(part.function_call)
            if not calls:
                return response.text or "Sorry, I couldn't generate a response."
            results = []
            for call in calls:
                fn = TOOL_BY_NAME.get(call.name)
                if fn is None:
                    result = {"error": f"Unknown tool: {call.name}"}
                else:
                    try: result = fn(**dict(call.args or {}))
                    except Exception as exc: result = {"error": str(exc)}
                results.append(types.Part.from_function_response(name=call.name, response={"result": result}))
            response = chat.send_message(results)
        return "I completed the available checks, but need you to split the remaining request into a new message."
