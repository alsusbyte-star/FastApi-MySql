"""
NaijaChop - Food Ordering REST API
----------------------------------
Built with FastAPI + Pydantic. All data lives in Python lists/dicts
(in-memory storage), so it resets every time the server restarts.

Run with:
    uvicorn main:app --reload
Then open http://127.0.0.1:8000/docs for Swagger UI.
"""

from typing import Annotated, List, Literal, Optional

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field, StrictBool, StringConstraints

app = FastAPI(
    title="NaijaChop Food Ordering API",
    description="Manage meals and customer orders for NaijaChop.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# Reusable types
# ---------------------------------------------------------------------------
# Strings are stripped first, so "   " counts as empty and is rejected.
NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
MealName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2)]

OrderStatus = Literal["pending", "processing", "completed", "cancelled"]
PaymentMethod = Literal["cash", "bank transfer", "card"]


# ---------------------------------------------------------------------------
# Meal models
# ---------------------------------------------------------------------------
class MealCreate(BaseModel):
    name: MealName
    description: NonEmptyStr
    price: float = Field(..., gt=0, description="Price in naira, must be > 0")
    category: NonEmptyStr
    is_available: StrictBool = True


class MealUpdate(BaseModel):
    """All fields optional so a client can update only what changed."""

    name: Optional[MealName] = None
    description: Optional[NonEmptyStr] = None
    price: Optional[float] = Field(None, gt=0)
    category: Optional[NonEmptyStr] = None
    is_available: Optional[StrictBool] = None


class MealResponse(BaseModel):
    id: int
    name: str
    description: str
    price: float
    category: str
    is_available: bool


# ---------------------------------------------------------------------------
# Order models (nested)
# ---------------------------------------------------------------------------
class Customer(BaseModel):
    name: NonEmptyStr
    email: EmailStr
    phone: NonEmptyStr


class DeliveryAddress(BaseModel):
    street: NonEmptyStr
    city: NonEmptyStr
    state: NonEmptyStr


class OrderedMeal(BaseModel):
    meal_id: int
    quantity: int = Field(..., gt=0, description="Number of portions, must be > 0")


class OrderedMealResponse(OrderedMeal):
    """An ordered item as stored: includes a snapshot of name and price."""

    meal_name: str
    unit_price: float
    subtotal: float


class OrderCreate(BaseModel):
    customer: Customer
    delivery_address: DeliveryAddress
    items: List[OrderedMeal] = Field(..., min_length=1)
    payment_method: PaymentMethod


class OrderUpdate(BaseModel):
    customer: Optional[Customer] = None
    delivery_address: Optional[DeliveryAddress] = None
    items: Optional[List[OrderedMeal]] = Field(None, min_length=1)
    payment_method: Optional[PaymentMethod] = None
    status: Optional[OrderStatus] = None


class OrderResponse(BaseModel):
    order_id: int
    customer: Customer
    delivery_address: DeliveryAddress
    items: List[OrderedMealResponse]
    total_amount: float
    payment_method: PaymentMethod
    status: OrderStatus


# ---------------------------------------------------------------------------
# In-memory storage
# ---------------------------------------------------------------------------
meals_db: List[dict] = [
    {
        "id": 1,
        "name": "Jollof Rice & Chicken",
        "description": "Smoky party jollof rice served with grilled chicken.",
        "price": 3500.0,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 2,
        "name": "Pounded Yam & Egusi",
        "description": "Smooth pounded yam with rich egusi soup and assorted meat.",
        "price": 4500.0,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 3,
        "name": "Beef Burger",
        "description": "Juicy beef patty with cheese, lettuce and tomato.",
        "price": 3000.0,
        "category": "continental",
        "is_available": True,
    },
    {
        "id": 4,
        "name": "Meat Pie",
        "description": "Flaky pastry filled with minced meat and potatoes.",
        "price": 800.0,
        "category": "snacks",
        "is_available": True,
    },
    {
        "id": 5,
        "name": "Moi Moi",
        "description": "Steamed bean pudding with fish and egg.",
        "price": 700.0,
        "category": "local",
        "is_available": False,
    },
]

orders_db: List[dict] = []

# Counters guarantee every ID is unique, even after deletions.
next_meal_id = len(meals_db) + 1
next_order_id = 1


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def find_meal(meal_id: int) -> Optional[dict]:
    return next((meal for meal in meals_db if meal["id"] == meal_id), None)


def find_order(order_id: int) -> Optional[dict]:
    return next((order for order in orders_db if order["order_id"] == order_id), None)


def get_meal_or_404(meal_id: int) -> dict:
    meal = find_meal(meal_id)
    if meal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Meal with id {meal_id} not found.",
        )
    return meal


def get_order_or_404(order_id: int) -> dict:
    order = find_order(order_id)
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order with id {order_id} not found.",
        )
    return order


def build_order_items(items: List[OrderedMeal]) -> tuple[list[dict], float]:
    """
    Validate each ordered meal (must exist and be available) and return the
    stored item dicts plus the calculated total amount.
    """
    order_items: list[dict] = []
    total = 0.0

    for item in items:
        meal = find_meal(item.meal_id)
        if meal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Meal with id {item.meal_id} does not exist.",
            )
        if not meal["is_available"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Meal '{meal['name']}' (id {meal['id']}) is currently unavailable.",
            )

        subtotal = round(meal["price"] * item.quantity, 2)
        total += subtotal
        order_items.append(
            {
                "meal_id": meal["id"],
                "quantity": item.quantity,
                "meal_name": meal["name"],
                "unit_price": meal["price"],
                "subtotal": subtotal,
            }
        )

    return order_items, round(total, 2)


# ---------------------------------------------------------------------------
# A. General endpoints
# ---------------------------------------------------------------------------
@app.get("/", tags=["General"])
def root():
    return {"message": "Welcome to NaijaChop Food Ordering API. Visit /docs to explore."}


@app.get("/health", tags=["General"])
def health_check():
    return {"status": "ok", "message": "NaijaChop API is running."}


# ---------------------------------------------------------------------------
# B. Meal endpoints
# ---------------------------------------------------------------------------
@app.get("/meals", response_model=List[MealResponse], tags=["Meals"])
def get_meals(
    category: Optional[str] = Query(None, description="Filter by category"),
    is_available: Optional[bool] = Query(None, description="Filter by availability"),
    search: Optional[str] = Query(None, description="Search meals by name"),
):
    results = meals_db

    if category is not None:
        results = [m for m in results if m["category"].lower() == category.strip().lower()]
    if is_available is not None:
        results = [m for m in results if m["is_available"] == is_available]
    if search is not None:
        results = [m for m in results if search.strip().lower() in m["name"].lower()]

    return results


@app.get("/meals/{meal_id}", response_model=MealResponse, tags=["Meals"])
def get_meal(meal_id: int):
    return get_meal_or_404(meal_id)


@app.post(
    "/meals",
    response_model=MealResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Meals"],
)
def create_meal(meal: MealCreate):
    global next_meal_id

    new_meal = {"id": next_meal_id, **meal.model_dump()}
    next_meal_id += 1
    meals_db.append(new_meal)
    return new_meal


@app.put("/meals/{meal_id}", response_model=MealResponse, tags=["Meals"])
def update_meal(meal_id: int, meal_update: MealUpdate):
    meal = get_meal_or_404(meal_id)

    # Only apply fields the client actually sent.
    changes = meal_update.model_dump(exclude_none=True)
    meal.update(changes)
    return meal


@app.delete("/meals/{meal_id}", tags=["Meals"])
def delete_meal(meal_id: int):
    meal = get_meal_or_404(meal_id)
    meals_db.remove(meal)
    return {"message": f"Meal '{meal['name']}' (id {meal_id}) deleted successfully."}


# ---------------------------------------------------------------------------
# C. Order endpoints
# ---------------------------------------------------------------------------
@app.get("/orders", response_model=List[OrderResponse], tags=["Orders"])
def get_orders(
    status_filter: Optional[OrderStatus] = Query(
        None, alias="status", description="Filter by order status"
    ),
    customer_email: Optional[str] = Query(None, description="Filter by customer email"),
):
    results = orders_db

    if status_filter is not None:
        results = [o for o in results if o["status"] == status_filter]
    if customer_email is not None:
        email = customer_email.strip().lower()
        results = [o for o in results if o["customer"]["email"].lower() == email]

    return results


@app.get("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def get_order(order_id: int):
    return get_order_or_404(order_id)


@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Orders"],
)
def create_order(order: OrderCreate):
    global next_order_id

    order_items, total_amount = build_order_items(order.items)

    new_order = {
        "order_id": next_order_id,
        "customer": order.customer.model_dump(),
        "delivery_address": order.delivery_address.model_dump(),
        "items": order_items,
        "total_amount": total_amount,
        "payment_method": order.payment_method,
        "status": "pending",
    }
    next_order_id += 1
    orders_db.append(new_order)
    return new_order


@app.put("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def update_order(order_id: int, order_update: OrderUpdate):
    order = get_order_or_404(order_id)

    if order["status"] == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A cancelled order cannot be updated.",
        )

    if order_update.customer is not None:
        order["customer"] = order_update.customer.model_dump()
    if order_update.delivery_address is not None:
        order["delivery_address"] = order_update.delivery_address.model_dump()
    if order_update.payment_method is not None:
        order["payment_method"] = order_update.payment_method
    if order_update.status is not None:
        order["status"] = order_update.status

    # If the items change, re-validate them and recalculate the total.
    if order_update.items is not None:
        order_items, total_amount = build_order_items(order_update.items)
        order["items"] = order_items
        order["total_amount"] = total_amount

    return order


@app.delete("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def cancel_order(order_id: int):
    """Cancelling keeps the record but sets its status to 'cancelled'."""
    order = get_order_or_404(order_id)

    if order["status"] == "cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order {order_id} is already cancelled.",
        )

    order["status"] = "cancelled"
    return order
