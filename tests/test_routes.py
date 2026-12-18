"""Testa que cada recurso chama o método/rota certo, sem bater na rede.

Substitui HttpClient.request por um espião que grava a chamada e devolve uma
resposta fake.
"""
import pytest

from falcon_datahub import FalconDataHub
from falcon_datahub.response import ApiResponse


class SpyHttp:
    def __init__(self):
        self.calls = []

    def request(self, method, path, token, query=None, body=None):
        self.calls.append({"method": method, "path": path, "query": query, "body": body})
        return ApiResponse(success=True, status_code=200, message="OK", data={})


@pytest.fixture
def dh():
    client = FalconDataHub(token="fdx_test")
    spy = SpyHttp()
    client._http = spy
    client._spy = spy
    return client


def last(dh):
    return dh._spy.calls[-1]


def test_vehicle_search_normaliza_placa(dh):
    dh.vehicle.search("abc-1d23")
    c = last(dh)
    assert c["method"] == "GET"
    assert c["path"] == "private/v1/vehicles/ABC1D23/search"


def test_vehicle_image_url(dh):
    url = dh.vehicle.image_url("abc1d23")
    assert url.endswith("/private/v1/vehicles/ABC1D23/image")


def test_cnpj_mantem_letras(dh):
    # CNPJ alfanumérico (desde 2026): não pode virar só dígitos.
    dh.cnpj.search("12.ABC.345/0001-99")
    assert last(dh)["path"] == "private/v1/cnpj/12ABC345000199/search"


def test_cep_so_digitos(dh):
    dh.cep.search("12345-678")
    assert last(dh)["path"] == "private/v1/cep/12345678/search"


def test_fipe_price_rota_completa(dh):
    dh.fipe.price("cars", "59", "5940", "2014-1")
    assert last(dh)["path"] == "private/v1/fipe/cars/brands/59/models/5940/years/2014-1"


def test_bcb_ipca_com_ano(dh):
    dh.bcb.ipca(2025)
    c = last(dh)
    assert c["path"] == "private/v1/bcb/ipca/2025"
    assert c["query"] is None


def test_ip_com_database_id(dh):
    dh.ip.search("8.8.8.8", database_id=1)
    assert last(dh)["path"] == "private/v1/ip/8.8.8.8/search/database-id/1"


def test_fiscal_service_codes_list_filtros(dh):
    dh.fiscal.service_codes_list(search="software", item=1, page=2)
    c = last(dh)
    assert c["path"] == "private/v1/service-codes"
    assert c["query"] == {"search": "software", "filter[item]": 1, "page": 2}


def test_fiscal_municipal_service_codes_list_filtros(dh):
    dh.fiscal.municipal_service_codes_list(
        municipio_ibge="3501608",
        c_trib_nac="080201",
        search="dev",
        page=1,
    )
    c = last(dh)
    assert c["path"] == "private/v1/municipal-service-codes"
    assert c["query"] == {
        "filter[municipio_ibge]": "3501608",
        "filter[c_trib_nac]": "080201",
        "search": "dev",
        "page": 1,
    }


def test_market_data_normaliza_par(dh):
    dh.market_data.candles("BTC/USDT", timeframe="4h")
    c = last(dh)
    assert c["path"] == "private/v1/market-data/BTCUSDT/candles"
    assert c["query"]["timeframe"] == "4h"


def test_validate_pix(dh):
    dh.validate.pix("chave@pix.com")
    assert last(dh)["path"] == "private/v1/validate/pix/chave%40pix.com"


def test_cities_filtro_estado(dh):
    dh.cities.list(state_id=26)
    assert last(dh)["query"] == {"state_id": 26}


def test_usage(dh):
    dh.usage.show()
    assert last(dh)["path"] == "private/v1/usage"
