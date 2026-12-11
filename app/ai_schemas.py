
from typing import Literal

from pydantic import BaseModel, Field


class ComplaintRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=4000,
        description="The customer's complaint or enquiry.",
    )


class ComplaintResponse(BaseModel):
    category: Literal["delivery", "payment", "product", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str
