import json

import httpx
import pytest

from biziq import BizIQClient, BizIQError, BizIQHTTPError
from biziq.cli import main

OGRN = "1027700132195"


@pytest.mark.parametrize(
    ("name", "args", "kwargs", "method", "path", "payload"),
    [
        ("find_by_id", (OGRN,), {}, "POST", "/findById/party", {"query": OGRN, "count": 1}),
        (
            "suggest",
            ("Сбербанк",),
            {"count": 2},
            "POST",
            "/suggest/party",
            {"query": "Сбербанк", "count": 2},
        ),
        ("risk", (OGRN,), {}, "GET", "/v1/risk/party", {"query": OGRN}),
        ("finances", (OGRN,), {}, "GET", "/v1/finances/party", {"query": OGRN}),
        (
            "enforcements",
            (OGRN,),
            {"state": "completed", "limit": 3},
            "GET",
            "/v1/enforcements/party",
            {"query": OGRN, "state": "completed", "limit": "3"},
        ),
        (
            "history",
            (OGRN,),
            {"from_date": "2026-01-01", "to_date": "2026-02-01"},
            "POST",
            "/history/party",
            {"query": OGRN, "count": 100, "from": "2026-01-01", "to": "2026-02-01"},
        ),
        ("software", (OGRN,), {}, "GET", "/v1/software/party", {"query": OGRN}),
        ("limits", (), {}, "GET", "/v1/limits", {}),
    ],
)
def test_request_shape(name, args, kwargs, method, path, payload):
    def handle(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "biziq.ru"
        assert request.url.scheme == "https"
        assert request.method == method
        assert request.url.path == path
        sent = dict(request.url.params) if method == "GET" else json.loads(request.content)
        assert sent == payload
        return httpx.Response(200, json={"source": "example", "results": []})

    with BizIQClient(transport=httpx.MockTransport(handle)) as client:
        result = getattr(client, name)(*args, **kwargs)
    assert result == {"source": "example", "results": []}


def test_explicit_and_environment_keys(monkeypatch):
    monkeypatch.setenv("BIZIQ_API_KEY", "example-env-key")

    def authorization(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"auth": request.headers.get("Authorization")})

    transport = httpx.MockTransport(authorization)
    for key, expected in (
        (None, "Bearer example-env-key"),
        ("example-user-key", "Bearer example-user-key"),
        ("", None),
    ):
        with BizIQClient(key, transport=transport) as client:
            assert client.limits()["auth"] == expected


def test_rate_limit_preserves_retry_after():
    def rate_limited(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, headers={"Retry-After": "60"})

    with BizIQClient(transport=httpx.MockTransport(rate_limited)) as client:
        with pytest.raises(BizIQHTTPError, match="rate limit") as caught:
            client.find_by_id(OGRN)
    assert caught.value.status_code == 429
    assert caught.value.retry_after == "60"


@pytest.mark.parametrize("body", [b"<html>down</html>", b"null", b"[]"])
def test_invalid_response(body):
    with BizIQClient(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, content=body))
    ) as client:
        with pytest.raises(BizIQError, match="JSON"):
            client.limits()


def test_cli_returns_json(monkeypatch, capsys):
    def fake_lookup(self, query, *, count):
        return {"query": query, "count": count, "name": "Сбербанк"}

    monkeypatch.setattr(BizIQClient, "find_by_id", fake_lookup)
    assert main(["lookup", OGRN, "--count", "2"]) == 0
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {"query": OGRN, "count": 2, "name": "Сбербанк"}
    assert captured.err == ""


def test_cli_reports_failure_to_stderr(monkeypatch, capsys):
    def unavailable(self):
        raise BizIQHTTPError(503)

    monkeypatch.setattr(BizIQClient, "limits", unavailable)
    assert main(["limits"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "503" in captured.err
