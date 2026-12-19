from dataclasses import dataclass, field
from decimal import Decimal
from enum import StrEnum


class SearchProfile(StrEnum):
    """Perfis de busca pré-calibrados por perfil de risco e ticket médio."""

    GAMER = "gamer"
    HOME = "casa"
    CUSTOM = "custom"


@dataclass(frozen=True)
class Product:
    """Representa um produto coletado da Shopee com precisão financeira."""

    external_id: str
    title: str
    price: Decimal
    commission_rate: Decimal  # Ex: Decimal("0.12") equivale a 12%
    rating: float  # Avaliação de 0.0 a 5.0
    sales_count: int  # Volume total de vendas
    product_url: str
    image_urls: tuple[str, ...] = field(default_factory=tuple)

    @property
    def estimated_commission(self) -> Decimal:
        """Calcula o ganho líquido estimado em R$ por venda concluída."""
        return (self.price * self.commission_rate).quantize(Decimal("0.01"))


@dataclass(frozen=True)
class RankedProduct:
    """Produto aprovado nos filtros de qualidade com sua pontuação de oportunidade."""

    product: Product
    opportunity_score: float
    highlight_reason: str


@dataclass(frozen=True)
class SearchCriteria:
    """Parâmetros de busca e filtros de proteção contra estorno/baixa conversão."""

    keyword: str
    profile: SearchProfile = SearchProfile.CUSTOM
    min_rating: float = 4.7
    min_sales: int = 50
    min_commission_rate: Decimal = Decimal("0.05")
    max_price: Decimal | None = None
    limit: int = 20

    @classmethod
    def from_profile(cls, keyword: str, profile: SearchProfile) -> "SearchCriteria":
        """Cria critérios otimizados conforme a taxa de devolução do nicho."""
        if profile == SearchProfile.GAMER:
            # Eletrônicos têm maior risco de defeito/RMA: exige nota alta (4.8+)
            return cls(
                keyword=keyword,
                profile=profile,
                min_rating=4.8,
                min_sales=100,
                min_commission_rate=Decimal("0.06"),
                max_price=Decimal("350.00"),
            )

        if profile == SearchProfile.HOME:
            # Casa e cozinha têm baixa devolução e compra por impulso até R$ 120
            return cls(
                keyword=keyword,
                profile=profile,
                min_rating=4.6,
                min_sales=50,
                min_commission_rate=Decimal("0.08"),
                max_price=Decimal("120.00"),
            )

        return cls(keyword=keyword, profile=SearchProfile.CUSTOM)
