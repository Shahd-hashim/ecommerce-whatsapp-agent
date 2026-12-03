"""Terminal simulator for testing the agent without WhatsApp."""
from dotenv import load_dotenv
load_dotenv()
from agent import EcommerceAgent


def main() -> None:
    """Run an interactive terminal chat; use /quit to exit."""
    agent = EcommerceAgent()
    customer_id = input("Customer / WhatsApp ID: ").strip()
    if not customer_id: print("Customer ID is required."); return
    print("Chat started. Type /quit to exit.")
    while True:
        message = input("You: ").strip()
        if message.lower() in {"/quit", "/exit"}: break
        if message:
            try: print("Agent:", agent.reply(customer_id, message))
            except Exception as exc: print("Agent error:", exc)

if __name__ == "__main__": main()
