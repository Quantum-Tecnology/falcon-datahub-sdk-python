"""Validação e geração de documentos: CPF, CNPJ, chave Pix."""
from __future__ import annotations

from ..response import ApiResponse
from .base import Resource


class ValidateResource(Resource):
    def cpf(self, cpf: str) -> ApiResponse:
        return self._get(f"private/v1/validate/cpf/{self._digits(cpf)}")

    def cnpj(self, cnpj: str) -> ApiResponse:
        return self._get(f"private/v1/validate/cnpj/{self._document(cnpj)}")

    def pix(self, key: str) -> ApiResponse:
        return self._get(f"private/v1/validate/pix/{key}")

    def generate_cpf(self) -> ApiResponse:
        return self._get("private/v1/validate/generate/cpf")

    def generate_cnpj(self) -> ApiResponse:
        return self._get("private/v1/validate/generate/cnpj")
