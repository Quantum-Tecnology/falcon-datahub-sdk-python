"""Resposta normalizada da API do DataHub.

A API responde `{success, message, data, errors, pagination}`. Esta classe
unifica isso num objeto estável, independentemente de o corpo trazer `data`
aninhado, `pagination` ao lado, ou campos de paginação na raiz.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

_PAGE_KEYS = ("current_page", "last_page", "per_page", "total", "from", "to")


@dataclass
class ApiResponse:
    success: bool
    status_code: int
    message: str
    data: Any = field(default_factory=dict)
    errors: dict[str, Any] = field(default_factory=dict)
    meta: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_body(cls, body: Any, status_code: int) -> "ApiResponse":
        if not isinstance(body, dict):
            # Corpo que não é objeto JSON (lista crua, texto): embrulha em data.
            return cls(
                success=200 <= status_code < 300,
                status_code=status_code,
                message="OK" if 200 <= status_code < 300 else "Error",
                data=body,
            )

        success = bool(body.get("success", 200 <= status_code < 300))
        message = body.get("message") or ("OK" if success else "Error")
        data = body.get("data", body)
        errors = body.get("errors") or {}
        if not isinstance(errors, dict):
            errors = {"_": errors}

        meta: dict[str, Any] = {}
        for key in _PAGE_KEYS:
            if key in body:
                meta[key] = body[key]

        # Bloco `pagination` irmão de `data` — o formato real do DataHub.
        pagination = body.get("pagination")
        if isinstance(pagination, dict):
            for key in _PAGE_KEYS:
                if key in pagination:
                    meta[key] = pagination[key]

        # Paginação dentro de `data` (formato Laravel paginate).
        if isinstance(data, dict) and "current_page" in data:
            for key in _PAGE_KEYS:
                if key in data:
                    meta[key] = data[key]
            if "data" in data:
                data = data["data"]

        return cls(
            success=success,
            status_code=status_code,
            message=str(message),
            data=data,
            errors=errors,
            meta=meta,
        )

    def __getitem__(self, key: str) -> Any:
        """Açúcar: resp["marca"] quando data é um dict."""
        if isinstance(self.data, dict):
            return self.data[key]
        raise TypeError("data não é um objeto; use resp.data")

    def get(self, key: str, default: Any = None) -> Any:
        if isinstance(self.data, dict):
            return self.data.get(key, default)
        return default
