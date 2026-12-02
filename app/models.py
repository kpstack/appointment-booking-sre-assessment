"""Request/response models and the Appointment record."""

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import AwareDatetime, BaseModel, field_validator, model_validator


class Status(StrEnum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"


@dataclass
class Appointment:
    id: str
    provider_id: str
    start_time: datetime  # UTC, aware
    end_time: datetime  # UTC, aware
    status: Status = Status.ACTIVE


class BookingRequest(BaseModel):
    provider_id: str
    start_time: AwareDatetime  # naive timestamps fail validation
    end_time: AwareDatetime

    @field_validator("provider_id")
    @classmethod
    def _provider_not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("provider_id must not be blank")
        return v

    @field_validator("start_time", "end_time", mode="before")
    @classmethod
    def _iso_string_only(cls, v: Any) -> Any:
        # pydantic would otherwise accept bare numbers as unix timestamps
        if not isinstance(v, str):
            raise ValueError("timestamp must be an ISO 8601 string")
        return v

    @model_validator(mode="after")
    def _normalise_and_check_order(self) -> "BookingRequest":
        try:
            self.start_time = self.start_time.astimezone(UTC)
            self.end_time = self.end_time.astimezone(UTC)
        except OverflowError:  # e.g. year 0001 with a positive offset
            raise ValueError("timestamp out of range after conversion to UTC") from None
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be strictly after start_time")
        return self


class AppointmentResponse(BaseModel):
    id: str
    provider_id: str
    start_time: datetime
    end_time: datetime
    status: Status
