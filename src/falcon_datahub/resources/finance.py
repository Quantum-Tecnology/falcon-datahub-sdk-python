"""Indicadores do Banco Central (SELIC, CDI, IPCA, câmbio) e market data cripto."""
from __future__ import annotations

import re

from ..response import ApiResponse
from .base import Resource

_PAIR_SEP = re.compile(r"[^A-Za-z0-9]")


class BcbResource(Resource):
    def selic(self) -> ApiResponse:
        return self._get("private/v1/bcb/selic")

    def cdi(self) -> ApiResponse:
        return self._get("private/v1/bcb/cdi")

    def ipca(self, year: int | None = None) -> ApiResponse:
        """Série histórica do IPCA (opcionalmente filtrada por `year`)."""
        path = "private/v1/bcb/ipca"
        if year is not None:
            path += f"/{year}"
        return self._get(path)

    def currency(self, from_: str, to: str) -> ApiResponse:
        """Cotação de câmbio de `from_` para `to` (ex.: USD, BRL)."""
        return self._get(f"private/v1/bcb/currency/{from_.upper()}/{to.upper()}")


class MarketDataResource(Resource):
    def candles(
        self,
        pair: str,
        timeframe: str = "1h",
        from_: str | None = None,
        to: str | None = None,
    ) -> ApiResponse:
        """Candles estruturados de um par cripto (ex.: BTC/USDT)."""
        return self._get(
            f"private/v1/market-data/{self._pair(pair)}/candles",
            {"timeframe": timeframe, "from": from_, "to": to},
        )

    def dump(
        self,
        pair: str,
        timeframe: str = "1h",
        from_: str | None = None,
        to: str | None = None,
    ) -> ApiResponse:
        """Klines crus [[ts,o,h,l,c,v],...] no formato Binance/Freqtrade."""
        return self._get(
            f"private/v1/market-data/{self._pair(pair)}/dump",
            {"timeframe": timeframe, "from": from_, "to": to},
        )

    def pairs(self) -> ApiResponse:
        return self._get("private/v1/market-data/pairs")

    @staticmethod
    def _pair(pair: str) -> str:
        return _PAIR_SEP.sub("", pair).upper()
