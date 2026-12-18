"""Hierarquia de erros do SDK, espelhando o SDK PHP.

Cada status HTTP de erro vira uma exceção específica, para o código que integra
tratar o caso certo (cota vs rate limit vs permissão) sem olhar o status na mão.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from .response import ApiResponse


class FalconError(Exception):
    """Base de todos os erros do SDK."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        response: "ApiResponse | None" = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response = response


class AuthError(FalconError):
    """401 — token ausente, inválido ou expirado."""


class ForbiddenError(FalconError):
    """403 — a chave `fdx_` não tem a permissão (ability) desta rota."""

    def __init__(
        self,
        message: str,
        ability: str | None = None,
        status_code: int | None = None,
        response: "ApiResponse | None" = None,
    ) -> None:
        super().__init__(message, status_code, response)
        self.ability = ability


class NotFoundError(FalconError):
    """404 — recurso não encontrado."""


class ValidationError(FalconError):
    """422 — parâmetros inválidos. `errors` traz os campos."""

    def __init__(
        self,
        message: str,
        errors: dict[str, Any] | None = None,
        status_code: int | None = None,
        response: "ApiResponse | None" = None,
    ) -> None:
        super().__init__(message, status_code, response)
        self.errors = errors or {}


class QuotaExceededError(FalconError):
    """402 — uma cota do plano acabou (placas novas do dia, tokens de IA...).

    Para placa: `is_vehicle_daily_quota` indica a cota DIÁRIA de placas novas —
    placas que já estão na base seguem respondendo, então vá para a próxima em
    vez de parar. `resets_at` diz quando renova.
    """

    VEHICLE_DAILY_QUOTA = "vehicle_daily_quota_exceeded"
    AI_QUOTA = "insufficient_quota"

    def __init__(
        self,
        message: str,
        reason: str | None = None,
        resets_at: str | None = None,
        status_code: int | None = None,
        response: "ApiResponse | None" = None,
    ) -> None:
        super().__init__(message, status_code, response)
        self.reason = reason
        self.resets_at = resets_at

    @property
    def is_vehicle_daily_quota(self) -> bool:
        return self.reason == self.VEHICLE_DAILY_QUOTA


class RateLimitError(FalconError):
    """429 — limite de requisições por hora. `retry_after` em segundos."""

    def __init__(
        self,
        message: str,
        retry_after: int | None = None,
        status_code: int | None = None,
        response: "ApiResponse | None" = None,
    ) -> None:
        super().__init__(message, status_code, response)
        self.retry_after = retry_after


class ServerError(FalconError):
    """5xx — erro do lado do servidor."""


class TimeoutError_(FalconError):
    """A requisição estourou o timeout configurado."""


# Alias amigável sem sombrear o builtin em imports `from ... import *`.
TimeoutError = TimeoutError_
