"""Train a NIC-owned candidate checkpoint from the audited distillation dataset."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from nic_native_model import _validate_dataset, save_checkpoint, train_model


def read_jsonl(path: Path):
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid_jsonl:{path}:{line_number}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"jsonl_row_must_be_object:{path}:{line_number}")
        rows.append(row)
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, default=Path("data/intelligence/nic_distillation_train.jsonl"))
    parser.add_argument("--eval", type=Path, default=Path("data/intelligence/nic_distillation_eval.jsonl"))
    parser.add_argument("--report", type=Path, default=Path("data/intelligence/nic_distillation_report.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("models/candidates"))
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    args = parser.parse_args()

    train_rows = read_jsonl(args.train)
    eval_rows = read_jsonl(args.eval)
    report = json.loads(args.report.read_text(encoding="utf-8"))
    _validate_dataset(train_rows, eval_rows, report)

    model, metrics = train_model(
        train_rows, eval_rows, seed=args.seed, epochs=args.epochs,
        learning_rate=args.learning_rate,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    checkpoint = save_checkpoint(model, metrics, args.output_dir / "nic-native-candidate.pt")
    manifest = {
        "schema": "NIC-NATIVE-TRAINING-RUN-1",
        "status": "CANDIDATE_NOT_PROMOTED",
        "metrics": metrics,
        "dataset_sha256": report.get("summary", {}).get("dataset_sha256"),
        "checkpoint": checkpoint,
        "promotion": {
            "approved": False,
            "requires_owner_review": True,
            "requires_separate_held_out_benchmark": True,
        },
        "safety": {
            "external_model_used": False,
            "trade_authorized": False,
            "publication_authorized": False,
            "production_deployment_authorized": False,
        },
    }
    manifest_path = args.output_dir / "training-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
