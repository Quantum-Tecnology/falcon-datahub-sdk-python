"""Base dos recursos: encapsula verbos HTTP e normalização de documento."""
from __future__ import annotations

import re
from typing import Any

from ..config import FalconConfig
from ..http import HttpClient
from ..response import ApiResponse

_NON_ALNUM = re.compile(r"[^A-Za-z0-9]")
_NON_DIGIT = re.compile(r"\D")


class Resource:
    def __init__(self, http: HttpClient, config: FalconConfig) -> None:
        self._http = http
        self._config = config

    def _get(self, path: str, query: dict[str, Any] | None = None) -> ApiResponse:
        return self._http.request("GET", path, self._config.token, query=query)

    def _post(self, path: str, body: dict[str, Any] | None = None) -> ApiResponse:
        return self._http.request("POST", path, self._config.token, body=body)

    @staticmethod
    def _digits(value: str) -> str:
        """Só dígitos — para CPF, CEP, NCM, CNAE."""
        return _NON_DIGIT.sub("", value)

    @staticmethod
    def _document(value: str) -> str:
        """Maiúsculas e só [A-Z0-9] — para CNPJ (pode ter letras desde 2026) e
        placa."""
        return _NON_ALNUM.sub("", value).upper()
