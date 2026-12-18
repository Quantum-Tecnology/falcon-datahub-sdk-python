# falcon-datahub-sdk (Python)

SDK Python do **[Falcon DataHub](https://datahub.falcon-server.com.br)** — dados públicos do Brasil numa API só: placas de veículo, CNPJ, CEP, Tabela FIPE, ações/FIIs da B3, indicadores do Banco Central, códigos fiscais, localidades e mais.

- 🐍 **Zero dependências** — usa só a biblioteca padrão do Python.
- 🧩 **Ergonômico** — `dh.vehicle.search("ABC1D23")`, resposta já normalizada.
- 🧯 **Erros tipados** — cota, rate limit, permissão e validação viram exceções próprias.
- 🔑 **Autenticação simples** — chave de API `fdx_` por argumento ou variável de ambiente.

> Porta Python do [`falcon-datahub-sdk-php`](https://github.com/FalconProjectApp), com a mesma superfície de API.

---

## Instalação

```bash
pip install falcon-datahub-sdk
```

Requer **Python 3.9+**. Nenhuma dependência extra.

---

## Começando

Crie uma **chave de API** (`fdx_...`) no painel do DataHub (*Chaves de API*) com as permissões que for usar (ex.: `data:read`).

```python
from falcon_datahub import FalconDataHub

dh = FalconDataHub(token="fdx_sua_chave")      # ou defina DATAHUB_TOKEN no ambiente

carro = dh.vehicle.search("ABC1D23")
print(carro.get("marca"), carro.get("modelo"), carro.get("ano"))

empresa = dh.cnpj.search("00.000.000/0001-91")
print(empresa.data)
```

Com a variável de ambiente:

```bash
export DATAHUB_TOKEN=fdx_sua_chave
```
```python
dh = FalconDataHub()          # lê DATAHUB_TOKEN sozinho
```

---

## O que dá pra consultar

| Recurso | Exemplo | O que traz |
|---|---|---|
| **Veículo** | `dh.vehicle.search("ABC1D23")` | marca, modelo, ano, cor, município/UF, indício de roubo |
| **CNPJ** | `dh.cnpj.search("00000000000191")` | razão social, situação, endereço, CNAEs, sócios |
| **CEP** | `dh.cep.search("01001-000")` | logradouro, bairro, cidade, UF |
| **CNAE** | `dh.cnae.search("6201501")` | descrição da atividade |
| **NCM** | `dh.ncm.search("85171231")` | descrição do produto |
| **IP** | `dh.ip.search("8.8.8.8")` | geolocalização do IP |
| **Ações/FIIs** | `dh.action.search("PETR4")` | cotação e dados do ativo (B3) |
| **FIPE** | `dh.fipe.brands("cars")` → `models` → `years` → `price(...)` | tabela FIPE navegável |
| **Banco Central** | `dh.bcb.selic()`, `dh.bcb.ipca(2025)`, `dh.bcb.currency("USD","BRL")` | SELIC, CDI, IPCA, câmbio |
| **Market data** | `dh.market_data.candles("BTC/USDT", "1h")` | candles de cripto |
| **Localidades** | `dh.states.list()`, `dh.cities.list(state_id=26)` | estados e cidades (IBGE) |
| **Fiscal** | `dh.fiscal.cfop("5102")`, `dh.fiscal.cst("icms","00")` | CFOP, CST/CSOSN, códigos de serviço |
| **Brasil** | `dh.brasil.ddd("14")`, `dh.brasil.banks()`, `dh.brasil.holidays(2026)` | DDD, bancos, feriados |
| **Validação** | `dh.validate.cpf("...")`, `dh.validate.pix("chave")` | valida CPF/CNPJ/Pix; gera CPF/CNPJ de teste |
| **Consumo** | `dh.usage.show()` | sua cota e uso do plano |

### A resposta (`ApiResponse`)

Todo método devolve um `ApiResponse`:

```python
r = dh.vehicle.search("ABC1D23")
r.success        # bool
r.status_code    # 200
r.data           # dict (ou lista, em listagens)
r.get("marca")   # açúcar: r.data["marca"] com default
r.meta           # paginação (current_page, total, ...) quando houver
```

---

## Tratamento de erros

Cada falha da API vira uma exceção específica — você trata o caso certo sem olhar o status na mão:

```python
from falcon_datahub import (
    FalconDataHub, QuotaExceededError, RateLimitError,
    ForbiddenError, NotFoundError, ValidationError,
)

dh = FalconDataHub()

try:
    r = dh.vehicle.search(placa)
except QuotaExceededError as e:
    if e.is_vehicle_daily_quota:
        # Cota DIÁRIA de placas NOVAS acabou. Placas já na base seguem
        # respondendo — então pule para a próxima, não pare o lote.
        print("cota de placa nova esgotada, renova em", e.resets_at)
except RateLimitError as e:
    # Limite por HORA — aqui sim vale esperar.
    time.sleep(e.retry_after or 60)
except ForbiddenError as e:
    print("a chave não tem a permissão:", e.ability)
except NotFoundError:
    print("não encontrado")
except ValidationError as e:
    print("parâmetros inválidos:", e.errors)
```

| Exceção | Status | Quando |
|---|---|---|
| `AuthError` | 401 | token ausente/inválido/expirado |
| `ForbiddenError` | 403 | a chave `fdx_` não tem a permissão (`.ability`) |
| `NotFoundError` | 404 | recurso não encontrado |
| `ValidationError` | 422 | parâmetros inválidos (`.errors`) |
| `QuotaExceededError` | 402 | cota do plano esgotada (`.is_vehicle_daily_quota`, `.resets_at`) |
| `RateLimitError` | 429 | limite por hora (`.retry_after`) |
| `ServerError` | 5xx | erro do servidor |

Todas herdam de `FalconError`.

---

## Cota e boa vizinhança

Cada consulta (menos `usage`) gasta **1 requisição** da cota por hora do seu plano — a mesma da API HTTP. Antes de muitas consultas seguidas, cheque o saldo:

```python
uso = dh.usage.show()
print(uso.data)
```

Consulta de **placa** também pode gastar uma cota **diária** de placas novas. Esgotada, a resposta diz quando renova (`QuotaExceededError.resets_at`); não insista na mesma placa.

---

## Configuração avançada

```python
from falcon_datahub import FalconDataHub, FalconConfig

dh = FalconDataHub(
    token="fdx_...",
    base_url="https://beta.falcon-server.com.br:8443/data-hub",  # padrão de produção
    timeout=20.0,
)

# ou com um config explícito
dh = FalconDataHub(config=FalconConfig(token="fdx_...", timeout=30.0))
```

> O endpoint padrão já é o de produção. A API fica em `beta.falcon-server.com.br:8443/data-hub` — o host `datahub.falcon-server.com.br` é só o site.

---

## Desenvolvimento

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Os testes não batem na rede real (rotas e erros são verificados com HTTP mockado).

---

## Licença

[MIT](LICENSE).
