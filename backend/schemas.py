from pydantic import BaseModel, Field


class CartAdd(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, gt=0)

class CheckoutRequest(BaseModel):
    customer_name: str = Field(min_length=1, max_length=100)
    shipping_address: str = Field(min_length=5, max_length=500)
