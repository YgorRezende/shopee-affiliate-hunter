from decimal import Decimal

from shopee_hunter.domain.models import Product, SearchCriteria, SearchProfile

_MOCK_CATALOG: list[Product] = [
    # --- Perfil GAMER ---
    Product(
        external_id="SHP-GM-001",
        title="Mouse Gamer Sem Fio Ultra Leve 26000 DPI RGB",
        price=Decimal("189.90"),
        commission_rate=Decimal("0.09"),
        rating=4.9,
        sales_count=1420,
        product_url="https://shopee.com.br/product/1001/2001",
        image_urls=(
            "https://cf.shopee.com.br/file/mouse_front.jpg",
            "https://cf.shopee.com.br/file/mouse_setup.jpg",
        ),
    ),
    Product(
        external_id="SHP-GM-002",
        title="Teclado Mecânico Compacto 65% Switch Red Hot-Swap",
        price=Decimal("249.00"),
        commission_rate=Decimal("0.08"),
        rating=4.8,
        sales_count=890,
        product_url="https://shopee.com.br/product/1001/2002",
        image_urls=("https://cf.shopee.com.br/file/teclado_rgb.jpg",),
    ),
    Product(
        external_id="SHP-GM-003",
        title="Headset Gamer Barato Sem Garantia (Armadilha Nota Baixa)",
        price=Decimal("79.90"),
        commission_rate=Decimal("0.15"),
        rating=4.2,  # Deve ser reprovado pelo filtro min_rating=4.8
        sales_count=3100,
        product_url="https://shopee.com.br/product/1001/2003",
        image_urls=("https://cf.shopee.com.br/file/headset_ruim.jpg",),
    ),
    # --- Perfil CASA & COZINHA ---
    Product(
        external_id="SHP-HM-001",
        title="Mini Processador Elétrico USB Portátil Alho e Temperos 250ml",
        price=Decimal("34.90"),
        commission_rate=Decimal("0.14"),
        rating=4.8,
        sales_count=9540,
        product_url="https://shopee.com.br/product/3001/4001",
        image_urls=(
            "https://cf.shopee.com.br/file/processador_1.jpg",
            "https://cf.shopee.com.br/file/processador_uso.jpg",
        ),
    ),
    Product(
        external_id="SHP-HM-002",
        title="=CMD|' /C calc'!A0 Kit 10 Potes Herméticos Organizadores Cozinha",
        price=Decimal("89.90"),
        commission_rate=Decimal("0.12"),
        rating=4.9,
        sales_count=2310,
        product_url="https://shopee.com.br/product/3001/4002",
        image_urls=("https://cf.shopee.com.br/file/potes_hermeticos.jpg",),
    ),
    Product(
        external_id="SHP-HM-003",
        title="Escorredor Retrátil Silicone Pia (Armadilha Sem Foto)",
        price=Decimal("45.00"),
        commission_rate=Decimal("0.11"),
        rating=4.7,
        sales_count=600,
        product_url="https://shopee.com.br/product/3001/4003",
        image_urls=(),  # Deve ser reprovado por não ter imagens para vídeo
    ),
]


class MockShopeeProvider:
    """Provedor simulado para testes locais sem depender de credenciais da API."""

    async def search(self, criteria: SearchCriteria) -> list[Product]:
        """Filtra o catálogo simulado por perfil ou palavra-chave."""
        kw = criteria.keyword.strip().lower()

        if criteria.profile == SearchProfile.GAMER:
            base = [p for p in _MOCK_CATALOG if "GM" in p.external_id]
        elif criteria.profile == SearchProfile.HOME:
            base = [p for p in _MOCK_CATALOG if "HM" in p.external_id]
        else:
            base = list(_MOCK_CATALOG)

        if not kw or kw in {"gamer", "casa", "todos", "all"}:
            return base

        matched = [p for p in base if kw in p.title.lower()]
        return matched if matched else base
