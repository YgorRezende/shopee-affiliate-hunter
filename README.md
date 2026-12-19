# Shopee Affiliate Hunter

Ferramenta de linha de comando (CLI) em Python para buscar, filtrar, ranquear produtos da **Shopee Affiliate Open API** e gerar automaticamente planilhas, artes promocionais e prompts de vídeo para divulgação.

---

## O que o programa faz

* **Busca oficial via API GraphQL da Shopee:** consulta ofertas reais com autenticação SHA-256 e já retorna o **link de afiliado rastreado (`offerLink`)** vinculado à sua conta.
* **Filtro de qualidade e ranqueamento inteligente:** avalia cada produto por nota, volume de vendas, preço e taxa de comissão, calculando um *Score* de oportunidade para destacar os melhores itens.
* **Modo de simulação offline (`--mock`):** permite testar todo o fluxo sem precisar de credenciais ou conexão com a API.
* **Exportação em CSV compatível com Excel:** gera planilhas formatadas em UTF-8 (com delimitador `;`), prontas para abrir direto no Excel em português sem erro de acentuação.
* **Automação visual e prompts para vídeo:** para cada busca, cria automaticamente uma pasta dedicada (`output/<produto>_<data>/`) contendo:
  * **Imagem original limpa (`_original.jpg`):** ideal para animar no **Google Flow** sem distorção de textos.
  * **Card promocional 1080×1080 (`_card.png`):** arte pronta gerada com Pillow contendo foto do produto, título, preço, nota e quantidade de vendas.
  * **Prompt pronto para vídeo (`_flow_prompt.txt`):** texto otimizado para gerar vídeos verticais (9:16) de vitrine no Google Flow.

---

## Tecnologias utilizadas

* **Python 3.11+**
* **Typer & Rich:** interface CLI e tabelas formatadas no terminal.
* **HTTPX:** cliente HTTP assíncrono para comunicação com a API da Shopee e download de imagens.
* **Pillow (PIL):** geração automatizada dos cards promocionais em PNG.
* **Pydantic / Pydantic Settings:** validação de modelos e leitura segura de variáveis de ambiente.

---

## Passo a passo de instalação e uso

### 1. Pré-requisitos
* Python 3.11 ou superior instalado.
* Credenciais ativas da **Shopee Affiliate Open API** (`App ID` e `App Secret`), caso queira realizar buscas reais.

### 2. Clonar o repositório e criar o ambiente virtual

```bash
git clone [https://github.com/YgorRezende/shopee-affiliate-hunter.git](https://github.com/YgorRezende/shopee-affiliate-hunter.git)
cd shopee-affiliate-hunter

python -m venv .venv
```

Ative o ambiente virtual:
* **Windows (PowerShell):**
  ```bash
  .venv\Scripts\Activate.ps1
  ```
* **Linux / macOS:**
  ```bash
  source .venv/bin/activate
  ```

### 3. Instalar o projeto e dependências

```bash
pip install -e .
pip install pillow
```

### 4. Configurar as variáveis de ambiente

Copie o arquivo de exemplo `.env.example` para `.env`:
```bash
cp .env.example .env
```

Abra o arquivo `.env` e preencha com as suas credenciais da Shopee:
```env
SHOPEE_APP_ID=seu_app_id
SHOPEE_APP_SECRET=seu_app_secret
SHOPEE_API_URL=[https://open-api.affiliate.shopee.com.br/graphql](https://open-api.affiliate.shopee.com.br/graphql)
REQUEST_TIMEOUT_SECONDS=15.0
DEFAULT_OUTPUT_DIR=output
```
*(Nunca compartilhe ou suba o seu arquivo `.env` para repositórios públicos.)*

### 5. Executar buscas

* **Busca real na API da Shopee:**
  ```bash
  hunter --limit 5 "controle de ps4"
  ```
* **Busca usando um perfil específico (`gamer`, `casa` ou `custom`):**
  ```bash
  hunter --profile gamer --limit 10 "mouse sem fio"
  ```
* **Teste offline (sem usar credenciais da API):**
  ```bash
  hunter --mock --limit 5 "fone bluetooth"
  ```

---

## Estrutura de saída gerada

A cada execução, o programa cria uma pasta exclusiva dentro de `output/` com o nome da busca e a data/hora:

```text
output/
└── controle_de_ps4_20261218_215900/
    ├── shopee_custom_20261218_215900.csv   # Planilha com títulos, preços, comissões e links de afiliado
    ├── 01_<id>_original.jpg                # Foto limpa do produto (para subir no Google Flow)
    ├── 01_<id>_card.png                    # Arte promocional 1080x1080 pronta para postar
    └── 01_<id>_flow_prompt.txt             # Prompt pronto para gerar vídeo vertical no Google Flow
```

---

## Arquitetura do projeto

O projeto segue princípios de **Clean Architecture**, separando regras de negócio (`domain` e `core`) de integrações externas (`adapters`). Para mais detalhes técnicos sobre o fluxo de dados e segurança, consulte o arquivo [`ARCHITECTURE.md`](ARCHITECTURE.md).
