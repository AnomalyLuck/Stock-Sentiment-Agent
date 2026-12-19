import asyncio
import importlib

import httpx
import pytest

from stock_digest.social import config, social, x_source
from stock_digest.social.security import redact_credentials
from stock_digest.social.social_types import SourceError


@pytest.fixture
def select_provider(monkeypatch, tmp_path):
    with monkeypatch.context() as m:
        m.chdir(tmp_path)
        m.setenv("X_API_KEY", "legacy-key")
        m.setenv("X_API_BASE", "https://old.example")
        m.setenv("X_API_PROVIDER", "blipbird")
        m.delenv("X_DAILY_TWEET_BUDGET", raising=False)
        m.delenv("BLIPBIRD_API_KEY", raising=False)
        m.setattr(x_source, "_disabled_reason", None)
        m.setattr(x_source, "_tweets_used", 0)
        m.setattr(x_source, "_budget_day", None)
        yield m
    importlib.reload(config)


def test_provider_owns_key_host_and_budget(select_provider):
    importlib.reload(config)
    assert not x_source.XSource().enabled
    select_provider.setenv("BLIPBIRD_API_KEY", "separate-key")
    importlib.reload(config)
    assert x_source.XSource().enabled
    assert "separate-key" not in redact_credentials("key separate-key")
    assert "Blipbird" in social.source_limits("x", 1)[0]
    assert x_source.budget_remaining() == 1500

    def respond(req):
        assert req.url.host == "api.blipbird.com"
        assert req.url.path == "/twitter/tweet/advanced_search"
        assert req.headers["X-API-Key"] == "separate-key"
        assert req.url.params["queryType"] == "Top"
        if req.url.params.get("cursor"):
            return httpx.Response(402)
        return httpx.Response(200, json={"tweets": [{"id": "1"}, {"id": "1"}]})

    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            transport = x_source.TwitterApiTransport(client)
            await transport.search("example", "Top")
            assert x_source.budget_remaining() == 1498
            with pytest.raises(SourceError, match="no credit"):
                await transport.search("example", "Top", "next")
            assert x_source.budget_remaining() == 1498

    asyncio.run(run())


def test_custom_budget_and_legacy_route(select_provider):
    select_provider.setenv("X_DAILY_TWEET_BUDGET", "25")
    select_provider.setenv("X_API_PROVIDER", "twitterapi")
    select_provider.setenv("BLIPBIRD_API_KEY", "other")
    importlib.reload(config)
    assert config.X_DAILY_TWEET_BUDGET == 25
    assert config.X_API_KEY == "legacy-key"
    assert config.X_API_BASE == "https://old.example"
