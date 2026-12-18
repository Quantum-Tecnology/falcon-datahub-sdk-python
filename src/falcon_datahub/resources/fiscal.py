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

    def service_codes_list(
        self,
        search: str | None = None,
        item: int | None = None,
        page: int | None = None,
    ) -> ApiResponse:
        """Lista a Lista de Serviço Nacional (cTribNac) — NFS-e Padrão Nacional.

        Args:
            search: Termo de busca na descrição ou código (ex.: "software", "08.02").
            item: Item da LC 116 (ex.: 1 = informática).
            page: Número da página (paginação do DataHub).
        """
        query: dict[str, object] = {}
        if search:
            query["search"] = search
        if item is not None:
            query["filter[item]"] = item
        if page is not None:
            query["page"] = page
        return self._get("private/v1/service-codes", query or None)

    def service_code(self, code_id: int) -> ApiResponse:
        return self._get(f"private/v1/service-codes/{code_id}")

    def municipal_service_codes_list(
        self,
        municipio_ibge: str | None = None,
        c_trib_nac: str | None = None,
        search: str | None = None,
        page: int | None = None,
    ) -> ApiResponse:
        """Lista o de-para do Código de Tributação Municipal (cTribMun).

        Args:
            municipio_ibge: Código IBGE de 7 dígitos (ex.: "3501608").
            c_trib_nac: Código nacional de 6 dígitos (ex.: "080201").
            search: Termo de busca (descrição, cTribNac ou cTribMun).
            page: Número da página (paginação do DataHub).
        """
        query: dict[str, object] = {}
        if municipio_ibge:
            query["filter[municipio_ibge]"] = municipio_ibge
        if c_trib_nac:
            query["filter[c_trib_nac]"] = c_trib_nac
        if search:
            query["search"] = search
        if page is not None:
            query["page"] = page
        return self._get("private/v1/municipal-service-codes", query or None)

    def municipal_service_code(self, code_id: int) -> ApiResponse:
        return self._get(f"private/v1/municipal-service-codes/{code_id}")
