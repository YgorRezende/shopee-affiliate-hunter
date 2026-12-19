# Guia de Arquitetura e Engenharia — Shopee Affiliate Hunter

## 1. Visão Geral do Sistema
O **Shopee Affiliate Hunter** é um motor em Python para busca, filtragem de qualidade, ranqueamento matemático e exportação higienizada de produtos para marketing de afiliados (focado inicialmente na **Shopee Affiliate Open API** e estruturado para receber o **TikTok Shop** sem alterações no núcleo).

---

## 2. Fundação e Isolamento de Ambiente
* **Workspace Trust & Auto Save (VS Code):** Isolamento contra scripts não confiáveis e gravação contínua em disco para evitar dessincronização entre o editor e o interpretador Python.
* **Ambiente Virtual (`.venv`):** Isolamento total das dependências do projeto em relação ao Python global do Windows.
* **Execução via Módulo (`python -m <ferramenta>`):** No Windows 11, invocar `pip`, `mypy`, `ruff` e `pytest` diretamente pelo processo principal `python.exe` evita bloqueios de permissão ou SmartScreen em sub-executáveis `.exe` da pasta `.venv\Scripts\`.
* **Configuração Centralizada (`pyproject.toml`):** Unifica metadados, dependências de produção (`httpx`, `pydantic`, `pydantic-settings`, `typer`, `rich`), ferramentas de qualidade (`pytest`, `ruff`, `mypy` com `strict = true`) e exceções controladas (`"tests/*" = ["S101"]` para liberar `assert` apenas nos testes).

---

## 3. Arquitetura Limpa (Clean Architecture & `src/` Layout)
A separação em três camadas garante o **Princípio da Inversão de Dependência (SOLID)**: o núcleo do negócio não conhece detalhes de rede, arquivos ou APIs externas.

```text
shopee-affiliate-hunter/
├── .venv/                        # Ambiente virtual isolado
├── .env.example                  # Modelo público de variáveis de ambiente
├── .gitignore                    # Bloqueio de segredos (.env), caches e CSVs
├── pyproject.toml                # Configuração do pacote, linters e tipagem
├── ARCHITECTURE.md               # Diário técnico e guia de referência
├── output/                       # Planilhas CSV exportadas automaticamente
├── tests/
│   └── test_core.py              # Suíte automatizada (Pytest)
└── src/
    └── shopee_hunter/
        ├── __init__.py
        ├── config.py             # Gestão segura de credenciais (SecretStr)
        ├── domain/               # CAMADA 1: Regras puras e contratos
        │   ├── __init__.py
        │   ├── models.py         # Modelos imutáveis e perfis Gamer/Casa
        │   └── ports.py          # Interfaces (CatalogProvider, ResultExporter)
        ├── core/                 # CAMADA 2: Algoritmos e AppSec
        │   ├── __init__.py
        │   ├── security.py       # Assinatura SHA-256 e anti-CSV Injection
        │   └── ranker.py         # Filtro de qualidade e Opportunity Score
        └── adapters/             # CAMADA 3: Conectores externos e CLI
            ├── __init__.py
            ├── mock_shopee.py    # Catálogo simulado offline para validação
            ├── shopee_api.py     # Cliente GraphQL assíncrono da Shopee
            ├── csv_exporter.py   # Gerador de CSV seguro (utf-8-sig)
            └── cli.py            # Orquestrador de linha de comando (Typer/Rich)