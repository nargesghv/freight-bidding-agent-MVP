from __future__ import annotations

from src.data.mock_carriers import MOCK_CARRIERS
from src.types.freight import CarrierQuote, InvalidQuote, NormalizedFreightRequest
from src.services.config import get_config


def get_mock_quotes(request: NormalizedFreightRequest) -> tuple[list[CarrierQuote], list[InvalidQuote]]:
    config = get_config()
    valid_quotes: list[CarrierQuote] = []
    invalid_quotes: list[InvalidQuote] = []

    lane_factor = 1.0 if request.is_domestic else 1.35
    base_cost = 250 + (request.weight_kg * 1.5)

    for carrier in MOCK_CARRIERS:
        if carrier["timeout_prone"] and carrier["latency_seconds"] > config.carrier_timeout_seconds:
            invalid_quotes.append(
                InvalidQuote(carrier=carrier["name"], reason=f"carrier timed out after {config.carrier_timeout_seconds}s")
            )
            continue

        if request.weight_kg > carrier["max_weight_kg"]:
            invalid_quotes.append(
                InvalidQuote(carrier=carrier["name"], reason="shipment weight exceeds carrier limit")
            )
            continue

        if request.cargo_type not in carrier["supported_cargo_types"]:
            invalid_quotes.append(
                InvalidQuote(carrier=carrier["name"], reason="unsupported cargo type")
            )
            continue

        if carrier["transit_days"] > request.timeline_days:
            invalid_quotes.append(
                InvalidQuote(
                    carrier=carrier["name"],
                    reason=f"cannot meet requested timeline of {request.timeline_days} day(s)",
                )
            )
            continue

        quote = CarrierQuote(
            carrier=carrier["name"],
            base_rate=round(base_cost * lane_factor * carrier["base_rate_multiplier"], 2),
            currency=request.currency,
            estimated_transit_days=carrier["transit_days"],
            valid=True,
        )
        valid_quotes.append(quote)

    return valid_quotes, invalid_quotes
