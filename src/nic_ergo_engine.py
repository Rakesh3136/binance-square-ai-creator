"""Optional self-hosted Amazon Ergo inference for NIC.

This adapter uses the upstream Hugging Face Transformers Ergo implementation.
It is deliberately opt-in: loading the model downloads/loads hundreds of GB of
weights and requires substantial GPU memory and supported inference kernels.
"""
from __future__ import annotations

import os
from threading import Lock
from typing import Any

DEFAULT_MODEL_ID = "Amazon-FMR/Ergo"
_model: Any | None = None
_tokenizer: Any | None = None
_load_lock = Lock()


def ergo_enabled() -> bool:
    return os.getenv("NIC_ENABLE_LOCAL_ERGO", "").strip().lower() in {"1", "true", "yes"}


def load_ergo(*, model_id: str | None = None, tokenizer_cls: Any = None, model_cls: Any = None):
    """Load Ergo once per process; injectable classes keep tests hardware-free."""
    global _model, _tokenizer
    if not ergo_enabled():
        raise RuntimeError("local_ergo_disabled")
    with _load_lock:
        if _model is not None and _tokenizer is not None:
            return _tokenizer, _model
        if tokenizer_cls is None or model_cls is None:
            try:
                from transformers import AutoModelForCausalLM, AutoTokenizer
            except ImportError as exc:
                raise RuntimeError("ergo_dependencies_missing_install_requirements_ergo") from exc
            tokenizer_cls = tokenizer_cls or AutoTokenizer
            model_cls = model_cls or AutoModelForCausalLM
        selected = model_id or os.getenv("NIC_ERGO_LOCAL_MODEL_ID", DEFAULT_MODEL_ID)
        local_only = os.getenv("NIC_ERGO_LOCAL_FILES_ONLY", "false").lower() in {"1", "true", "yes"}
        _tokenizer = tokenizer_cls.from_pretrained(selected, local_files_only=local_only)
        _model = model_cls.from_pretrained(selected, device_map="auto", local_files_only=local_only)
        return _tokenizer, _model


def generate_reply(messages: list[dict[str, str]], *, max_new_tokens: int = 2048) -> str:
    """Generate a text-only reply. Screen/image understanding needs a separate vision model."""
    if not isinstance(messages, list) or not messages:
        raise ValueError("ergo_messages_required")
    allowed_roles = {"system", "user", "assistant"}
    normalized: list[dict[str, str]] = []
    for item in messages:
        if not isinstance(item, dict) or item.get("role") not in allowed_roles:
            raise ValueError("ergo_message_invalid")
        content = item.get("content")
        if not isinstance(content, str):
            raise ValueError("ergo_message_content_invalid")
        normalized.append({"role": item["role"], "content": content})
    if not isinstance(max_new_tokens, int) or not 1 <= max_new_tokens <= 8192:
        raise ValueError("ergo_max_new_tokens_invalid")
    tokenizer, model = load_ergo()
    inputs = tokenizer.apply_chat_template(
        normalized, add_generation_prompt=True, tokenize=True,
        return_dict=True, return_tensors="pt"
    ).to(model.device)
    output = model.generate(**inputs, max_new_tokens=max_new_tokens)
    prompt_tokens = inputs["input_ids"].shape[-1]
    answer = tokenizer.decode(output[0][prompt_tokens:], skip_special_tokens=True)
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError("ergo_returned_empty_response")
    return answer.strip()


def reset_loaded_model_for_tests() -> None:
    """Reset cached model objects; intended only for isolated tests."""
    global _model, _tokenizer
    with _load_lock:
        _model = None
        _tokenizer = None
