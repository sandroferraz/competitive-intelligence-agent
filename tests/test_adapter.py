import pytest

from competitive_intelligence.adapter import LiteLLM
from competitive_intelligence.research import ResearchRequest

request = ResearchRequest(question="Compare")


@pytest.mark.parametrize("balance", [None, 0.001, 16])
def test_unfunded(balance):
    adapter = LiteLLM(key="secret", project_remaining=balance, m1_remaining="0.10")
    assert "secret" not in repr(adapter)
    with pytest.raises(ValueError, match="budget"):
        adapter.compare(request, "fixture", lambda **_: pytest.fail("unfunded"))


def test_adapter():
    from types import SimpleNamespace

    def transport(**kwargs):
        assert kwargs["model"] == "openai/gpt-5.4-mini"
        assert kwargs["num_retries"] == 0 and kwargs["timeout"] == 30
        assert (
            kwargs["max_tokens"] == 2000
            and "fixture" in kwargs["messages"][-1]["content"]
        )
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="comparison"))]
        )

    adapter = LiteLLM(key="secret", project_remaining=15, m1_remaining="0.10")
    assert adapter.compare(request, "fixture", transport) == "comparison"


@pytest.mark.parametrize("kind", ["empty", "exception"])
def test_malformed(kind):
    from types import SimpleNamespace

    def transport(**kwargs):
        if kind == "empty":
            return SimpleNamespace(choices=[])
        raise LookupError("secret")

    adapter = LiteLLM(key="secret", project_remaining=15, m1_remaining="0.10")
    with pytest.raises(RuntimeError, match="^Provider failure$"):
        adapter.compare(request, "fixture", transport)


@pytest.mark.parametrize("balance", [None, "0.001", "0.11"])
def test_m1_balance(balance):
    adapter = LiteLLM(key="secret", project_remaining=15, m1_remaining=balance)
    with pytest.raises(ValueError, match="budget"):
        adapter.compare(request, "fixture", lambda **_: pytest.fail("over budget"))


@pytest.mark.parametrize("evidence", ["é" * 4000, "x" * 7800])
def test_full_message_limit(evidence):
    adapter = LiteLLM(key="secret", project_remaining=15, m1_remaining="0.10")
    with pytest.raises(ValueError, match="input"):
        adapter.compare(request, evidence, lambda **_: pytest.fail("oversized"))


def test_debit_before_timeout():
    from decimal import Decimal

    adapter = LiteLLM(key="secret", project_remaining="0.012", m1_remaining="0.012")
    sent = []

    def timeout(**kwargs):
        sent.extend(kwargs["messages"])
        raise TimeoutError

    with pytest.raises(TimeoutError):
        adapter.compare(request, "é", timeout)
    expected = (
        Decimal("0.012")
        - Decimal("0.009")
        - Decimal("0.00000075")
        * (128 + sum(len(v.encode()) for msg in sent for v in msg.values()))
    )
    assert adapter.project_remaining == adapter.m1_remaining == expected
    with pytest.raises(ValueError, match="budget"):
        adapter.compare(request, "é", lambda **_: pytest.fail("spent"))
