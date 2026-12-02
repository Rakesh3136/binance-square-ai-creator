import test from "node:test";
import assert from "node:assert/strict";
import { buildConversePayload, isAmazonErgoConfigured, amazonErgoModel, runAmazonErgo } from "../src/amazon-ergo.js";

test("Amazon Ergo provider stays unconfigured without AWS credentials", async () => {
  assert.equal(isAmazonErgoConfigured({}), false);
  await assert.rejects(() => runAmazonErgo([], {}), /amazon_ergo_credentials_not_configured/);
});

test("Amazon Ergo uses the documented global Bedrock inference profile by default", () => {
  assert.equal(amazonErgoModel({}), "global.amazon.ergo-1.0");
});

test("Converse payload separates system instructions and preserves turn order", () => {
  const payload = buildConversePayload([
    { role: "system", content: "Be careful." },
    { role: "user", content: "Hello" },
    { role: "assistant", content: "Hi" },
    { role: "user", content: "Continue" }
  ], 777);
  assert.deepEqual(payload.system, [{ text: "Be careful." }]);
  assert.deepEqual(payload.messages, [
    { role: "user", content: [{ text: "Hello" }] },
    { role: "assistant", content: [{ text: "Hi" }] },
    { role: "user", content: [{ text: "Continue" }] }
  ]);
  assert.equal(payload.inferenceConfig.maxTokens, 777);
});
