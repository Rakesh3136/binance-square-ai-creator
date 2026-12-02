import json
import unittest
from unittest.mock import patch
from types import SimpleNamespace

from src.nic_local_ollama import OllamaResponses


class FakeHTTPResponse:
    def __init__(self, payload):
        self.payload = payload
    def __enter__(self):
        return self
    def __exit__(self, *args):
        return False
    def read(self):
        return json.dumps(self.payload).encode()


class OllamaResponsesTests(unittest.TestCase):
    @patch("src.nic_local_ollama.urllib.request.urlopen")
    def test_sends_local_chat_and_maps_plain_text(self, urlopen):
        urlopen.return_value = FakeHTTPResponse({"choices": [{"message": {"content": "Local NIC reply"}}]})
        adapter = OllamaResponses(base_url="http://localhost:11434/v1")
        response = adapter.create(
            model="qwen3:8b", instructions="Be safe",
            input=[{"role": "user", "content": "Hello"}], max_output_tokens=500,
        )
        self.assertEqual(response.output_text, "Local NIC reply")
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://localhost:11434/v1/chat/completions")
        payload = json.loads(request.data)
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertEqual(payload["messages"][1]["content"], "Hello")

    @patch("src.nic_local_ollama.urllib.request.urlopen")
    def test_maps_tool_calls_and_keeps_local_session(self, urlopen):
        urlopen.side_effect = [
            FakeHTTPResponse({"choices": [{"message": {"content": "", "tool_calls": [{
                "id": "call_1", "type": "function",
                "function": {"name": "get_nic_skill", "arguments": '{"name":"research"}'},
            }]}}]}),
            FakeHTTPResponse({"choices": [{"message": {"content": "Done"}}]}),
        ]
        adapter = OllamaResponses()
        first = adapter.create(
            model="qwen3:8b", instructions="system",
            input=[{"role": "user", "content": "Research"}],
            tools=[{"type": "function", "name": "get_nic_skill", "parameters": {"type": "object"}}],
        )
        self.assertEqual(first.output[0].name, "get_nic_skill")
        second = adapter.create(
            model="qwen3:8b", instructions="system",
            previous_response_id=first.id,
            input=[{"type": "function_call_output", "call_id": "call_1", "output": '{"ok":true}'}],
        )
        self.assertEqual(second.output_text, "Done")
        second_payload = json.loads(urlopen.call_args_list[1].args[0].data)
        self.assertEqual(second_payload["messages"][-1]["role"], "tool")

    def test_unknown_previous_response_is_rejected(self):
        adapter = OllamaResponses()
        with self.assertRaisesRegex(RuntimeError, "conversation_state_missing"):
            adapter.create(previous_response_id="missing", input=[])

    def test_remote_endpoint_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "must_be_local_loopback"):
            OllamaResponses(base_url="https://example.com/v1")

    def test_loopback_endpoint_is_accepted(self):
        self.assertEqual(
            OllamaResponses(base_url="http://127.0.0.1:11434/v1").base_url,
            "http://127.0.0.1:11434/v1",
        )


if __name__ == "__main__":
    unittest.main()
