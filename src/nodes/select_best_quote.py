from src.graph.state import AgentState


def select_best_quote(state: AgentState) -> AgentState:
    quotes = state.get("carrier_quotes", [])
    if not quotes:
        return {
            **state,
            "status": "failed",
            "errors": state.get("errors", []) + ["no valid quotes available"],
            "audit_trail": state.get("audit_trail", []) + ["quote_selection_failed"],
        }

    best_quote = min(quotes, key=lambda quote: quote["base_rate"])
    return {
        **state,
        "selected_quote": best_quote,
        "status": "quote_selected",
        "audit_trail": state.get("audit_trail", []) + ["best_quote_selected"],
    }
