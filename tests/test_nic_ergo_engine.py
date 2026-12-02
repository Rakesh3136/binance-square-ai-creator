import os
import unittest
from unittest.mock import patch

from src import nic_ergo_engine as ergo


class ErgoEngineTests(unittest.TestCase):
    def tearDown(self):
        ergo.reset_loaded_model_for_tests()

    def test_local_ergo_is_disabled_by_default(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "local_ergo_disabled"):
                ergo.load_ergo()

    def test_ergo_loader_uses_upstream_transformers_interface(self):
        calls = {}

        class FakeTokenizer:
            @classmethod
            def from_pretrained(cls, model_id, **kwargs):
                calls["tokenizer"] = (model_id, kwargs)
                return object()

        class FakeModel:
            @classmethod
            def from_pretrained(cls, model_id, **kwargs):
                calls["model"] = (model_id, kwargs)
                return object()

        with patch.dict(os.environ, {"NIC_ENABLE_LOCAL_ERGO": "1"}, clear=True):
            tokenizer, model = ergo.load_ergo(tokenizer_cls=FakeTokenizer, model_cls=FakeModel)
        self.assertIsNotNone(tokenizer)
        self.assertIsNotNone(model)
        self.assertEqual(calls["tokenizer"][0], "Amazon-FMR/Ergo")
        self.assertEqual(calls["model"][1]["device_map"], "auto")

    def test_generation_rejects_invalid_roles_before_model_load(self):
        with self.assertRaisesRegex(ValueError, "ergo_message_invalid"):
            ergo.generate_reply([{"role": "tool", "content": "no"}])


if __name__ == "__main__":
    unittest.main()
