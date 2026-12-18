"""Códigos fiscais: CFOP, CST/CSOSN e códigos de serviço (NFS-e)."""
from __future__ import annotations

from ..response import ApiResponse
from .base import Resource


class FiscalResource(Resource):
    def cfop_list(self, filter_: str | None = None) -> ApiResponse:
        query = {"filter": filter_} if filter_ else None
        return self._get("private/v1/fiscal/cfop", query)

    def cfop(self, code: str) -> ApiResponse:
        return self._get(f"private/v1/fiscal/cfop/{code}")

    def cst_list(self, type_: str) -> ApiResponse:
        """type_: o imposto (ex.: icms, ipi, pis, cofins)."""
        return self._get(f"private/v1/fiscal/cst/{type_}")

    def cst(self, type_: str, code: str) -> ApiResponse:
        return self._get(f"private/v1/fiscal/cst/{type_}/{code}")

    def service_codes_list(self, **query: object) -> ApiResponse:
        """Códigos de serviço da NFS-e nacional. Aceita filtros via query."""
        return self._get("private/v1/service-codes", dict(query) or None)

    def service_code(self, code_id: int) -> ApiResponse:
        return self._get(f"private/v1/service-codes/{code_id}")

    def municipal_service_codes_list(self, **query: object) -> ApiResponse:
        return self._get("private/v1/municipal-service-codes", dict(query) or None)

    def municipal_service_code(self, code_id: int) -> ApiResponse:
        return self._get(f"private/v1/municipal-service-codes/{code_id}")
