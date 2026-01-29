import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests


class DeepSeekError(RuntimeError):
    pass


@dataclass(frozen=True)
class DeepSeekChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class DeepSeekChatResult:
    content: str
    raw: Dict[str, Any]


def _load_env_file_if_present() -> None:
    try:
        project_root = Path(__file__).resolve().parents[2]
        env_path = project_root / ".env"
        if not env_path.exists():
            return

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip("\"").strip("'")

            if key and value and key not in os.environ:
                os.environ[key] = value
    except Exception:
        return


def _get_api_key(explicit_api_key: Optional[str] = None) -> Optional[str]:
    if explicit_api_key:
        return explicit_api_key
    key = os.getenv("DEEPSEEK_API_KEY")
    if key:
        return key

    _load_env_file_if_present()
    return os.getenv("DEEPSEEK_API_KEY")


def deepseek_api_key_present() -> bool:
    return bool(_get_api_key())


def _try_parse_json(text: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    try:
        return json.loads(text), None
    except Exception as exc:
        return None, str(exc)


def deepseek_chat(
    messages: List[DeepSeekChatMessage],
    *,
    api_key: Optional[str] = None,
    model: str = "deepseek-chat",
    base_url: str = "https://api.deepseek.com",
    timeout_seconds: int = 30,
    max_retries: int = 2,
) -> DeepSeekChatResult:
    key = _get_api_key(api_key)
    if not key:
        raise DeepSeekError(
            "DeepSeek API key missing. Set DEEPSEEK_API_KEY env var (recommended) or add it to Streamlit secrets."
        )

    url = f"{base_url.rstrip('/')}/v1/chat/completions"
    payload: Dict[str, Any] = {
        "model": model,
        "messages": [{"role": m.role, "content": m.content} for m in messages],
        "temperature": 0.2,
    }

    headers = {
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    }

    last_exc: Optional[Exception] = None

    for attempt in range(max_retries + 1):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=timeout_seconds)

            body_preview = resp.text[:2000] if hasattr(resp, "text") else ""

            if resp.status_code == 401:
                raise DeepSeekError(
                    "DeepSeek authentication failed (401). Check your API key. "
                    f"Response: {body_preview}"
                )
            if resp.status_code == 429:
                raise DeepSeekError(
                    "DeepSeek rate limit hit (429). Please retry in a moment. "
                    f"Response: {body_preview}"
                )
            if resp.status_code >= 500:
                raise DeepSeekError(
                    f"DeepSeek server error ({resp.status_code}). Response: {body_preview}"
                )

            if resp.status_code >= 400:
                raise DeepSeekError(
                    f"DeepSeek HTTP error ({resp.status_code}). Response: {body_preview}"
                )

            try:
                data = resp.json()
            except Exception as exc:
                raise DeepSeekError(
                    "DeepSeek returned a non-JSON response. "
                    f"HTTP {resp.status_code}. Response: {body_preview}"
                ) from exc

            content = (
                data.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
            )

            if not isinstance(content, str) or not content.strip():
                raise DeepSeekError("DeepSeek returned an empty response.")

            return DeepSeekChatResult(content=content, raw=data)

        except (requests.Timeout, requests.ConnectionError) as exc:
            last_exc = exc
            if attempt >= max_retries:
                raise DeepSeekError(f"Network error while calling DeepSeek: {exc}") from exc
            time.sleep(0.8 * (attempt + 1))
        except requests.RequestException as exc:
            last_exc = exc
            if attempt >= max_retries:
                raise DeepSeekError(f"Request error while calling DeepSeek: {exc}") from exc
            time.sleep(0.8 * (attempt + 1))
        except (ValueError, json.JSONDecodeError) as exc:
            raise DeepSeekError("Failed to parse DeepSeek JSON response.") from exc
        except DeepSeekError as exc:
            last_exc = exc
            if attempt >= max_retries:
                raise
            time.sleep(0.8 * (attempt + 1))
        except Exception as exc:
            last_exc = exc
            if attempt >= max_retries:
                raise DeepSeekError(f"Unexpected error while calling DeepSeek: {exc}") from exc
            time.sleep(0.8 * (attempt + 1))

    raise DeepSeekError("DeepSeek call failed.") from last_exc


def deepseek_structured_answer(
    *,
    question: str,
    context: str,
    api_key: Optional[str] = None,
    model: str = "deepseek-chat",
) -> Dict[str, Any]:
    system = (
        "You are an enterprise diagnostics copilot for Cummins engine service teams. "
        "Return ONLY valid JSON with keys: title, summary, key_findings, recommended_actions, risks, follow_ups. "
        "Each list value must be an array of short strings."
    )

    user = f"CONTEXT:\n{context}\n\nQUESTION:\n{question}\n"

    result = deepseek_chat(
        [
            DeepSeekChatMessage(role="system", content=system),
            DeepSeekChatMessage(role="user", content=user),
        ],
        api_key=api_key,
        model=model,
    )

    parsed, err = _try_parse_json(result.content)
    if parsed is None:
        return {
            "title": "AI Assistant",
            "summary": result.content.strip(),
            "key_findings": [],
            "recommended_actions": [],
            "risks": ["Model output was not valid JSON."],
            "follow_ups": ["Ask the assistant to output valid JSON."],
            "_raw": result.content,
            "_json_error": err,
        }

    return parsed
