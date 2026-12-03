from contextlib import asynccontextmanager
from decimal import Decimal
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session, joinedload
from .database import get_db
from .models import Category, Product, CartItem, Order, OrderItem
from .schemas import CartAdd, CheckoutRequest
from .seed_data import seed_database

@asynccontextmanager
async def lifespan(app: FastAPI):
    seed_database()
    yield

app = FastAPI(title="CodeMZ E-Commerce API", version="1.0.0", lifespan=lifespan)
@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/categories/")
def list_categories(db: Session = Depends(get_db)):
    return [{"id": c.id, "name": c.name} for c in db.query(Category).order_by(Category.id).all()]

@app.get("/products/")
def search_products(keyword: str | None = None, category_id: int | None = None, in_stock_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(Product).options(joinedload(Product.category))
    if keyword:
        query = query.filter(Product.name.ilike(f"%{keyword}%"))
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    if in_stock_only:
        query = query.filter(Product.stock > 0)
    return [_product_dict(p) for p in query.order_by(Product.id).all()]

def _product_dict(p: Product):
    return {"id": p.id, "name": p.name, "description": p.description, "price": float(p.price), "stock": p.stock, "category_id": p.category_id, "category": p.category.name if p.category else None}

@app.get("/products/{product_id}/")
def get_product_details(product_id: int, db: Session = Depends(get_db)):
    p = db.query(Product).options(joinedload(Product.category)).filter(Product.id == product_id).first()
    if not p: raise HTTPException(404, "Product not found")
    return _product_dict(p)

@app.get("/cart/{name}/")
def get_customer_cart(name: str, db: Session = Depends(get_db)):
    items = db.query(CartItem).options(joinedload(CartItem.product)).filter(CartItem.customer_name == name).all()
    rows = [{"item_id": i.id, "product_id": i.product_id, "product_name": i.product.name, "quantity": i.quantity, "unit_price": float(i.product.price), "subtotal": float(i.product.price * i.quantity)} for i in items]
    return {"customer_name": name, "items": rows, "total": round(sum(x["subtotal"] for x in rows), 2)}

@app.post("/cart/items/")
def add_item_to_cart(payload: CartAdd, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == payload.product_id).with_for_update().first()
    if not product: raise HTTPException(404, "Product not found")
    if product.stock < payload.quantity: raise HTTPException(409, f"Insufficient stock. Available: {product.stock}")
    item = db.query(CartItem).filter_by(customer_name=payload.customer_name, product_id=payload.product_id).first()
    if item: item.quantity += payload.quantity
    else: db.add(CartItem(customer_name=payload.customer_name, product_id=payload.product_id, quantity=payload.quantity))
    db.commit()
    return get_customer_cart(payload.customer_name, db)

@app.delete("/cart/items/{item_id}/")
def remove_cart_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(CartItem).filter(CartItem.id == item_id).first()
    if not item: raise HTTPException(404, "Cart item not found")
    db.delete(item); db.commit()
    return {"message": "Item removed", "item_id": item_id}

@app.delete("/cart/{name}/")
def clear_customer_cart(name: str, db: Session = Depends(get_db)):
    db.query(CartItem).filter(CartItem.customer_name == name).delete()
    db.commit()
    return {"message": "Cart cleared", "customer_name": name}

@app.post("/orders/checkout/")
def checkout_cart(payload: CheckoutRequest, db: Session = Depends(get_db)):
    items = db.query(CartItem).options(joinedload(CartItem.product)).filter(CartItem.customer_name == payload.customer_name).all()
    if not items: raise HTTPException(400, "Cart is empty")
    for item in items:
        if item.product.stock < item.quantity: raise HTTPException(409, f"Insufficient stock for {item.product.name}")
    total = sum((Decimal(item.product.price) * item.quantity for item in items), Decimal("0.00"))
    order = Order(customer_name=payload.customer_name, shipping_address=payload.shipping_address, total=total)
    db.add(order); db.flush()
    for item in items:
        item.product.stock -= item.quantity
        order.items.append(OrderItem(product_id=item.product_id, product_name=item.product.name, quantity=item.quantity, unit_price=item.product.price))
        db.delete(item)
    db.commit(); db.refresh(order)
    return {"message": "Order confirmed", "order_id": order.id, "customer_name": order.customer_name, "shipping_address": order.shipping_address, "total": float(order.total), "status": order.status}

@app.get("/orders/{order_id}/")
def track_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).options(joinedload(Order.items)).filter(Order.id == order_id).first()
    if not order: raise HTTPException(404, "Order not found")
    return {"order_id": order.id, "customer_name": order.customer_name, "shipping_address": order.shipping_address, "status": order.status, "total": float(order.total), "created_at": order.created_at.isoformat(), "items": [{"product_name": i.product_name, "quantity": i.quantity, "unit_price": float(i.unit_price)} for i in order.items]}

@app.put("/orders/{order_id}/cancel/")
def cancel_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).options(joinedload(Order.items)).filter(Order.id == order_id).with_for_update().first()
    if not order: raise HTTPException(404, "Order not found")
    if order.status == "cancelled": raise HTTPException(409, "Order already cancelled")
    if order.status != "confirmed": raise HTTPException(409, "Order cannot be cancelled")
    for item in order.items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product: product.stock += item.quantity
    order.status = "cancelled"
    db.commit()
    return {"message": "Order cancelled and stock restored", "order_id": order.id, "status": order.status}
