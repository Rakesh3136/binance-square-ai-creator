import pytest

from src import nic_ergo_engine as ergo


def test_local_ergo_is_disabled_by_default(monkeypatch):
    monkeypatch.delenv("NIC_ENABLE_LOCAL_ERGO", raising=False)
    with pytest.raises(RuntimeError, match="local_ergo_disabled"):
        ergo.load_ergo()


def test_ergo_loader_uses_upstream_transformers_interface(monkeypatch):
    monkeypatch.setenv("NIC_ENABLE_LOCAL_ERGO", "1")
    ergo.reset_loaded_model_for_tests()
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

    tokenizer, model = ergo.load_ergo(tokenizer_cls=FakeTokenizer, model_cls=FakeModel)
    assert tokenizer is not None and model is not None
    assert calls["tokenizer"][0] == "Amazon-FMR/Ergo"
    assert calls["model"][1]["device_map"] == "auto"
    ergo.reset_loaded_model_for_tests()


def test_generation_rejects_invalid_roles_before_model_load():
    with pytest.raises(ValueError, match="ergo_message_invalid"):
        ergo.generate_reply([{"role": "tool", "content": "no"}])
