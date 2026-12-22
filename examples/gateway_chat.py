"""Call a model through the local Agent Black Box gateway."""
from __future__ import annotations
import json
import os
from urllib.request import Request, urlopen

def main() -> None:
    provider = os.getenv("BLACKBOX_PROVIDER", "ollama")
    model = os.getenv("BLACKBOX_MODEL", "llama3.2")
    payload = {"provider": provider, "model": model,
               "messages": [{"role": "user", "content": "Explain AI agent observability in one sentence."}]}
    request = Request("http://127.0.0.1:8000/api/v1/gateway/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode())
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
