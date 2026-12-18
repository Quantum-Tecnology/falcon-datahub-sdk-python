"""Conta: consumo/cota do plano."""
from __future__ import annotations

from ..response import ApiResponse
from .base import Resource


class UsageResource(Resource):
    def show(self) -> ApiResponse:
        """Consumo atual e limites do plano (a mesma cota da API HTTP)."""
        return self._get("private/v1/usage")
