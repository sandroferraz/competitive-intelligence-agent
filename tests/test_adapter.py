import pytest

from competitive_intelligence.adapter import LiteLLM
from competitive_intelligence.research import ResearchRequest

request = ResearchRequest(question="Compare")


@pytest.mark.parametrize("balance", [None, 0.01, 16])
def test_unfunded(balance):
    adapter = LiteLLM(
        model="openai/example",
        key="secret",
        balance=balance,
        max_usd=0.1,
        estimated_max_usd=0.09,
        max_tokens=50,
        timeout=1,
    )
    assert "secret" not in repr(adapter)
    with pytest.raises(ValueError, match="budget"):
        adapter.compare(request, "fixture", lambda **_: pytest.fail("unfunded"))


def test_adapter(monkeypatch):
    from types import SimpleNamespace

    def transport(**kwargs):
        assert kwargs["num_retries"] == 0 and kwargs["timeout"] == 1
        assert (
            kwargs["max_tokens"] == 50
            and "fixture" in kwargs["messages"][-1]["content"]
        )
        return SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="comparison"))]
        )

    adapter = LiteLLM(
        model="openai/example",
        key="secret",
        balance=1,
        max_usd=0.1,
        estimated_max_usd=0.09,
        max_tokens=50,
        timeout=1,
    )
    assert adapter.compare(request, "fixture", transport) == "comparison"


@pytest.mark.parametrize("estimate", [None, 0.2])
def test_estimate(estimate):
    adapter = LiteLLM(
        model="openai/example",
        key="secret",
        balance=1,
        max_usd=0.1,
        max_tokens=50,
        timeout=1,
        estimated_max_usd=estimate,
    )
    with pytest.raises(ValueError, match="budget"):
        adapter.compare(request, "fixture", lambda **_: pytest.fail("over budget"))


@pytest.mark.parametrize("kind", ["empty", "exception"])
def test_malformed(kind):
    from types import SimpleNamespace

    def transport(**kwargs):
        if kind == "empty":
            return SimpleNamespace(choices=[])
        raise LookupError("secret")

    adapter = LiteLLM(
        model="openai/example",
        key="secret",
        balance=1,
        max_usd=0.1,
        max_tokens=50,
        timeout=1,
        estimated_max_usd=0.01,
    )
    with pytest.raises(RuntimeError, match="^Provider failure$"):
        adapter.compare(request, "fixture", transport)
