# CodeMZ — Autonomous WhatsApp AI Agent for E-Commerce

An AI-powered e-commerce assistant that interacts with customers through WhatsApp, allowing them to browse products, manage shopping carts, place orders, track deliveries, and cancel orders using natural language.

Built with **Python, FastAPI, SQLite, Google Gemini 2.5, and Neonize**.

## Architecture

The project consists of four main components:

1. **INGRESS (`bot.py`)**
   - Handles incoming and outgoing WhatsApp messages.
   - Uses Neonize to connect to WhatsApp.
   - Isolates customer conversations based on their WhatsApp phone numbers.

2. **REASONER (`agent.py`)**
   - Powered by Google Gemini 2.5.
   - Uses Function Calling to understand customer requests and select the appropriate tools.
   - Supports executing multiple tools within a single interaction cycle.

3. **TOOLS (`tools.py`)**
   - Contains ten documented Python functions.
   - Uses Type Hints and Docstrings.
   - Communicates with the backend through HTTP requests.
   - Provides the AI agent with access to e-commerce operations.

4. **BACKEND (`backend/`)**
   - Built with FastAPI and SQLite.
   - Manages product categories, products, shopping carts, orders, and inventory.
   - Exposes REST API endpoints consumed by the agent tools.

## 1. Requirements

Before getting started, make sure you have:

- Python 3.10 or higher.
- A Google AI Studio account.
- A Gemini API key.
- WhatsApp installed on your phone for pairing with Neonize.

## 2. Installation

Clone the repository:

```bash
git clone <YOUR_REPOSITORY_URL>
cd ecommerce-whatsapp-agent
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

### Environment Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

On Windows, you can also use:

```bash
copy .env.example .env
```

Open the `.env` file and add your actual Gemini API key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

Never commit your `.env` file or expose your API key publicly.

## 3. Running the Backend

From the project root directory, start the FastAPI server:

```bash
uvicorn backend.main:app --reload
```

Once the server starts, open the interactive API documentation:

**http://127.0.0.1:8000/docs**

You can use Swagger UI to explore and test the available API endpoints.

The SQLite database and sample data are automatically initialized when the backend starts for the first time.

## 4. Testing the Agent Without WhatsApp

You can test the AI agent and its tools without connecting a WhatsApp account.

Open another terminal in the project directory and run:

```bash
python simulate_chat.py
```

Enter a test customer identifier (WhatsApp ID) when prompted.

You can then interact with the agent using natural language.

### Example Conversations

**Browse Products**

```text
Show me the gaming products that are in stock.
```

**Add Products to Cart**

```text
Add one Mechanical Keyboard and one Wireless Gaming Mouse to my cart.
```

**View Shopping Cart**

```text
Show my cart.
```

**Place an Order**

```text
Checkout my cart to Cairo - Maadi.
```

**Track an Order**

```text
Track order 1.
```

The simulator allows you to test the complete e-commerce workflow before integrating WhatsApp.

## 5. Running the WhatsApp Bot

After confirming that the backend and simulator work correctly, start the WhatsApp bot:

```bash
python bot.py
```

Follow the pairing instructions provided by Neonize to connect your WhatsApp account.

Depending on the installed Neonize version, the QR code display mechanism and message event names may differ.

Refer to the documentation for your installed Neonize version if its API has changed.

Once connected, customers can interact with the e-commerce agent directly through WhatsApp.

## 6. The Ten AI Agent Tools

The agent has access to ten Python functions that enable it to perform the main e-commerce operations.

| # | Function | Description |
|---|---|---|
| 1 | `list_categories` | Retrieves available product categories. |
| 2 | `search_products` | Searches and filters products by category and stock availability. |
| 3 | `get_product_details` | Retrieves product details, prices, and stock quantities. |
| 4 | `get_customer_cart` | Displays the customer's shopping cart and total price. |
| 5 | `add_item_to_cart` | Adds a product to the customer's shopping cart. |
| 6 | `remove_cart_item` | Removes an item from the shopping cart. |
| 7 | `clear_customer_cart` | Removes all items from the customer's shopping cart. |
| 8 | `checkout_cart` | Confirms an order and deducts the purchased quantities from inventory. |
| 9 | `track_order` | Retrieves the current status of an order. |
| 10 | `cancel_order` | Cancels an order and restores the corresponding quantities to inventory. |

## 7. Important Notes

- **Accurate Product Information:** The agent must never provide product prices, stock quantities, or order statuses without retrieving the latest information from the backend tools.
- **Customer Identification:** The `customer_name` field in the API represents the customer's WhatsApp phone number. It is used to isolate customer carts and sessions.
- **Gemini API Configuration:** The `agent.py` module configures the Gemini API to use `v1beta`, as required by the project specification.
- **Environment Security:** Never upload `.env`, database files, or WhatsApp session credentials to GitHub.
- **Neonize Compatibility:** Neonize APIs may change between versions. Verify that the installed version is compatible with your implementation before the final demonstration.
- **Foundational Version:** This project is a functional foundation designed to be tested, extended, and improved.

## 8. Repository Structure

```text
ecommerce-whatsapp-agent/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── schemas.py
│   └── seed_data.py
│
├── tools.py
├── agent.py
├── bot.py
├── simulate_chat.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 9. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core programming language |
| FastAPI | Backend REST API |
| SQLite | Database management |
| Google Gemini 2.5 | AI reasoning and Function Calling |
| Neonize | WhatsApp integration |
| HTTP Requests | Communication between tools and backend |

## 10. Project Workflow

The following workflow describes how a customer request is processed:

1. A customer sends a message through WhatsApp.
2. Neonize receives the message through `bot.py`.
3. The message is forwarded to `agent.py`.
4. Gemini analyzes the request and determines which tools are required.
5. The selected functions in `tools.py` communicate with the FastAPI backend.
6. The backend processes the request and interacts with SQLite.
7. The result is returned to the agent.
8. Gemini generates a natural-language response.
9. The response is sent back to the customer through WhatsApp.

---

**CodeMZ — Making E-Commerce Conversations Smarter with AI.**