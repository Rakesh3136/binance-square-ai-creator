# NIC Cloudflare edge bootstrap

This is a deliberately limited Cloudflare Worker adapter, not a port of the full Python NIC OS.

## AI provider
NIC chat uses Cloudflare Workers AI through the Worker `AI` binding. It does not call OpenAI or an external paid inference API. Default model: `@cf/zai-org/glm-4.7-flash`, a Cloudflare-hosted open model with multilingual dialogue, reasoning, and function-calling support. Model selection is configurable with `NIC_CHAT_MODEL`.

Workers AI Free currently includes 10,000 Neurons per day. On Workers Free, requests fail after the daily free allocation is exceeded. No paid upgrade or overage is authorized; do not change billing without explicit owner approval.

## Routes
- `GET /healthz`: reports configuration booleans and model identity, never secret values.
- `POST /chat`: requires `Authorization: Bearer <NIC_CHAT_ACCESS_TOKEN>`; invokes Workers AI and stores user/assistant messages in D1. Pass returned `conversation_id` on later messages to resume; omit it to start a new conversation.
- `GET /activity`: requires separate owner token; returns last 100 append-only activity summaries.
- `GET /virtual-devices`: requires owner token; returns registered Android/Windows device state and whether the separately hosted device provider is reachable.
- `POST /virtual-devices/{android|windows}/actions`: requires owner token; requests start/stop/restart through the authenticated HTTPS device-host adapter. Without a configured and verified provider, actions are safely blocked.
- `POST /activity`: requires owner token; appends a bounded activity summary.

Conversation messages live in `nic_messages`; the activity journal remains separate and append-only. Only user and assistant messages are persisted, not hidden reasoning. The chat token authorizes the single-owner chat service; do not distribute it to untrusted clients.

## Required Worker secrets
Set through Wrangler or Cloudflare dashboard; never commit them:
- `NIC_CHAT_ACCESS_TOKEN`
- `NIC_OWNER_CONTROL_TOKEN` (different random token)
- `NIC_DEVICE_HOST_TOKEN` (only when a separately deployed HTTPS device host is ready)
Cloudflare Workers AI remains the default and requires no external model key. Amazon Ergo is an optional provider; when explicitly selected it requires AWS Bedrock credentials and incurs Bedrock token charges. Do not configure AWS credentials, enable Bedrock, or incur charges without the owner's explicit approval.

## Virtual device host bridge
Set `NIC_DEVICE_HOST_URL` as a Worker variable and `NIC_DEVICE_HOST_TOKEN` as a Worker secret only after deploying a compatible host adapter. The Worker requires HTTPS, forwards owner-authenticated lifecycle actions with a dedicated host credential, validates the echoed request ID/device type/state, and records action receipts. A missing, unreachable, or malformed host never produces a successful device state. See [`../nic-device-host/README.md`](../nic-device-host/README.md) for the host API contract. This bridge is not itself a VM host and does not create Android or Windows machines.

## Bindings
- Workers AI binding `AI`
- D1 binding `DB`, database `nic-activity-journal`

## Deploy
```sh
npx wrangler d1 migrations apply nic-activity-journal --remote
npx wrangler secret put NIC_CHAT_ACCESS_TOKEN
npx wrangler secret put NIC_OWNER_CONTROL_TOKEN
npx wrangler deploy
```
The database points to the account's APAC D1 database. No paid upgrade is configured or authorized.

## Capability boundary
This adapter does not import or execute the Python NIC orchestrator. Existing Python API uses `http.server`, local SQLite, filesystem artifacts, and packages that are not a drop-in Workers runtime. This adapter currently offers authenticated model chat, D1-backed conversation memory, owner activity journal, and an optional authenticated virtual-device host bridge. No real host is currently connected; Android/Windows virtualization, live screen streaming and remote input are not yet available. It does not yet have live research tools, dynamic specialist tool execution, Binance publishing, reward ingestion, scheduled creator loop, browser automation, or full owner autonomy controls. Do not call NIC fully live or production-complete on this basis.

Next work: port read-only research tools to Workers-compatible code, then add a bounded dynamic specialist executor with explicit permissions. Publishing remains disabled until authorization, originality, eligibility, duplicate-prevention, and publication-proof gates are connected and tested.

## Optional Amazon Ergo coding/reasoning provider

An optional Amazon Bedrock Converse adapter is included for Amazon Ergo 1.0. It is **disabled by default**; the committed setting remains `NIC_CHAT_PROVIDER = "cloudflare_workers_ai"`, so existing NIC chat continues to use Cloudflare Workers AI.

To use Ergo only after the owner approves AWS billing and supplies credentials through Worker secrets:
- Set Worker variable `NIC_CHAT_PROVIDER=amazon_bedrock_ergo`.
- Set secrets `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`; set `AWS_SESSION_TOKEN` only for temporary credentials.
- Keep `NIC_ERGO_REGION=us-east-1` and `NIC_ERGO_MODEL_ID=global.amazon.ergo-1.0` unless the chosen Bedrock inference profile requires another supported configuration.
- Check `GET /healthz` for `amazon_ergo_credentials_configured` before sending a test chat.

The adapter signs Bedrock Converse requests with AWS Signature Version 4 and stores the resulting assistant reply in the same D1 conversation history. A selected Ergo failure is returned as an error; NIC does not silently switch to another model and misrepresent which engine answered. Never place AWS credentials in the browser, frontend bundle, repository, or chat payload.

Important limits:
- Amazon's official service card describes Ergo as **text-in/text-out**; it cannot interpret screenshots or diagrams. Keep a vision-capable model/device-screen perception path for NIC's virtual-device vision.
- Ergo has 1.1 trillion total parameters (55 billion active per token). Self-hosting is a substantial infrastructure task; open weights do not make compute free.
- Bedrock pricing published at launch is USD $1 per million input tokens and $3 per million output tokens for global cross-region standard inference; check current AWS pricing before enabling.
- Ergo is open-weight under Amazon's custom Amazon Ergo Open-Weights License, not an OSI-approved permissive software license. Review the license and Acceptable Use Policy before redistribution or commercial deployment.

Official references: [Amazon Ergo model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html), [license](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0-license.html), [pricing](https://aws.amazon.com/products/ergo/pricing/).

## Ergo source code integrated into the NIC repository

NIC now also carries an attributed snapshot of the upstream Hugging Face
Transformers Ergo implementation under `vendor/transformers_ergo_v5_25_0/`
(configuration, tokenizer, model implementation, modular source, and package
initializer). Its upstream Apache-2.0 license and exact source tag/commit are
included beside the files. NIC's runtime adapter is `src/nic_ergo_engine.py`;
it uses the supported Transformers API rather than trying to run vendored
internal modules outside their parent library.

For a self-hosted Ergo runtime, install `requirements-ergo.txt` on a separate
compatible GPU host, install a matching PyTorch/CUDA build, and set
`NIC_ENABLE_LOCAL_ERGO=1`. The Hugging Face model ID is configured with
`NIC_ERGO_LOCAL_MODEL_ID=Amazon-FMR/Ergo`; this is deliberately distinct
from the Bedrock profile variable `NIC_ERGO_MODEL_ID`. The model is text-only
and the MXFP4 weights are approximately 626 GB. Do not enable model download
or start inference until the owner has approved the hardware, storage, and
any associated costs. The local engine is not wired into the Cloudflare
Worker runtime, which cannot host the model weights.

Model weights remain external at https://huggingface.co/Amazon-FMR/Ergo and
are licensed separately under Amazon's Amazon Ergo Open-Weights License.
