from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field


app = FastAPI(title="Customer Order Service")


class Order(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int = Field(gt=0)
    customer: str = Field(min_length=1, max_length=100)
    total: float = Field(ge=0)
    status: str = Field(min_length=1, max_length=30)


orders = [
    Order(id=101, customer="Rahul", total=2500, status="PLACED"),
    Order(id=102, customer="Priya", total=4500, status="SHIPPED"),
]


@app.get("/orders", response_model=list[Order])
def get_orders():
    return orders


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int):
    for order in orders:
        if order.id == order_id:
            return order

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Order not found",
    )


@app.post("/orders", response_model=Order, status_code=status.HTTP_201_CREATED)
def create_order(order: Order):
    if any(existing_order.id == order.id for existing_order in orders):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Order ID already exists",
        )

    orders.append(order)
    return order
