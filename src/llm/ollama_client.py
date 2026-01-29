import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import requests


class OllamaError(RuntimeError):
    pass


@dataclass(frozen=True)
class OllamaChatMessage:
    role: str
    content: str


def _try_parse_json(text: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    try:
        return json.loads(text), None
    except Exception as exc:
        return None, str(exc)


def ollama_is_available(*, base_url: str = "http://localhost:11434", timeout_seconds: int = 3) -> bool:
    try:
        resp = requests.get(f"{base_url.rstrip('/')}/api/tags", timeout=timeout_seconds)
        return resp.status_code == 200
    except Exception:
        return False


def ollama_list_models(*, base_url: str = "http://localhost:11434", timeout_seconds: int = 3) -> List[str]:
    try:
        resp = requests.get(f"{base_url.rstrip('/')}/api/tags", timeout=timeout_seconds)
        if resp.status_code != 200:
            return []
        data = resp.json()
        models = []
        for m in data.get("models", []) or []:
            name = m.get("name")
            if isinstance(name, str) and name.strip():
                models.append(name.strip())
        return sorted(set(models))
    except Exception:
        return []


def ollama_chat(
    messages: List[OllamaChatMessage],
    *,
    model: str,
    base_url: str = "http://localhost:11434",
    timeout_seconds: int = 60,
    options: Optional[Dict[str, Any]] = None,
) -> str:
    if not model or not model.strip():
        raise OllamaError("Ollama model is required (example: llama3.1, mistral, qwen2.5).")

    url = f"{base_url.rstrip('/')}/api/chat"
    merged_options: Dict[str, Any] = {
        "temperature": 0.2,
    }
    if isinstance(options, dict):
        merged_options.update({k: v for k, v in options.items() if v is not None})

    payload: Dict[str, Any] = {
        "model": model,
        "messages": [{"role": m.role, "content": m.content} for m in messages],
        "stream": False,
        "options": merged_options,
    }

    try:
        resp = requests.post(url, json=payload, timeout=timeout_seconds)
    except requests.RequestException as exc:
        raise OllamaError(f"Failed to reach Ollama at {base_url}: {exc}") from exc

    body_preview = resp.text[:2000] if hasattr(resp, "text") else ""

    if resp.status_code == 404 and "model" in body_preview and "not found" in body_preview:
        installed = ollama_list_models(base_url=base_url)
        installed_hint = ", ".join(installed[:10]) if installed else "(none detected)"
        raise OllamaError(
            "Ollama model not found. "
            f"Installed models: {installed_hint}. "
            "Pull a model with: ollama pull <model>"
        )
    if resp.status_code >= 400:
        raise OllamaError(f"Ollama HTTP error ({resp.status_code}). Response: {body_preview}")

    try:
        data = resp.json()
    except Exception as exc:
        raise OllamaError(f"Ollama returned non-JSON response. Response: {body_preview}") from exc

    content = data.get("message", {}).get("content", "")
    if not isinstance(content, str) or not content.strip():
        raise OllamaError("Ollama returned an empty response.")

    return content


def ollama_structured_answer(
    *,
    question: str,
    context: str,
    model: str,
    base_url: str = "http://localhost:11434",
    timeout_seconds: int = 60,
    options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    system = (
        "You are an enterprise diagnostics copilot for Cummins engine service teams. "
        "Return ONLY valid JSON with keys: title, summary, key_findings, recommended_actions, risks, follow_ups. "
        "Each list value must be an array of short strings."
    )

    user = f"CONTEXT:\n{context}\n\nQUESTION:\n{question}\n"

    text = ollama_chat(
        [
            OllamaChatMessage(role="system", content=system),
            OllamaChatMessage(role="user", content=user),
        ],
        model=model,
        base_url=base_url,
        timeout_seconds=timeout_seconds,
        options=options,
    )

    parsed, err = _try_parse_json(text)
    if parsed is None:
        return {
            "title": "AI Assistant",
            "summary": text.strip(),
            "key_findings": [],
            "recommended_actions": [],
            "risks": ["Model output was not valid JSON."],
            "follow_ups": ["Ask the assistant to output valid JSON."],
            "_raw": text,
            "_json_error": err,
        }

    return parsed
