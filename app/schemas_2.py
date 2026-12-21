from typing import Literal
from pydantic import BaseModel, Field

class OrderInfo(BaseModel):
    order_id: str
    course_title: str
    amount: float = Field(ge=0)
    status: str
    created_at: str
    progress_pct: int = Field(ge=0, le=100)

class AgentResponse(BaseModel):
    status: Literal[
        "success",
        "denied",
        "not_found",
        "needs_email",
        "support",
        "error"
    ]

    decision: Literal[
        "allowed",
        "denied",
        "support",
        "not_applicable"
    ]

    message: str = Field(
        min_length=1,
        description="Ответ покупателю"
    )

    order_id: str | None = None

    refund_amount: float | None = Field(
        default=None,
        ge=0
    )

    orders: list[OrderInfo] = Field(
        default_factory=list,
        description="Список заказов, доступных указанному покупателя"
    )

    order: OrderInfo | None = Field(
            default=None,
            description="Данные одного найденного заказа"
        )