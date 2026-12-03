"""Typed Python tools that call the real FastAPI backend."""
import os
from typing import Any
import requests

BASE_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 15

def _request(method: str, path: str, **kwargs: Any) -> dict[str, Any] | list[Any]:
    """Send an HTTP request and convert API/network errors into readable results."""
    try:
        response = requests.request(method, f"{BASE_URL}{path}", timeout=TIMEOUT, **kwargs)
        response.raise_for_status()
        return response.json() if response.content else {"success": True}
    except requests.HTTPError as exc:
        try: detail = exc.response.json().get("detail", str(exc))
        except Exception: detail = str(exc)
        return {"error": str(detail), "status_code": exc.response.status_code if exc.response is not None else 500}
    except requests.RequestException as exc:
        return {"error": f"Backend connection failed: {exc}"}

def list_categories() -> dict[str, Any] | list[Any]:
    """List all current store categories."""
    return _request("GET", "/categories/")

def search_products(keyword: str = "", category_id: int | None = None, in_stock_only: bool = False) -> dict[str, Any] | list[Any]:
    """Search products by name/category and optionally restrict to available stock."""
    params = {"keyword": keyword or None, "category_id": category_id, "in_stock_only": in_stock_only}
    return _request("GET", "/products/", params=params)

def get_product_details(product_id: int) -> dict[str, Any] | list[Any]:
    """Get authoritative product description, price, and stock quantity."""
    return _request("GET", f"/products/{product_id}/")

def get_customer_cart(customer_name: str) -> dict[str, Any] | list[Any]:
    """Get a customer's cart lines and calculated total."""
    return _request("GET", f"/cart/{customer_name}/")

def add_item_to_cart(customer_name: str, product_id: int, quantity: int = 1) -> dict[str, Any] | list[Any]:
    """Add a product quantity to a customer's cart after stock validation."""
    return _request("POST", "/cart/items/", json={"customer_name": customer_name, "product_id": product_id, "quantity": quantity})

def remove_cart_item(item_id: int) -> dict[str, Any] | list[Any]:
    """Remove a specific cart line by its item ID."""
    return _request("DELETE", f"/cart/items/{item_id}/")

def clear_customer_cart(customer_name: str) -> dict[str, Any] | list[Any]:
    """Remove all cart lines belonging to a customer."""
    return _request("DELETE", f"/cart/{customer_name}/")

def checkout_cart(customer_name: str, shipping_address: str) -> dict[str, Any] | list[Any]:
    """Create an order, deduct real stock, and empty the customer's cart."""
    return _request("POST", "/orders/checkout/", json={"customer_name": customer_name, "shipping_address": shipping_address})

def track_order(order_id: int) -> dict[str, Any] | list[Any]:
    """Retrieve current order and shipment status by order ID."""
    return _request("GET", f"/orders/{order_id}/")

def cancel_order(order_id: int) -> dict[str, Any] | list[Any]:
    """Cancel a confirmed order and restore its quantities to stock."""
    return _request("PUT", f"/orders/{order_id}/cancel/")

TOOL_FUNCTIONS = [list_categories, search_products, get_product_details, get_customer_cart, add_item_to_cart, remove_cart_item, clear_customer_cart, checkout_cart, track_order, cancel_order]
