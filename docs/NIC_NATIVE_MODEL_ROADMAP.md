# NIC Native Intelligence and Model Ownership Roadmap

## Owner direction

NIC is intended to become an independently operated AI system with its own trained model weights. A third-party chat API or local model runner is not NIC's identity or permanent brain. Ollama is not a required component of this direction; the existing opt-in adapter is an experimental provider path only and must not be described as NIC's native intelligence.

A NIC-owned model means NIC's own model architecture/configuration, training datasets with documented rights and provenance, reproducible training runs, resulting weight artifacts, evaluation reports, and versioned promotion/rollback. Merely wrapping, renaming, or serving another provider's model does not qualify.

## Architecture layers

1. **Cognitive runtime (NIC-owned software):** task decomposition, planning, working memory, long-term memory retrieval, tool permissions, dynamic specialist creation, verification, reflection, and owner controls. Model calls are replaceable interfaces, not the source of owner policy.
2. **Data and experience layer:** provenance-tracked examples from permitted public/licensed sources, NIC task traces, owner feedback, and verified outcomes. Every example records collection basis, timestamp, source group, consent/license status, reviewer status, and evidence digest. Secrets, credentials, private user data, and unlicensed scraped material are excluded.
3. **Training lab:** deterministic preprocessing, deduplication, chronological and source-group-separated splits, tokenizer/model config, reproducible training, checkpointing, evaluation, and artifact hashes.
4. **Native model runtime:** loads only a model version in NIC's registry; supports inference locally or on an owner-approved host. The runtime must fail closed if the selected model is missing. No silent hosted-provider fallback.
5. **Model governance:** candidate → evaluated → owner-approved → staged → promoted, with rollback to the last approved version. Training cannot change permissions, emergency STOP, publication gates, or production deployment authority.

## Training strategy

### Stage A — build NIC's own small model first

Implement a compact decoder-only transformer in a separately versioned nic-native-model package, using a documented tokenizer, configuration, seeded initialization, training loop, checkpoint format, and inference interface. Start with a small experimental parameter count that can be trained and evaluated on available hardware. The first objective is to prove reproducible end-to-end training and inference—not to claim frontier-level general intelligence.

Train from random initialization on a carefully curated, rights-cleared corpus. Keep the corpus manifest, tokenizer version, configuration, compute budget, run seed, code revision, and checkpoint hash with every run. If available hardware cannot support a meaningful run, report the exact blocker; do not silently switch to another model.

### Stage B — teach useful NIC capabilities

Create task-specific supervised examples for instruction following, structured tool selection, planning summaries, code tasks, research synthesis, and safe refusal/permission behavior. Use concise decision rationales, not private chain-of-thought. Keep training and evaluation separated by source group and time. No outcome leakage: a forecast input may contain only information available at decision time; later outcomes are labels only.

### Stage C — improve with verified experience

Use human-reviewed corrections and verified task outcomes. Reward labels must be grounded: views are not earnings; creator rewards require paid/reward evidence; market outcomes require terminal evidence. Never train on fabricated success, unresolved outcomes, or unreviewed synthetic data. Compare every candidate against the previous approved model and fixed held-out benchmarks.

### Stage D — increase capability only when justified

Scale model size and training compute only after the small model demonstrates reproducible quality gains and the owner approves a resource plan. Full foundation-model training at large scale requires substantial compute, storage, data engineering, and budget; it cannot be promised on GitHub Actions or a typical phone. Prefer staged experiments and transparent hardware requirements. Do not provision paid compute or hosting without explicit owner approval.

## Mandatory gates

- Data rights/provenance and privacy audit before training.
- Reproducible train/eval split with no source-group overlap.
- Minimum dataset-size thresholds are necessary but not sufficient.
- Held-out task benchmarks and baseline comparison for each model version.
- Safety, prompt-injection, tool-permission, and owner-control regression tests.
- Model artifact checksum, training manifest, evaluation report, and rollback target.
- No automatic model promotion, production deployment, trading, or Binance Square publishing from a training job.
- External-model use, if ever temporarily enabled for research, must be explicit, disclosed, and disabled for native-model independence tests.

## Independence acceptance test

A release may be called NIC-native-model capable only when a reproducible NIC-trained checkpoint is loaded by NIC's runtime and passes a published benchmark with all external model API credentials absent and outbound model-provider access blocked. The test report must identify the checkpoint hash, model config, benchmark version, task success rate, failure cases, latency, memory use, and hardware.

A stronger claim of independent NIC intelligence additionally requires successful multi-step tasks using NIC memory and tools, dynamic specialist orchestration, safe permission enforcement, and recovery from failures—all with external model APIs disabled.

## Current repository baseline (do not overclaim)

- src/nic_distillation_lab.py builds an evidence-gated teacher/student dataset and report. It does not train model weights.
- docs/NIC_DISTILLATION_LAB.md defines reviewed input requirements and promotion gates.
- The current distillation workflow audits data splits and guardrails; it is not a model-training workflow.
- The native-model work is independent of any local-model runner or hosted inference provider. No external provider is defined as NIC's permanent brain.
- No native model checkpoint, completed training run, or external-provider-disabled independence result is claimed by this document.

## Next implementation milestones

1. Add a minimal native transformer package with seeded initialization, tokenizer contract, CPU smoke training, checkpoint save/load, and deterministic tests.
2. Add a training CLI that consumes only the audited dataset format and refuses training when provenance, sample count, split isolation, or eval requirements fail.
3. Add held-out evaluation and a model registry with immutable artifact hashes and owner-controlled promotion/rollback.
4. Integrate the native runtime behind a feature flag without changing existing creator publication, trading, or owner-control behavior.
5. Run the external-provider-disabled independence acceptance test on an owner-approved machine and publish its evidence.

This roadmap does not authorize paid compute, new credentials, deployment, PR merging, publishing, or trading.
