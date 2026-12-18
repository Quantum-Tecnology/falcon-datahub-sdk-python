"""Mapeamento de status HTTP para exceções, exercitando o HttpClient real."""
import io
import json
import urllib.error

import pytest

from falcon_datahub.http import HttpClient
from falcon_datahub import (
    AuthError,
    ForbiddenError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ValidationError,
)


def _http_error(status, body, headers=None):
    payload = json.dumps(body).encode("utf-8")
    return urllib.error.HTTPError(
        url="http://x", code=status, msg="err", hdrs=headers or {}, fp=io.BytesIO(payload)
    )


def run(monkeypatch, status, body, headers=None):
    client = HttpClient("http://base")

    def fake_urlopen(req, timeout=None):
        raise _http_error(status, body, headers)

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    return client


def test_401(monkeypatch):
    c = run(monkeypatch, 401, {"message": "sem token"})
    with pytest.raises(AuthError):
        c.request("GET", "x", "t")


def test_403_com_ability(monkeypatch):
    c = run(monkeypatch, 403, {"message": "sem permissão", "ability": "data:read"})
    with pytest.raises(ForbiddenError) as e:
        c.request("GET", "x", "t")
    assert e.value.ability == "data:read"


def test_404(monkeypatch):
    c = run(monkeypatch, 404, {"message": "não achou"})
    with pytest.raises(NotFoundError):
        c.request("GET", "x", "t")


def test_422_com_errors(monkeypatch):
    c = run(monkeypatch, 422, {"message": "inválido", "errors": {"placa": ["obrigatório"]}})
    with pytest.raises(ValidationError) as e:
        c.request("GET", "x", "t")
    assert "placa" in e.value.errors


def test_402_cota_de_placa(monkeypatch):
    body = {
        "message": "cota diária esgotada",
        "code": "vehicle_daily_quota_exceeded",
        "data": {"resets_at": "2026-12-18T00:00:00Z"},
    }
    c = run(monkeypatch, 402, body)
    with pytest.raises(QuotaExceededError) as e:
        c.request("GET", "x", "t")
    assert e.value.is_vehicle_daily_quota is True
    assert e.value.resets_at == "2026-12-18T00:00:00Z"


def test_429_rate_limit(monkeypatch):
    c = run(monkeypatch, 429, {"message": "devagar", "retry_after": 30})
    with pytest.raises(RateLimitError) as e:
        c.request("GET", "x", "t")
    assert e.value.retry_after == 30


def test_429_retry_after_pelo_header(monkeypatch):
    c = run(monkeypatch, 429, {"message": "devagar"}, headers={"Retry-After": "45"})
    with pytest.raises(RateLimitError) as e:
        c.request("GET", "x", "t")
    assert e.value.retry_after == 45


def test_400_retorna_api_response(monkeypatch):
    c = run(monkeypatch, 400, {"success": False, "message": "requisição inválida"})
    resp = c.request("GET", "x", "t")
    assert resp.success is False
    assert resp.status_code == 400
