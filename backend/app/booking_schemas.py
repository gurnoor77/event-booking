from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_serializer

from app.event_schemas import EventOut


class BookingIn(BaseModel):
    # strict: "2" and 2.5 are rejected instead of being converted
    tickets: int = Field(strict=True, ge=1)


class SeatsIn(BaseModel):
    seats: int = Field(strict=True, ge=1, le=1_000_000)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tickets: int
    total_price: int
    booked_at: datetime
    status: str
    event: EventOut

    @field_serializer("booked_at")
    def mark_utc(self, value: datetime) -> str:
        return value.isoformat() + "Z"
