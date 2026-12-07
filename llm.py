"""Minimal LLM clients (standard library only) for Gemini, OpenAI-compatible APIs, Anthropic and the Claude Code CLI.

Each client takes a system prompt and a user prompt and returns the model's text.
Temperature is 0 where the provider allows it, so that runs are as repeatable as the provider allows.
"""
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

DEFAULT_MODELS = {
    "gemini": "gemini-2.5-flash",
    "openai": "gpt-4o-mini",
    "anthropic": "claude-haiku-5-5",
    "claude-cli": "claude-opus-5-5",
}

API_KEY_VARS = {
    "gemini": "GEMINI_API_KEY",
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
}


def _post(url, headers, body, retries=3):
    data = json.dumps(body).encode("utf-8")
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", **headers})
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", errors="replace")
            # Retry on rate limits and server errors; fail fast on everything else.
            if err.code in (429, 500, 502, 503, 529) and attempt < retries - 1:
                time.sleep(10 * (attempt + 1))
                continue
            raise RuntimeError("HTTP %d from %s: %s" % (err.code, url.split("?")[0], detail[:800]))
    raise RuntimeError("unreachable")


def _api_key(provider):
    var = API_KEY_VARS[provider]
    key = os.environ.get(var)
    if not key:
        raise SystemExit("Set the %s environment variable (see README)." % var)
    return key


def call_gemini(system, user, model):
    url = "https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % model
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {"temperature": 0, "responseMimeType": "application/json"},
    }
    out = _post(url, {"x-goog-api-key": _api_key("gemini")}, body)
    parts = out["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def call_openai(system, user, model):
    # OPENAI_BASE_URL lets you point this at any OpenAI-compatible API (Groq, OpenRouter, a local Ollama).
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    body = {
        "model": model,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    out = _post(base + "/chat/completions", {"Authorization": "Bearer " + _api_key("openai")}, body)
    return out["choices"][0]["message"]["content"]


def call_anthropic(system, user, model):
    headers = {"x-api-key": _api_key("anthropic"), "anthropic-version": "2023-06-01"}
    body = {
        "model": model,
        "max_tokens": 2048,
        "temperature": 0,
        "system": system,
        "messages": [{"role": "user", "content": user}],
    }
    try:
        out = _post("https://api.anthropic.com/v1/messages", headers, body)
    except RuntimeError as err:
        if "temperature" not in str(err):
            raise
        body.pop("temperature")  # some models only accept the default temperature
        out = _post("https://api.anthropic.com/v1/messages", headers, body)
    return "".join(b.get("text", "") for b in out["content"] if b.get("type") == "text")


def call_claude_cli(system, user, model):
    """Call Claude through the Claude Code CLI in headless mode (uses its login; no API key needed).

    Tools, MCP servers, settings and slash commands are switched off so that the model sees only
    our system prompt and user prompt. The CLI does not expose temperature, so the default applies.
    """
    cmd = ["claude", "-p", "--model", model, "--system-prompt", system, "--output-format", "json",
           "--no-session-persistence", "--tools", "", "--strict-mcp-config", "--setting-sources", "",
           "--disable-slash-commands"]
    proc = subprocess.run(cmd, input=user, capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError("claude CLI failed: " + (proc.stderr or proc.stdout)[:800])
    out = json.loads(proc.stdout)
    if out.get("is_error"):
        raise RuntimeError("claude CLI error: " + str(out.get("result"))[:800])
    return out["result"]


def call_mock(system, user, model):
    """Offline stand-in used to test the pipeline without an API key. Its answers are not results."""
    return json.dumps({
        "conflicting_claim": "MOCK OUTPUT - not a model answer",
        "conflict_type": "contradictory_results",
        "explanation": "This is a placeholder produced by --provider mock to test the code path.",
    })


PROVIDERS = {
    "gemini": call_gemini,
    "openai": call_openai,
    "anthropic": call_anthropic,
    "claude-cli": call_claude_cli,
    "mock": call_mock,
}


def complete(provider, system, user, model=None):
    model = model or DEFAULT_MODELS.get(provider, "mock")
    return PROVIDERS[provider](system, user, model), model
