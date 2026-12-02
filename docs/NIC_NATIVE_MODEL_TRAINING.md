# NIC Native Model: first training prototype

## What this is

NIC now has a small, NIC-authored decoder-only transformer implementation in `src/nic_native_model.py`. It uses a byte-level UTF-8 tokenizer, randomly initialized token/position embeddings and causal-attention blocks, a local training loop, greedy local generation, and a versioned checkpoint format.

It does not download pretrained weights, call an external model API, use Ollama, or silently fall back to a hosted provider. This is a tiny research prototype—not a capable general-purpose assistant or evidence that NIC is already independently intelligent.

## Install

On an owner-controlled machine with Python 3.12 and sufficient RAM/CPU (a GPU is optional for the first small experiment):

```bash
python -m pip install -r requirements-native-model.txt
```

## Build and audit the dataset

Add only reviewed, provenance-backed examples to the two JSONL inputs described in [NIC Distillation Lab](NIC_DISTILLATION_LAB.md), then run the **NIC Distillation Dataset Activation** workflow. The builder writes:

- `data/intelligence/nic_distillation_train.jsonl`
- `data/intelligence/nic_distillation_eval.jsonl`
- `data/intelligence/nic_distillation_report.json`

Training refuses to start unless the report is ready, train/evaluation groups are disjoint, the report counts match, at least 100 training examples and 25 evaluation examples exist, and owner safety flags remain disabled. These thresholds are only minimum gates, not a quality guarantee.

## Train a NIC-native candidate

```bash
python scripts/train_nic_native_model.py --epochs 1 --seed 17
```

The command writes a candidate checkpoint and training manifest under `models/candidates/`. The manifest includes dataset digest, model config, train/evaluation loss, checkpoint SHA-256, and the fact that no external model was used. The checkpoint is **not promoted** automatically. It must remain a candidate until separately benchmarked and explicitly reviewed by the owner.

## Use a checkpoint locally

`load_checkpoint(path)` loads only the NIC checkpoint format. `generate(model, prompt)` performs local greedy decoding. There is no hosted fallback. A model checkpoint trained on a small dataset may produce poor or incoherent output; evaluate it before any practical use.

## CI and limitations

The **NIC Native Model Prototype** workflow installs PyTorch on a GitHub-hosted CPU runner and tests a tiny one-epoch smoke training cycle, checkpoint save/load, UTF-8 round-trip, and dataset safety gates. This CI smoke run uses tiny in-memory test strings only; it is not a production training run and produces no promotable model.

A real NIC model training run has not yet been performed on owner data or owner hardware. No checkpoint is committed. Large foundation-model training requires substantial compute, storage, and rights-cleared data; no paid compute or hosting is provisioned by this change.

Training cannot authorize trades, Binance Square publication, permission changes, emergency-stop changes, or production deployment.
