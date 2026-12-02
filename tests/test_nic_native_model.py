import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("nic_native_model", ROOT / "src/nic_native_model.py")
m = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = m
SPEC.loader.exec_module(m)


def valid_rows(count, prefix):
    return [
        {"example_id": f"{prefix}-{i}", "source_group": f"{prefix}-group-{i}",
         "input": f"Question {i}", "target": f"Answer {i}",
         "created_at": "2026-12-01T00:00:00+00:00",
         "evidence_digest": "a" * 64, "label": "REVISE"}
        for i in range(count)
    ]


def valid_report(train_count=100, eval_count=25):
    return {
        "status": "DATASET_READY_FOR_REVIEW",
        "summary": {"split_group_overlap": False, "train": train_count,
                    "evaluation": eval_count, "accepted": train_count + eval_count},
        "guardrails": {
            "fine_tuning_performed": False,
            "trade_authorized": False,
            "publication_authorized": False,
        },
    }


def test_training_refuses_small_or_overlapping_dataset():
    with pytest.raises(ValueError, match="insufficient_verified_examples"):
        m._validate_dataset(valid_rows(10, "tr"), valid_rows(5, "ev"),
                            valid_report(10, 5))
    train = valid_rows(100, "tr")
    evaluation = valid_rows(25, "ev")
    evaluation[0]["source_group"] = train[0]["source_group"]
    with pytest.raises(ValueError, match="source_group_overlap"):
        m._validate_dataset(train, evaluation, valid_report())


def test_training_refuses_missing_report_guardrails():
    report = valid_report()
    report["guardrails"]["publication_authorized"] = True
    with pytest.raises(ValueError, match="owner_safety_guardrail_missing"):
        m._validate_dataset(valid_rows(100, "tr"), valid_rows(25, "ev"), report)


def test_native_transformer_trains_saves_and_reloads(tmp_path):
    pytest.importorskip("torch")
    rows = [
        {"input": "greet", "target": "hello"},
        {"input": "farewell", "target": "goodbye"},
    ]
    config = m.NICModelConfig(d_model=16, nhead=2, num_layers=1, max_seq_len=96)
    model, metrics = m.train_model(rows, rows, seed=123, epochs=1, config=config)
    assert metrics["weights_initialized_from"] == "random"
    assert metrics["external_model_used"] is False
    assert metrics["evaluation_loss"] >= 0
    path = tmp_path / "candidate.pt"
    saved = m.save_checkpoint(model, metrics, path)
    loaded, payload = m.load_checkpoint(path)
    assert saved["sha256"]
    assert payload["training_provenance"]["external_model_used"] is False
    assert loaded.config.d_model == 16
    assert isinstance(m.generate(loaded, "greet", max_new_tokens=3), str)


def test_tokenizer_round_trip_utf8():
    text = "NIC बुद्धिमान AI"
    assert m.decode_bytes(m.encode_bytes(text)) == text
