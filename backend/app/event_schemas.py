from datetime import date, datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_serializer, field_validator

Category = Literal["concert", "conference", "sports", "theatre"]


class EventIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    code: str = Field(min_length=1, max_length=30)
    name: str = Field(min_length=1, max_length=120)
    venue: str = Field(min_length=1, max_length=120)
    category: Category
    starts_at: datetime
    price: int = Field(ge=0, le=10_000_000)
    seats: int = Field(ge=0, le=1_000_000)

    @field_validator("starts_at")
    @classmethod
    def to_utc(cls, value: datetime) -> datetime:
        if value.tzinfo:
            value = value.astimezone(timezone.utc).replace(tzinfo=None)
        return value


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str
    venue: str
    category: str
    starts_at: datetime
    price: int
    seats: int

    @field_serializer("starts_at")
    def mark_utc(self, value: datetime) -> str:
        return value.isoformat() + "Z"


class EventFilters(BaseModel):
    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    date_from: date | None = None
    date_to: date | None = None
    min_price: int | None = Field(default=None, ge=0)
    max_price: int | None = Field(default=None, ge=0)
