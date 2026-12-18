"""Tabela FIPE: marcas, modelos, anos e preço."""
from __future__ import annotations

from ..response import ApiResponse
from .base import Resource


class FipeResource(Resource):
    def brands(self, vehicle_type: str) -> ApiResponse:
        """vehicle_type: cars | motorcycles | trucks (conforme a API)."""
        return self._get(f"private/v1/fipe/{vehicle_type}/brands")

    def models(self, vehicle_type: str, brand_code: str) -> ApiResponse:
        return self._get(f"private/v1/fipe/{vehicle_type}/brands/{brand_code}/models")

    def years(self, vehicle_type: str, brand_code: str, model_code: str) -> ApiResponse:
        return self._get(
            f"private/v1/fipe/{vehicle_type}/brands/{brand_code}/models/{model_code}/years"
        )

    def price(
        self, vehicle_type: str, brand_code: str, model_code: str, year_code: str
    ) -> ApiResponse:
        return self._get(
            f"private/v1/fipe/{vehicle_type}/brands/{brand_code}"
            f"/models/{model_code}/years/{year_code}"
        )
