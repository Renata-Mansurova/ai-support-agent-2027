from typing import Literal
from pydantic import BaseModel, Field

class AgentResponse(BaseModel):
    status: Literal[
        "success",
        "denied",
        "not_found",
        "needs_email",
        "support",
        "error"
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