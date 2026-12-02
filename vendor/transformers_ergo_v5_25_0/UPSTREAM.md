# Vendored Amazon Ergo model implementation (Hugging Face Transformers)

The Python files in this directory are copied from the upstream Hugging Face
Transformers project, release tag `v5.25.0`, commit
`9bb706e3f2e002574448394393d075b567b99373`.

Upstream source directory:
https://github.com/huggingface/transformers/tree/v5.25.0/src/transformers/models/ergo

Files copied:
- `__init__.py`
- `configuration_ergo.py`
- `modeling_ergo.py`
- `modular_ergo.py`
- `tokenization_ergo.py`

Copyright © Hugging Face and contributors. These copied source files are
licensed under Apache License 2.0; see `LICENSE-APACHE-2.0.txt`.

NIC's runtime adapter uses the supported public Transformers API and pins
`transformers==5.25.0` in `requirements-ergo.txt`. The vendored files are
kept for local source inspection and attribution; they are not imported as a
standalone replacement for the Transformers package.

**Model weights are separate.** Amazon Ergo weights are not copied into this
repository. They are hosted at https://huggingface.co/Amazon-FMR/Ergo and are
subject to Amazon's separate Amazon Ergo Open-Weights License and Acceptable
Use Policy. The model is approximately 626 GB in MXFP4 precision according
to the model card. Downloading or running it requires substantial compatible
hardware and storage.
