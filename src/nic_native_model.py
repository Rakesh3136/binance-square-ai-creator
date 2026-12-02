"""NIC's first from-scratch byte-level decoder transformer.

This is a deliberately small research prototype, not a capable foundation model.
It owns its architecture and initializes weights randomly; it never downloads or
loads third-party model weights and has no hosted inference fallback.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable

BOS = 256
SEP = 257
EOS = 258
VOCAB_SIZE = 259


@dataclass(frozen=True)
class NICModelConfig:
    vocab_size: int = VOCAB_SIZE
    d_model: int = 64
    nhead: int = 4
    num_layers: int = 2
    max_seq_len: int = 256
    dropout: float = 0.0


def _torch():
    try:
        import torch
        from torch import nn
    except ImportError as exc:
        raise RuntimeError(
            "NIC native training requires PyTorch. Install requirements-native-model.txt."
        ) from exc
    return torch, nn


def encode_bytes(text: str) -> list[int]:
    return list(text.encode("utf-8"))


def decode_bytes(tokens: Iterable[int]) -> str:
    return bytes(int(t) for t in tokens if 0 <= int(t) <= 255).decode("utf-8", errors="replace")


def build_model(config: NICModelConfig | None = None):
    torch, nn = _torch()
    cfg = config or NICModelConfig()

    class DecoderBlock(nn.Module):
        def __init__(self):
            super().__init__()
            self.norm1 = nn.LayerNorm(cfg.d_model)
            self.attn = nn.MultiheadAttention(
                cfg.d_model, cfg.nhead, dropout=cfg.dropout, batch_first=True
            )
            self.norm2 = nn.LayerNorm(cfg.d_model)
            self.mlp = nn.Sequential(
                nn.Linear(cfg.d_model, 4 * cfg.d_model),
                nn.GELU(),
                nn.Linear(4 * cfg.d_model, cfg.d_model),
                nn.Dropout(cfg.dropout),
            )

        def forward(self, x, causal_mask):
            z = self.norm1(x)
            attended, _ = self.attn(
                z, z, z, attn_mask=causal_mask, need_weights=False
            )
            x = x + attended
            return x + self.mlp(self.norm2(x))

    class NICTransformer(nn.Module):
        def __init__(self):
            super().__init__()
            self.config = cfg
            self.token_embedding = nn.Embedding(cfg.vocab_size, cfg.d_model)
            self.position_embedding = nn.Embedding(cfg.max_seq_len, cfg.d_model)
            self.blocks = nn.ModuleList(DecoderBlock() for _ in range(cfg.num_layers))
            self.final_norm = nn.LayerNorm(cfg.d_model)
            self.lm_head = nn.Linear(cfg.d_model, cfg.vocab_size, bias=False)
            self.lm_head.weight = self.token_embedding.weight

        def forward(self, token_ids):
            _, length = token_ids.shape
            if length > cfg.max_seq_len:
                raise ValueError("sequence_exceeds_model_context")
            positions = torch.arange(length, device=token_ids.device).unsqueeze(0)
            x = self.token_embedding(token_ids) + self.position_embedding(positions)
            mask = torch.triu(
                torch.ones(length, length, dtype=torch.bool, device=token_ids.device),
                diagonal=1,
            )
            for block in self.blocks:
                x = block(x, mask)
            return self.lm_head(self.final_norm(x))

    return NICTransformer()


def _training_sequence(row: dict[str, Any], max_seq_len: int) -> tuple[list[int], list[int]]:
    prompt = "Task: " + str(row["input"]).strip() + "\nAnswer: "
    answer = str(row["target"]).strip()
    prompt_tokens = encode_bytes(prompt)
    answer_tokens = encode_bytes(answer) + [EOS]
    # Reserve at least one target token; truncate prompt first, never the target.
    if len(answer_tokens) + 2 > max_seq_len:
        answer_tokens = answer_tokens[: max_seq_len - 2]
        answer_tokens[-1] = EOS
    prompt_tokens = prompt_tokens[: max_seq_len - len(answer_tokens) - 2]
    sequence = [BOS] + prompt_tokens + [SEP] + answer_tokens
    target_start = 1 + len(prompt_tokens) + 1
    inputs = sequence[:-1]
    labels = sequence[1:]
    labels = [token if index + 1 >= target_start else -100
              for index, token in enumerate(labels)]
    return inputs, labels


def _validate_dataset(train_rows, eval_rows, report):
    summary = report.get("summary", {})
    guardrails = report.get("guardrails", {})
    if report.get("status") != "DATASET_READY_FOR_REVIEW":
        raise ValueError("dataset_report_not_ready")
    if guardrails.get("fine_tuning_performed") is not False:
        raise ValueError("unexpected_dataset_report_guardrail")
    if guardrails.get("trade_authorized") is not False or guardrails.get("publication_authorized") is not False:
        raise ValueError("owner_safety_guardrail_missing")
    if summary.get("split_group_overlap") is not False:
        raise ValueError("train_eval_source_group_overlap")
    if len(train_rows) < 100 or len(eval_rows) < 25:
        raise ValueError("insufficient_verified_examples_for_training")
    train_groups = {row.get("source_group") for row in train_rows}
    eval_groups = {row.get("source_group") for row in eval_rows}
    if None in train_groups or None in eval_groups or train_groups & eval_groups:
        raise ValueError("train_eval_source_group_overlap")
    for row in train_rows + eval_rows:
        if not all(isinstance(row.get(key), str) and row[key].strip()
                   for key in ("input", "target", "source_group", "example_id")):
            raise ValueError("malformed_distillation_example")
    if summary.get("train") != len(train_rows) or summary.get("evaluation") != len(eval_rows):
        raise ValueError("dataset_report_count_mismatch")
    if summary.get("accepted") != len(train_rows) + len(eval_rows):
        raise ValueError("dataset_report_accepted_count_mismatch")
    for row in train_rows + eval_rows:
        if not isinstance(row.get("created_at"), str) or not row["created_at"].strip():
            raise ValueError("missing_example_timestamp")
        if not isinstance(row.get("evidence_digest"), str) or len(row["evidence_digest"]) != 64:
            raise ValueError("missing_evidence_digest")
        if not isinstance(row.get("label"), str) or not row["label"].strip():
            raise ValueError("missing_reviewed_label")


def train_model(
    train_rows: list[dict[str, Any]],
    eval_rows: list[dict[str, Any]],
    *,
    seed: int = 17,
    epochs: int = 1,
    learning_rate: float = 3e-4,
    config: NICModelConfig | None = None,
) -> tuple[Any, dict[str, Any]]:
    torch, nn = _torch()
    if epochs < 1 or epochs > 20:
        raise ValueError("epochs_must_be_between_1_and_20")
    if not train_rows or not eval_rows:
        raise ValueError("training_and_evaluation_data_required")
    cfg = config or NICModelConfig()
    torch.manual_seed(seed)
    model = build_model(cfg)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)
    losses = []
    for _ in range(epochs):
        model.train()
        epoch_losses = []
        for row in train_rows:
            inputs, labels = _training_sequence(row, cfg.max_seq_len)
            x = torch.tensor([inputs], dtype=torch.long)
            y = torch.tensor([labels], dtype=torch.long)
            optimizer.zero_grad(set_to_none=True)
            logits = model(x)
            loss = nn.functional.cross_entropy(
                logits.reshape(-1, cfg.vocab_size), y.reshape(-1), ignore_index=-100
            )
            if not torch.isfinite(loss):
                raise RuntimeError("non_finite_training_loss")
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            epoch_losses.append(float(loss.detach()))
        losses.append(sum(epoch_losses) / len(epoch_losses))
    model.eval()
    eval_losses = []
    with torch.no_grad():
        for row in eval_rows:
            inputs, labels = _training_sequence(row, cfg.max_seq_len)
            logits = model(torch.tensor([inputs], dtype=torch.long))
            target = torch.tensor([labels], dtype=torch.long)
            loss = nn.functional.cross_entropy(
                logits.reshape(-1, cfg.vocab_size), target.reshape(-1), ignore_index=-100
            )
            eval_losses.append(float(loss))
    metrics = {
        "training_loss_by_epoch": losses,
        "evaluation_loss": sum(eval_losses) / len(eval_losses),
        "train_examples": len(train_rows),
        "evaluation_examples": len(eval_rows),
        "seed": seed,
        "epochs": epochs,
        "model_config": asdict(cfg),
        "weights_initialized_from": "random",
        "external_model_used": False,
    }
    return model, metrics


def save_checkpoint(model, metrics: dict[str, Any], output: str | Path) -> dict[str, Any]:
    torch, _ = _torch()
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "format": "NIC-NATIVE-TRANSFORMER-1",
        "config": asdict(model.config),
        "state_dict": model.state_dict(),
        "metrics": metrics,
        "training_provenance": {
            "architecture": "NIC byte-level decoder transformer",
            "weights_initialized_from": "random",
            "external_model_used": False,
        },
    }
    torch.save(payload, destination)
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    return {"checkpoint": str(destination), "sha256": digest, "bytes": destination.stat().st_size}


def load_checkpoint(path: str | Path):
    torch, _ = _torch()
    payload = torch.load(Path(path), map_location="cpu", weights_only=True)
    if payload.get("format") != "NIC-NATIVE-TRANSFORMER-1":
        raise ValueError("unsupported_nic_checkpoint_format")
    model = build_model(NICModelConfig(**payload["config"]))
    model.load_state_dict(payload["state_dict"], strict=True)
    model.eval()
    return model, payload


def smoke_train() -> dict[str, Any]:
    """Tiny deterministic architecture test only; never creates a promotable model."""
    torch, _ = _torch()
    rows = [
        {"input": "say hello", "target": "Hello."},
        {"input": "say goodbye", "target": "Goodbye."},
    ]
    model, metrics = train_model(
        rows, rows, seed=17, epochs=1,
        config=NICModelConfig(d_model=16, nhead=2, num_layers=1, max_seq_len=96),
    )
    return {"model": model, "metrics": metrics}


def generate(model, prompt: str, max_new_tokens: int = 80) -> str:
    """Greedy local generation from a loaded NIC checkpoint; no network calls."""
    torch, _ = _torch()
    if max_new_tokens < 1 or max_new_tokens > 256:
        raise ValueError("max_new_tokens_must_be_between_1_and_256")
    model.eval()
    tokens = [BOS] + encode_bytes("Task: " + prompt.strip() + "\\nAnswer: ") + [SEP]
    tokens = tokens[-model.config.max_seq_len:]
    with torch.no_grad():
        for _ in range(max_new_tokens):
            context = tokens[-model.config.max_seq_len:]
            logits = model(torch.tensor([context], dtype=torch.long))
            next_token = int(torch.argmax(logits[0, -1]).item())
            if next_token == EOS:
                break
            if next_token <= 255:
                tokens.append(next_token)
            else:
                break
    answer_start = tokens.index(SEP) + 1 if SEP in tokens else len(tokens)
    return decode_bytes(tokens[answer_start:])
