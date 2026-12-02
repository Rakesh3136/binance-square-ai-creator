const DEFAULT_REGION = "us-east-1";
const DEFAULT_MODEL_ID = "global.amazon.ergo-1.0";

const encoder = new TextEncoder();
const hex = bytes => Array.from(new Uint8Array(bytes), b => b.toString(16).padStart(2, "0")).join("");
const sha256 = async value => hex(await crypto.subtle.digest("SHA-256", encoder.encode(value)));
async function hmac(key, value) {
  const imported = await crypto.subtle.importKey("raw", key, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return new Uint8Array(await crypto.subtle.sign("HMAC", imported, encoder.encode(value)));
}
function toAmzDate(date = new Date()) {
  return date.toISOString().replace(/[:-]|\.\d{3}/g, "");
}
function buildConversePayload(messages, maxTokens = 1200) {
  const system = messages.filter(m => m.role === "system").map(m => ({ text: String(m.content || "") }));
  const turns = messages.filter(m => m.role === "user" || m.role === "assistant").map(m => ({
    role: m.role,
    content: [{ text: String(m.content || "") }]
  }));
  return { ...(system.length ? { system } : {}), messages: turns, inferenceConfig: { maxTokens } };
}
export function isAmazonErgoConfigured(env) {
  return Boolean(env.AWS_ACCESS_KEY_ID && env.AWS_SECRET_ACCESS_KEY);
}
export function amazonErgoModel(env) {
  return env.NIC_ERGO_MODEL_ID || DEFAULT_MODEL_ID;
}
export async function runAmazonErgo(messages, env) {
  if (!isAmazonErgoConfigured(env)) throw new Error("amazon_ergo_credentials_not_configured");
  const region = env.NIC_ERGO_REGION || DEFAULT_REGION;
  if (!/^[a-z0-9-]+$/.test(region)) throw new Error("amazon_ergo_region_invalid");
  const modelId = amazonErgoModel(env);
  if (!/^[A-Za-z0-9._:-]+$/.test(modelId)) throw new Error("amazon_ergo_model_id_invalid");

  const host = `bedrock-runtime.${region}.amazonaws.com`;
  const path = `/model/${encodeURIComponent(modelId)}/converse`;
  const url = `https://${host}${path}`;
  const body = JSON.stringify(buildConversePayload(messages, 1200));
  const payloadHash = await sha256(body);
  const amzDate = toAmzDate();
  const dateStamp = amzDate.slice(0, 8);
  const headers = {
    "content-type": "application/json",
    "x-amz-content-sha256": payloadHash,
    "x-amz-date": amzDate
  };
  if (env.AWS_SESSION_TOKEN) headers["x-amz-security-token"] = env.AWS_SESSION_TOKEN;

  const signingHeaders = { ...headers, host };
  const canonicalHeaderNames = Object.keys(signingHeaders).sort();
  const canonicalHeaders = canonicalHeaderNames.map(name => `${name}:${signingHeaders[name].trim()}\n`).join("");
  const signedHeaders = canonicalHeaderNames.join(";");
  const canonicalRequest = [ "POST", path, "", canonicalHeaders, signedHeaders, payloadHash ].join("\n");
  const scope = `${dateStamp}/${region}/bedrock/aws4_request`;
  const stringToSign = [ "AWS4-HMAC-SHA256", amzDate, scope, await sha256(canonicalRequest) ].join("\n");

  const dateKey = await hmac(encoder.encode(`AWS4${env.AWS_SECRET_ACCESS_KEY}`), dateStamp);
  const regionKey = await hmac(dateKey, region);
  const serviceKey = await hmac(regionKey, "bedrock");
  const signingKey = await hmac(serviceKey, "aws4_request");
  const signature = hex(await hmac(signingKey, stringToSign));
  headers.authorization = `AWS4-HMAC-SHA256 Credential=${env.AWS_ACCESS_KEY_ID}/${scope}, SignedHeaders=${signedHeaders}, Signature=${signature}`;

  let response;
  try {
    response = await fetch(url, { method: "POST", headers, body, signal: AbortSignal.timeout(60000) });
  } catch {
    throw new Error("amazon_ergo_endpoint_unreachable");
  }
  const result = await response.json().catch(() => null);
  if (!response.ok) {
    const code = result?.__type || result?.code || `http_${response.status}`;
    throw new Error(`amazon_ergo_request_failed:${String(code).slice(0, 120)}`);
  }
  const parts = result?.output?.message?.content;
  const reply = Array.isArray(parts) ? parts.filter(part => typeof part?.text === "string").map(part => part.text).join("\n") : "";
  if (!reply.trim()) throw new Error("amazon_ergo_returned_no_text");
  return { reply: reply.trim(), model: modelId, provider: "amazon_bedrock_ergo" };
}
export { buildConversePayload };
