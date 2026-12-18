"""FalconDataHub — cliente principal do SDK.

    from falcon_datahub import FalconDataHub

    dh = FalconDataHub(token="fdx_...")          # ou DATAHUB_TOKEN no ambiente
    carro = dh.vehicle.search("ABC1D23")
    print(carro.get("marca"), carro.get("modelo"))
"""
from __future__ import annotations

from functools import cached_property

from .config import FalconConfig
from .http import HttpClient
from .resources import (
    ActionResource,
    BcbResource,
    BrasilResource,
    CepResource,
    CityResource,
    CnaeResource,
    CnpjResource,
    FipeResource,
    FiscalResource,
    IpResource,
    MarketDataResource,
    NcmResource,
    StateResource,
    UsageResource,
    ValidateResource,
    VehicleResource,
)


class FalconDataHub:
    """Entrypoint do SDK. Cada recurso é uma propriedade preguiçosa."""

    def __init__(
        self,
        token: str | None = None,
        base_url: str | None = None,
        timeout: float = 15.0,
        config: FalconConfig | None = None,
    ) -> None:
        self._config = config or FalconConfig.from_env(token=token, base_url=base_url, timeout=timeout)
        self._http = HttpClient(
            self._config.base_url,
            timeout=self._config.timeout,
            user_agent=self._config.user_agent,
        )

    # --- Veículos e documentos ---------------------------------------------
    @cached_property
    def vehicle(self) -> VehicleResource:
        return VehicleResource(self._http, self._config)

    @cached_property
    def cnpj(self) -> CnpjResource:
        return CnpjResource(self._http, self._config)

    @cached_property
    def cep(self) -> CepResource:
        return CepResource(self._http, self._config)

    @cached_property
    def cnae(self) -> CnaeResource:
        return CnaeResource(self._http, self._config)

    @cached_property
    def ncm(self) -> NcmResource:
        return NcmResource(self._http, self._config)

    @cached_property
    def ip(self) -> IpResource:
        return IpResource(self._http, self._config)

    # --- Mercado financeiro -------------------------------------------------
    @cached_property
    def action(self) -> ActionResource:
        return ActionResource(self._http, self._config)

    @cached_property
    def bcb(self) -> BcbResource:
        return BcbResource(self._http, self._config)

    @cached_property
    def market_data(self) -> MarketDataResource:
        return MarketDataResource(self._http, self._config)

    @cached_property
    def fipe(self) -> FipeResource:
        return FipeResource(self._http, self._config)

    # --- Localidades --------------------------------------------------------
    @cached_property
    def states(self) -> StateResource:
        return StateResource(self._http, self._config)

    @cached_property
    def cities(self) -> CityResource:
        return CityResource(self._http, self._config)

    # --- Fiscal / Brasil / validação / conta --------------------------------
    @cached_property
    def fiscal(self) -> FiscalResource:
        return FiscalResource(self._http, self._config)

    @cached_property
    def brasil(self) -> BrasilResource:
        return BrasilResource(self._http, self._config)

    @cached_property
    def validate(self) -> ValidateResource:
        return ValidateResource(self._http, self._config)

    @cached_property
    def usage(self) -> UsageResource:
        return UsageResource(self._http, self._config)
