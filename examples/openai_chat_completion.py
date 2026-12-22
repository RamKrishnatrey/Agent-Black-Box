"""Send one real OpenAI Chat Completions call to local Agent Black Box.

Setup (PowerShell, from repository root):
  py -m pip install openai
  $env:OPENAI_API_KEY = "your-key"
  py examples/openai_chat_completion.py

The API key is read by the OpenAI SDK and is never sent to Agent Black Box.
By default, prompts and generated text are not stored in the trace.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "sdk"))

from openai import OpenAI
from blackbox import BlackBoxClient, TraceRecorder
from blackbox.integrations import OpenAIInstrumentor


def main() -> None:
    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY in this terminal before running this example.")

    # The key remains in this process and is used only by the official OpenAI client.
    provider_client = OpenAI()
    trace = TraceRecorder("openai chat completion")
    instrumentor = OpenAIInstrumentor(
        provider_client,
        trace,
        BlackBoxClient(),
    )

    try:
        response = instrumentor.chat_completions_create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Explain AI observability in one sentence."}],
        )
        print(response.choices[0].message.content)
        print("Token usage:", getattr(response, "usage", None))
        print("Black Box:", instrumentor.send())
    except Exception:
        if trace.status == "running":
            trace.finish(status="error")
        raise


if __name__ == "__main__":
    main()
