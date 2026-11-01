"""
NVIDIA NIM Nemotron Service for Industry Verse AI
════════════════════════════════════════════════
Integrates NVIDIA Nemotron reasoning models (e.g. nvidia/nemotron-3.5-lightning-30b-a3b)
via the OpenAI-compatible NVIDIA NIM API endpoint.
Provides deep industrial reasoning, root cause analysis, and JSON structured generation.
"""
import os
import re
import json
import logging
from typing import Dict, Any, Optional
from openai import OpenAI

logger = logging.getLogger(__name__)

# Default NVIDIA endpoint configuration
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
DEFAULT_NVIDIA_MODEL = os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b")

_nvidia_client: Optional[OpenAI] = None


def get_nvidia_client() -> OpenAI:
    """Retrieve or initialize the cached NVIDIA NIM OpenAI-compatible client."""
    global _nvidia_client
    if _nvidia_client is None:
        api_key = os.getenv("NVIDIA_API_KEY")
        if not api_key:
            raise ValueError("NVIDIA_API_KEY is not configured in environment.")
        _nvidia_client = OpenAI(
            base_url=NVIDIA_BASE_URL,
            api_key=api_key,
            timeout=60.0
        )
    return _nvidia_client


def _clean_json_text(text: str) -> str:
    """Extract clean JSON object/array from model output, stripping markdown and reasoning tags."""
    if not text:
        return "{}"
    
    # 1. Strip <think>...</think> blocks if present
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
    text = re.sub(r'<think>.*$', '', text, flags=re.DOTALL)

    # 2. Strip markdown fences
    text = re.sub(r'```(?:json)?\s*', '', text)
    text = text.replace('```', '').strip()

    # 3. Locate outermost JSON braces
    for start_char, end_char in [('{', '}'), ('[', ']')]:
        start_idx = text.find(start_char)
        if start_idx == -1:
            continue

        depth = 0
        in_string = False
        escape_next = False

        for i, ch in enumerate(text[start_idx:], start=start_idx):
            if escape_next:
                escape_next = False
                continue
            if ch == '\\' and in_string:
                escape_next = True
                continue
            if ch == '"' and not escape_next:
                in_string = not in_string
            if not in_string:
                if ch == start_char:
                    depth += 1
                elif ch == end_char:
                    depth -= 1
                    if depth == 0:
                        return text[start_idx:i + 1]

    return text


def generate_nvidia_json(
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.2,
    max_tokens: int = 3000
) -> Dict[str, Any]:
    """
    Executes a structured JSON call using NVIDIA Nemotron.
    Includes fallback to reasoning_content if content is empty.
    """
    client = get_nvidia_client()
    target_model = model or DEFAULT_NVIDIA_MODEL

    system_instruction = (
        "You are a specialized industrial reliability engineer and diagnostic intelligence system. "
        "Strictly adhere to the user's requested JSON schema. Output ONLY valid, parsable JSON without conversational filler."
    )

    # First attempt: Disable explicit thinking for direct JSON formatting speed
    try:
        response = client.chat.completions.create(
            model=target_model,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_tokens=max_tokens,
            extra_body={"chat_template_kwargs": {"enable_thinking": False}}
        )
        msg = response.choices[0].message
        raw_text = msg.content or getattr(msg, "reasoning_content", None) or ""
        cleaned = _clean_json_text(raw_text)
        return json.loads(cleaned)
    except Exception as e:
        logger.warning(f"[NVIDIA Nemotron] Fast JSON attempt failed ({e}). Retrying with standard reasoning...")

    # Second attempt: Standard call allowing internal reasoning budget
    response = client.chat.completions.create(
        model=target_model,
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": prompt}
        ],
        temperature=temperature,
        max_tokens=max_tokens
    )
    msg = response.choices[0].message
    raw_text = msg.content or getattr(msg, "reasoning_content", None) or ""
    cleaned = _clean_json_text(raw_text)
    return json.loads(cleaned)


def generate_nvidia_text(
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.3,
    max_tokens: int = 2000
) -> str:
    """Generate freeform analytical text using NVIDIA Nemotron."""
    client = get_nvidia_client()
    target_model = model or DEFAULT_NVIDIA_MODEL

    response = client.chat.completions.create(
        model=target_model,
        messages=[
            {"role": "system", "content": "You are a senior industrial reliability and diagnostic engineering assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=temperature,
        max_tokens=max_tokens
    )
    msg = response.choices[0].message
    return msg.content or getattr(msg, "reasoning_content", "") or ""
