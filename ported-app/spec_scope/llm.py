"""OpenAI-compatible chat client for Kimi (Coder) and MiniMax (Annotator).

Keys come only from the environment and never enter prompts or traces.
"""
import json
import os
import time
import urllib.error
import urllib.request

PROVIDERS = {
    "Coder": ("https://api.moonshot.ai/v1", "MOONSHOT_API_KEY", "kimi-k3"),
    "Annotator": ("https://api.minimax.io/v1", "MINIMAX_API_KEY",
                  "MiniMax-M3"),
}
RETRY = {408, 429, 500, 502, 503, 504, 529}


class ModelError(Exception):
    """A provider failure, safe to log."""


def chat(role, messages, tools, timeout=240, attempts=5):
    """One model response message for `role`, with bounded retries."""
    base, variable, model = PROVIDERS[role]
    model = os.environ.get(f"SPEC_SCOPE_{role.upper()}_MODEL", model)
    body = json.dumps({"model": model, "messages": messages,
                       "tools": tools, "max_tokens": 16000}).encode()
    headers = {"Content-Type": "application/json",
               "Authorization": "Bearer " + os.environ[variable]}
    for attempt in range(attempts):
        request = urllib.request.Request(base + "/chat/completions",
                                         data=body, headers=headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as reply:
                return json.load(reply)["choices"][0]["message"]
        except urllib.error.HTTPError as error:
            problem = f"HTTP {error.code}"
            if error.code not in RETRY:
                break
        except (urllib.error.URLError, OSError, ValueError, KeyError,
                IndexError, TypeError) as error:
            problem = type(error).__name__
        time.sleep(min(60, 5 * 2 ** attempt))
    raise ModelError(f"{model}: {problem}")
