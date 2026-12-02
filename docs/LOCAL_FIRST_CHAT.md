# NIC local-first chat (Ollama)

NIC can run its chat model locally through Ollama's OpenAI-compatible
`/v1/chat/completions` endpoint. This path is opt-in and does not call
OpenAI, Anthropic, NVIDIA, Bedrock, or another hosted inference provider.

## Setup on the machine running the NIC chat service

1. Install Ollama from https://ollama.com and start its local service.
2. Pull a model that fits the machine, for example:

   ```sh
   ollama pull qwen3:8b
   ```

   This model download can be several GB. Smaller models may be selected if
   memory is constrained; output quality and tool calling vary by model.
3. Configure the NIC chat service:

   ```sh
   NIC_CHAT_PROVIDER=ollama
   NIC_CHAT_MODEL=qwen3:8b
   NIC_OLLAMA_BASE_URL=http://127.0.0.1:11434/v1
   NIC_OLLAMA_TIMEOUT=180
   ```

4. Restart the NIC chat service and test a normal chat request plus a read-only
   tool call. Keep Ollama bound to loopback unless a separately secured private
   network deployment is deliberately configured.

## Safety and fallback behavior

- The local provider is selected only when `NIC_CHAT_PROVIDER=ollama`.
- If Ollama is unavailable, NIC returns a clear local-provider error. It does
  **not** fall back to a hosted or paid provider.
- If the variable is unset, existing OpenAI Responses API behavior is unchanged.
- Specialist calls share the same local adapter and model.
- Existing tool allowlists, tool-call limits, publication gates, and owner
  controls are unchanged.
- Local inference still needs suitable RAM/VRAM, storage, and electricity.
  "Open source" does not make model inference compute-free.
- This change does not download model weights, install Ollama, provision a
  server, or deploy NIC. Model weights remain on the owner's chosen host.
