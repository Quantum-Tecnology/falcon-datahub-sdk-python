"""Localidades: estados e cidades (com código IBGE)."""
from __future__ import annotations

from ..response import ApiResponse
from .base import Resource


class StateResource(Resource):
    def list(self) -> ApiResponse:
        return self._get("private/v1/states")

    def show(self, state_id: int) -> ApiResponse:
        return self._get(f"private/v1/states/{state_id}")


class CityResource(Resource):
    def list(self, state_id: int | None = None) -> ApiResponse:
        query = {"state_id": state_id} if state_id is not None else None
        return self._get("private/v1/cities", query)

    def show(self, city_id: int) -> ApiResponse:
        return self._get(f"private/v1/cities/{city_id}")
