import json
from pathlib import Path
from src.services.quote_service import run_quote_workflow
from src.types.freight import FreightRequest


def main() -> None:
    payload = json.loads(Path("examples/sample_request.json").read_text())
    request = FreightRequest.model_validate(payload)
    result = run_quote_workflow(request)
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
