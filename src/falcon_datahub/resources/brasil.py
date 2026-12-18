"""Dados gerais do Brasil: DDD, bancos, feriados."""
from __future__ import annotations

from ..response import ApiResponse
from .base import Resource


class BrasilResource(Resource):
    def ddd(self, ddd: str) -> ApiResponse:
        return self._get(f"private/v1/brasil/ddd/{self._digits(ddd)}")

    def banks(self) -> ApiResponse:
        return self._get("private/v1/brasil/banks")

    def bank(self, code: str) -> ApiResponse:
        return self._get(f"private/v1/brasil/banks/{code}")

    def holidays(self, year: int) -> ApiResponse:
        return self._get(f"private/v1/brasil/holidays/{year}")
