from uuid import uuid4
from src.graph.state import AgentState
from src.types.freight import FreightRequest, NormalizedFreightRequest


def normalize_request(state: AgentState) -> AgentState:
    request = FreightRequest.model_validate(state["input"])
    normalized = NormalizedFreightRequest(
        **request.model_dump(),
        request_id=str(uuid4()),
        lane=f"{request.origin} -> {request.destination}",
        is_domestic=("Canada" in request.origin and "Canada" in request.destination),
    )
    return {
        **state,
        "normalized_request": normalized.model_dump(),
        "status": "normalized",
        "audit_trail": state.get("audit_trail", []) + ["request_normalized"],
    }
