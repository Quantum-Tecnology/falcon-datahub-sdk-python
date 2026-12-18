"""Configuração do cliente: base URL e token."""
from __future__ import annotations

import os
from dataclasses import dataclass

# Endpoint de produção da API do DataHub. Atenção: a API fica aqui, não em
# datahub.falcon-server.com.br (esse host é só o site e devolve 404 na API).
DEFAULT_BASE_URL = "https://beta.falcon-server.com.br:8443/data-hub"


@dataclass
class FalconConfig:
    token: str
    base_url: str = DEFAULT_BASE_URL
    timeout: float = 15.0
    user_agent: str | None = None

    @classmethod
    def from_env(
        cls,
        token: str | None = None,
        base_url: str | None = None,
        timeout: float = 15.0,
    ) -> "FalconConfig":
        """Token do argumento ou da env `DATAHUB_TOKEN`; base da env
        `DATAHUB_BASE_URL` ou o padrão de produção."""
        tok = token or os.environ.get("DATAHUB_TOKEN", "")
        if not tok:
            raise ValueError(
                "Token não informado. Passe token= ou defina DATAHUB_TOKEN. "
                "Crie uma chave de API (fdx_...) no painel do DataHub."
            )
        return cls(
            token=tok,
            base_url=base_url or os.environ.get("DATAHUB_BASE_URL", DEFAULT_BASE_URL),
            timeout=timeout,
        )
