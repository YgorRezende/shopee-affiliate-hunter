from decimal import Decimal
from pathlib import Path

from shopee_hunter.adapters.csv_exporter import CsvResultExporter
from shopee_hunter.core.ranker import rank_products
from shopee_hunter.core.security import (
    build_shopee_signature,
    sanitize_csv_cell,
    verify_signature_constant_time,
)
from shopee_hunter.domain.models import Product, SearchCriteria, SearchProfile


def _make_product(
    *,
    external_id: str = "P1",
    title: str = "Produto Teste",
    price: str = "100.00",
    commission_rate: str = "0.10",
    rating: float = 4.9,
    sales_count: int = 500,
    image_urls: tuple[str, ...] = ("https://cf.shopee.com.br/file/img1.jpg",),
) -> Product:
    return Product(
        external_id=external_id,
        title=title,
        price=Decimal(price),
        commission_rate=Decimal(commission_rate),
        rating=rating,
        sales_count=sales_count,
        product_url="https://shopee.com.br/item/1",
        image_urls=image_urls,
    )


def test_gamer_profile_blocks_low_rating() -> None:
    """Perfil Gamer exige nota >= 4.8 para mitigar risco de defeito."""
    criteria = SearchCriteria.from_profile("mouse", SearchProfile.GAMER)
    good_mouse = _make_product(external_id="G1", rating=4.9, sales_count=300)
    risky_mouse = _make_product(external_id="G2", rating=4.6, sales_count=1000)

    ranked = rank_products([good_mouse, risky_mouse], criteria)

    assert len(ranked) == 1
    assert ranked[0].product.external_id == "G1"


def test_home_profile_blocks_items_without_images_or_over_budget() -> None:
    """Perfil Casa exige fotos para vídeo e teto de R$ 120,00."""
    criteria = SearchCriteria.from_profile("cozinha", SearchProfile.HOME)
    ideal_item = _make_product(
        external_id="H1", price="59.90", commission_rate="0.12", rating=4.7
    )
    no_photo = _make_product(external_id="H2", image_urls=())
    too_expensive = _make_product(external_id="H3", price="199.00")

    ranked = rank_products([ideal_item, no_photo, too_expensive], criteria)

    assert len(ranked) == 1
    assert ranked[0].product.external_id == "H1"


def test_shopee_sha256_signature_is_deterministic() -> None:
    """Valida a assinatura SHA-256 conforme especificação da Shopee."""
    sig1 = build_shopee_signature("12345", "secreto", '{"query":"test"}', 1700000000)
    sig2 = build_shopee_signature("12345", "secreto", '{"query":"test"}', 1700000000)

    assert len(sig1) == 64
    assert verify_signature_constant_time(sig1, sig2) is True


def test_csv_exporter_neutralizes_formula_injection(tmp_path: Path) -> None:
    """Garante que títulos começando com '=' ou '+' sejam neutralizados."""
    assert sanitize_csv_cell("=CMD|' /C calc'!A0") == "'=CMD|' /C calc'!A0"
    assert sanitize_csv_cell("Produto Normal") == "Produto Normal"

    criteria = SearchCriteria.from_profile("casa", SearchProfile.HOME)
    malicious_prod = _make_product(
        title="=SUM(1,2) Kit Potes",
        price="49.90",
        commission_rate="0.10",
        rating=4.8,
    )
    ranked = rank_products([malicious_prod], criteria)

    out_file = tmp_path / "export_test.csv"
    CsvResultExporter().export(ranked, out_file)

    content = out_file.read_text(encoding="utf-8-sig")
    assert "'=SUM(1,2) Kit Potes" in content
