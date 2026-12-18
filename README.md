# falcon-datahub-sdk (Python)

SDK Python oficial do **[Falcon DataHub](https://datahub.falcon-server.com.br)** — dados públicos do Brasil numa API só: placas de veículo, CNPJ, CEP, Tabela FIPE, ações/FIIs da B3, indicadores do Banco Central, market data cripto, códigos fiscais, localidades e validação de documentos.

- 🐍 **Zero dependências** — usa apenas a biblioteca padrão do Python (`urllib`), sem conflitar com `requests`/`urllib3` do seu projeto.
- 🧩 **Ergonômico** — `dh.vehicle.search("ABC1D23")`, resposta já normalizada em `ApiResponse`.
- 🧯 **Erros tipados** — cota, rate limit, permissão e validação viram exceções próprias.
- 🔑 **Autenticação simples** — chave de API `fdx_` por argumento ou variável de ambiente (`DATAHUB_TOKEN`).

> Porta Python do [`falcon-datahub-sdk-php`](https://github.com/Quantum-Tecnology/falcon-datahub-sdk-php), mantendo a mesma superfície de API.

---

## Requisitos

- **Python >= 3.9**
- Nenhuma dependência externa de runtime

## Instalação

```bash
pip install falcon-datahub-sdk
```

---

## Configuração

### Com chave de integração (recomendado)

Crie uma **chave de API** (`fdx_...`) no painel do DataHub (*Chaves de API*) com as permissões que o seu sistema precisa (ex.: `data:read`, `usage:read`).

```python
from falcon_datahub import FalconDataHub

dh = FalconDataHub(token="fdx_sua_chave")
```

A chave `fdx_` é a forma recomendada de um **sistema** falar com o DataHub: uma por sistema, com escopo de permissões (`abilities`) e consumo contabilizado na cota do plano.

### Via variável de ambiente

```bash
export DATAHUB_TOKEN=fdx_sua_chave
```

```python
from falcon_datahub import FalconDataHub

dh = FalconDataHub()  # lê DATAHUB_TOKEN automaticamente (e DATAHUB_BASE_URL, se definida)
```

### Configuração avançada (`FalconConfig`)

```python
from falcon_datahub import FalconConfig, FalconDataHub

dh = FalconDataHub(
    token="fdx_...",
    base_url="https://beta.falcon-server.com.br:8443/data-hub",  # padrão de produção
    timeout=20.0,
)

# Ou passando um FalconConfig explícito:
config = FalconConfig(
    token="fdx_...",
    base_url="https://beta.falcon-server.com.br:8443/data-hub",
    timeout=30.0,
    user_agent=None,  # opcional; padrão já compatível com o WAF
)
dh = FalconDataHub(config=config)
```

> **Atenção ao host:** a API fica em `https://beta.falcon-server.com.br:8443/data-hub` (já configurado como padrão). O host `datahub.falcon-server.com.br` é apenas o site/painel.

---

## Uso por Recurso

### Veículos (Placa)

Aceita placa no formato Mercosul (`ABC1D23`) ou antigo (`ABC1234`), com ou sem hífen/maiúsculas.

```python
carro = dh.vehicle.search("ABC-1D23")
print(carro.get("marca"), carro.get("modelo"), carro.get("ano"))

# URL absoluta da imagem PNG da placa gerada pelo DataHub (ideal para <img src>)
img = dh.vehicle.image_url("ABC1D23")
```

> Consulta de **placa** também possui uma cota **diária** de placas novas. Quando ela acaba, a API retorna `QuotaExceededError` (`is_vehicle_daily_quota == True` e `resets_at`), mas placas que já estão na base continuam respondendo — pule para a próxima placa em vez de abortar o lote.

### CNPJ

Aceita com ou sem máscara — inclusive o novo **CNPJ alfanumérico** (mantém letras e dígitos).

```python
empresa = dh.cnpj.search("11.222.333/0001-44")
print(empresa.get("razao_social"), empresa.data)
```

### CEP, CNAE e NCM

Aceitam com ou sem máscara (caracteres não numéricos são removidos automaticamente).

```python
endereco = dh.cep.search("01001-000")
atividade = dh.cnae.search("6201-5/01")
produto = dh.ncm.search("8517.12.31")
```

### IP (Geolocalização)

```python
geo = dh.ip.search("8.8.8.8")
geo_db = dh.ip.search("8.8.8.8", database_id=1)
```

### Ações e FIIs (B3)

```python
petr4 = dh.action.search("PETR4")
hglg11 = dh.action.search("HGLG11")
```

### Market Data / Candles (Cripto)

Candles OHLCV de cripto coletados da Binance sob demanda e cacheados no DataHub. O par aceita `BTC/USDT` ou `BTCUSDT`; os timeframes seguem os intervalos da Binance (`1m`, `5m`, `15m`, `30m`, `1h`, `4h`, `1d`, `1w`).

```python
# Candles estruturados (para exibir ou consumir)
candles = dh.market_data.candles("BTC/USDT", timeframe="1h", from_="2026-07-01", to="2026-07-10")

# Dump cru [[ts_ms, open, high, low, close, volume], ...] — formato Binance/Freqtrade
dump = dh.market_data.dump("BTC/USDT", timeframe="5m", from_="2026-07-01", to="2026-07-10")

# Lista de pares cacheados + cobertura
pairs = dh.market_data.pairs()
```

### Tabela FIPE

```python
brands = dh.fipe.brands("cars")                         # cars | motorcycles | trucks
models = dh.fipe.models("cars", "59")
years = dh.fipe.years("cars", "59", "5940")
price = dh.fipe.price("cars", "59", "5940", "2024-1")
```

### Banco Central (BCB — Indicadores)

```python
selic = dh.bcb.selic()
cdi = dh.bcb.cdi()
ipca = dh.bcb.ipca()             # série geral
ipca_2025 = dh.bcb.ipca(2025)    # filtrado por ano
cambio = dh.bcb.currency("USD", "BRL")
```

### Localidades (Estados e Cidades IBGE)

```python
states = dh.states.list()
sp = dh.states.show(35)              # São Paulo

cities = dh.cities.list(state_id=35)
capital = dh.cities.show(3550308)    # São Paulo capital
```

### Fiscal (CFOP, CST/CSOSN, NFS-e Nacional e Municipal)

```python
cfops = dh.fiscal.cfop_list()
cfop = dh.fiscal.cfop("5102")

csts = dh.fiscal.cst_list("icms")
cst = dh.fiscal.cst("icms", "00")

# Lista de Serviço Nacional (cTribNac) — NFS-e Padrão Nacional
servicos = dh.fiscal.service_codes_list(search="software")
servicos_ti = dh.fiscal.service_codes_list(item=1, page=2)
servico = dh.fiscal.service_code(42)

# De-para do Código de Tributação Municipal (cTribMun)
mun_codes = dh.fiscal.municipal_service_codes_list(
    municipio_ibge="3501608",
    c_trib_nac="080201",
)
mun_code = dh.fiscal.municipal_service_code(10)
```

### Brasil (DDD, Bancos, Feriados)

```python
ddd = dh.brasil.ddd("11")
banks = dh.brasil.banks()
bb = dh.brasil.bank("001")
feriados = dh.brasil.holidays(2026)
```

### Validação e Geração de Documentos

```python
dh.validate.cpf("123.456.789-09")
dh.validate.cnpj("11.222.333/0001-44")
dh.validate.pix("email@exemplo.com")

# Gerar documentos válidos para testes
cpf_teste = dh.validate.generate_cpf()
cnpj_teste = dh.validate.generate_cnpj()
```

### Consumo e Cota (`usage`)

Cada consulta (exceto `usage`) consome **1 requisição** da cota por hora do seu plano. Consulte o saldo antes de lotes grandes:

```python
uso = dh.usage.show()
print(uso.data)  # { unlimited, used, limit, reset_in_seconds, ... }
```

---

## A Resposta (`ApiResponse`)

Todo método retorna um `ApiResponse` normalizado:

```python
r = dh.vehicle.search("ABC1D23")

r.success        # bool
r.status_code    # int (ex.: 200)
r.message        # str
r.data           # dict ou list (em listagens)
r.errors         # dict (vazio em sucesso)
r.meta           # dict com paginação (current_page, last_page, per_page, total, from, to)

# Açúcar para acessar chaves quando r.data é um dict:
r["marca"]
r.get("marca", "N/A")
```

---

## Tratamento de Erros

Cada falha HTTP vira uma exceção tipada herdando de `FalconError`, carregando `.status_code` e `.response` (`ApiResponse | None`):

```python
import time
from falcon_datahub import (
    AuthError,
    FalconDataHub,
    FalconError,
    ForbiddenError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    TimeoutError_,
    ValidationError,
)

dh = FalconDataHub()

try:
    r = dh.vehicle.search("ABC1D23")
except QuotaExceededError as e:
    if e.is_vehicle_daily_quota:
        # Cota DIÁRIA de placas NOVAS acabou; placas já na base continuam respondendo.
        print("Cota de placa nova esgotada; renova em:", e.resets_at)
except RateLimitError as e:
    # Limite por hora (429): espere `retry_after` segundos.
    time.sleep(e.retry_after or 60)
except ForbiddenError as e:
    print("Chave fdx_ sem a permissão:", e.ability)
except NotFoundError:
    print("Registro não encontrado")
except ValidationError as e:
    print("Parâmetros inválidos:", e.errors)
except AuthError:
    print("Token ausente, inválido ou expirado")
except TimeoutError_:
    print("Tempo limite da requisição excedido")
except ServerError as e:
    print("Erro no servidor ou conexão:", e.status_code, e.message)
except FalconError as e:
    print("Erro genérico do SDK:", e.message)
```

| Exceção | Status | Atributos extras | Quando ocorre |
|---|---|---|---|
| `AuthError` | 401 | — | Token ausente, inválido ou expirado |
| `ForbiddenError` | 403 | `.ability` | Chave `fdx_` não possui a permissão da rota |
| `NotFoundError` | 404 | — | Recurso não encontrado |
| `ValidationError` | 422 | `.errors` | Parâmetros inválidos |
| `QuotaExceededError` | 402 | `.reason`, `.resets_at`, `.is_vehicle_daily_quota` | Cota do plano esgotada |
| `RateLimitError` | 429 | `.retry_after` | Limite por hora excedido |
| `ServerError` | 5xx / rede | — | Erro no servidor ou falha de conexão |
| `TimeoutError_` | — | — | Timeout da requisição excedido |

---

## Desenvolvimento e Testes

```bash
python -m venv .venv
source .venv/bin/activate  # no Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

Os testes utilizam mocks de HTTP (`urllib.request.urlopen` / `SpyHttp`) e não realizam chamadas reais à rede.

---

## Licença

[MIT](LICENSE)
