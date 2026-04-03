from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator

CargoType = Literal["general", "fragile", "hazardous", "temperature_controlled"]
CustomerTier = Literal["standard", "preferred"]


class FreightRequest(BaseModel):
    origin: str = Field(min_length=2)
    destination: str = Field(min_length=2)
    weight_kg: float = Field(gt=0)
    cargo_type: CargoType
    timeline_days: int = Field(gt=0, le=30)
    customer_tier: CustomerTier = "standard"
    currency: str = "CAD"

    @field_validator("currency")
    @classmethod
    def upper_currency(cls, value: str) -> str:
        return value.upper()


class NormalizedFreightRequest(FreightRequest):
    request_id: str
    lane: str
    is_domestic: bool


class CarrierQuote(BaseModel):
    carrier: str
    base_rate: float
    currency: str
    estimated_transit_days: int
    valid: bool
    reason: Optional[str] = None


class InvalidQuote(BaseModel):
    carrier: str
    reason: str


class FinalQuote(BaseModel):
    request_id: str
    selected_carrier: str
    base_rate: float
    markup_percent: float
    final_rate: float
    currency: str
    estimated_transit_days: int
