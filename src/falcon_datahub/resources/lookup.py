"""Consultas por documento: placa, CNPJ, CEP, CNAE, NCM, IP, ações/FIIs."""
from __future__ import annotations

import urllib.parse

from ..response import ApiResponse
from .base import Resource


class VehicleResource(Resource):
    def search(self, placa: str) -> ApiResponse:
        """Dados do veículo pela placa (antiga ABC1234 ou Mercosul ABC1D23).

        Cota DIÁRIA de placas novas esgotada -> QuotaExceededError (402,
        `is_vehicle_daily_quota`): placas já na base seguem respondendo, então
        vá para a próxima. 429 (RateLimitError) é o limite por hora: aí espere.
        """
        return self._get(f"private/v1/vehicles/{self._document(placa)}/search")

    def image_url(self, placa: str) -> str:
        """URL absoluta do PNG da placa gerado pelo DataHub (para <img src>)."""
        return f"{self._config.base_url}/private/v1/vehicles/{self._document(placa)}/image"


class CnpjResource(Resource):
    def search(self, cnpj: str) -> ApiResponse:
        return self._get(f"private/v1/cnpj/{self._document(cnpj)}/search")


class CepResource(Resource):
    def search(self, cep: str) -> ApiResponse:
        return self._get(f"private/v1/cep/{self._digits(cep)}/search")


class CnaeResource(Resource):
    def search(self, cnae: str) -> ApiResponse:
        return self._get(f"private/v1/cnae/{self._digits(cnae)}/search")


class NcmResource(Resource):
    def search(self, ncm: str) -> ApiResponse:
        return self._get(f"private/v1/ncm/{self._digits(ncm)}/search")


class IpResource(Resource):
    def search(self, ip: str, database_id: int | None = None) -> ApiResponse:
        """Geolocalização do IP informado (opcionalmente filtrando por `database_id`)."""
        path = f"private/v1/ip/{ip}/search"
        if database_id is not None:
            path += f"/database-id/{database_id}"
        return self._get(path)


class ActionResource(Resource):
    def search(self, action: str) -> ApiResponse:
        """Cotação/dados de uma ação ou FII da B3 (ex.: PETR4, HGLG11)."""
        encoded = urllib.parse.quote(action.upper(), safe="")
        return self._get(f"private/v1/action/{encoded}/search")
