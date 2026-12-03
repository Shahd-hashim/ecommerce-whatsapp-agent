from .database import Base, engine, SessionLocal
from .models import Category, Product


def seed_database() -> None:
    """Create tables and insert demo catalog records when the database is empty."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Category).count() == 0:
            categories = [Category(name="Accessories"), Category(name="Electronics"), Category(name="Gaming")]
            db.add_all(categories)
            db.flush()
            db.add_all([
                Product(name="Mechanical Keyboard", description="RGB mechanical gaming keyboard", price=89.99, stock=12, category_id=categories[2].id),
                Product(name="Wireless Gaming Mouse", description="Wireless mouse for gaming", price=49.99, stock=25, category_id=categories[2].id),
                Product(name="USB-C Hub", description="7-in-1 USB-C hub", price=35.00, stock=8, category_id=categories[1].id),
                Product(name="Laptop Stand", description="Adjustable aluminum stand", price=22.50, stock=0, category_id=categories[0].id),
            ])
            db.commit()
    finally:
        db.close()
