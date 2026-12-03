
"""WhatsApp adapter using Neonize."""
import os
from dotenv import load_dotenv

load_dotenv()

from agent import EcommerceAgent

def main() -> None:
    """Start WhatsApp client and handle incoming messages."""

    try:
        from neonize.client import NewClient
        from neonize.events import MessageEv
    except ImportError as exc:
        raise RuntimeError(
            "Install neonize using requirements.txt"
        ) from exc

    client = NewClient(
        os.getenv("NEONIZE_SESSION", "codemz-whatsapp")
    )

    agent = EcommerceAgent()

    @client.event(MessageEv)
    def on_message(client, event):
        try:
            source = event.Info.MessageSource

            # Ignore messages sent by our own account
            if source.IsFromMe:
                return

            # Preserve the original WhatsApp JID
            chat = source.Chat
            sender = source.Sender

            # Support normal text and extended text
            message_text = (
                event.Message.conversation
                or (
                    event.Message.extendedTextMessage.text
                    if event.Message.extendedTextMessage
                    else ""
                )
            )

            if not message_text.strip():
                return

            # Use sender identity to isolate customer sessions
            customer_id = str(sender)

            print(f"Incoming message from: {customer_id}")
            print(f"Message: {message_text}")

            answer = agent.reply(
                customer_id,
                message_text
            )

            # Reply to the original chat JID
            client.send_message(chat, answer)

            print("Reply sent successfully!")

        except Exception as exc:
            print(f"WhatsApp message handling error: {exc}")

    print("Starting WhatsApp client...")
    client.connect()


if __name__ == "__main__":
    main()
