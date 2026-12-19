from pathlib import Path
from typing import Protocol

from shopee_hunter.domain.models import Product, RankedProduct, SearchCriteria


class CatalogProvider(Protocol):
    """Contrato que todo provedor de produtos (Mock, Shopee API, etc.) deve cumprir."""

    async def search(self, criteria: SearchCriteria) -> list[Product]:
        """Busca produtos na fonte de dados conforme os critérios definidos."""
        ...


class ResultExporter(Protocol):
    """Contrato para exportação dos resultados ranqueados."""

    def export(self, results: list[RankedProduct], destination: Path) -> Path:
        """Grava os resultados no destino e retorna o caminho final do arquivo."""
        ...
