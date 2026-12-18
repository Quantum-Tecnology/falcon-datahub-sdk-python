"""Cliente HTTP mínimo (urllib, sem dependências) e tradução de erro.

Por que não `requests`: o SDK fica zero-deps, instala leve e não conflita com
a versão de `requests`/`urllib3` do projeto que o usa.

Cloudflare: o WAF do DataHub (regra BIC) barra o User-Agent padrão do
`urllib` como bot, devolvendo 403 com `error code: 1010`. Mandamos um
User-Agent de navegador para passar — foi o que destravou a integração.
"""
from __future__ import annotations

import gzip
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .exceptions import (
    AuthError,
    ForbiddenError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    TimeoutError_,
    ValidationError,
)
from .response import ApiResponse

_DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "falcon-datahub-sdk-python"
)


class HttpClient:
    def __init__(self, base_url: str, timeout: float = 15.0, user_agent: str | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.user_agent = user_agent or _DEFAULT_UA

    def request(
        self,
        method: str,
        path: str,
        token: str,
        query: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
    ) -> ApiResponse:
        url = f"{self.base_url}/{path.lstrip('/')}"
        if query:
            clean = {k: v for k, v in query.items() if v is not None}
            if clean:
                url = f"{url}?{urllib.parse.urlencode(clean)}"

        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            # Cloudflare 1010: User-Agent de navegador passa pelo WAF.
            "User-Agent": self.user_agent,
        }

        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"

        req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:  # noqa: S310
                raw = self._read(resp)
                status = resp.status
                resp_headers = resp.headers
        except urllib.error.HTTPError as exc:
            # Lê SEMPRE o corpo do erro: a API traz a mensagem/motivo no JSON.
            raw = self._read(exc)
            status = exc.code
            resp_headers = exc.headers
        except TimeoutError:
            raise TimeoutError_(f"Tempo esgotado após {self.timeout}s", None, None) from None
        except urllib.error.URLError as exc:
            raise ServerError(f"Falha de conexão: {exc.reason}", None, None) from None

        parsed = self._parse(raw)
        api = ApiResponse.from_body(parsed, status)

        if 200 <= status < 300:
            return api

        return self._raise_for_status(
            status,
            parsed if isinstance(parsed, dict) else {},
            api,
            resp_headers,
        )

    @staticmethod
    def _read(resp: Any) -> bytes:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip":
            try:
                raw = gzip.decompress(raw)
            except OSError:
                pass
        return raw

    @staticmethod
    def _parse(raw: bytes) -> Any:
        if not raw:
            return {}
        try:
            return json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return {}

    @staticmethod
    def _raise_for_status(
        status: int,
        body: dict[str, Any],
        api: ApiResponse,
        headers: Any = None,
    ) -> ApiResponse:
        msg = api.message
        if status == 401:
            raise AuthError(msg, status, api)
        if status == 403:
            raise ForbiddenError(msg, body.get("ability"), status, api)
        if status == 404:
            raise NotFoundError(msg, status, api)
        if status == 422:
            raise ValidationError(msg, api.errors, status, api)
        if status == 402:
            err = body.get("error") or {}
            reason = body.get("code") or err.get("type")
            resets_at = (body.get("data") or {}).get("resets_at")
            raise QuotaExceededError(
                str(err.get("message") or msg), reason, resets_at, status, api
            )
        if status == 429:
            retry = body.get("retry_after")
            if retry is None and headers is not None:
                retry = headers.get("Retry-After") or headers.get("retry-after")
            try:
                retry_int = int(retry) if retry is not None else None
            except (TypeError, ValueError):
                retry_int = None
            raise RateLimitError(msg, retry_int, status, api)
        if status >= 500:
            raise ServerError(msg, status, api)
        return api
