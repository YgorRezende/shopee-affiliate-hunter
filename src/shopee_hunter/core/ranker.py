import math
from decimal import Decimal

from shopee_hunter.domain.models import Product, RankedProduct, SearchCriteria


def _passes_quality_filter(product: Product, criteria: SearchCriteria) -> bool:
    """Verifica se o produto atende aos critérios mínimos de segurança e conversão."""
    if not product.image_urls:
        return False
    if product.rating < criteria.min_rating:
        return False
    if product.sales_count < criteria.min_sales:
        return False
    if product.commission_rate < criteria.min_commission_rate:
        return False
    if criteria.max_price is not None and product.price > criteria.max_price:
        return False
    return True


def _calculate_score(product: Product) -> float:
    """Calcula a pontuação de oportunidade combinando lucro, vendas e reputação."""
    commission_value = float(product.estimated_commission)
    sales_factor = math.log10(product.sales_count + 1) * 4.0
    rating_factor = max(0.0, (product.rating - 4.0) * 10.0)

    raw_score = (
        (commission_value * 0.55) + (sales_factor * 0.30) + (rating_factor * 0.15)
    )
    return round(raw_score, 2)


def _build_highlight_reason(product: Product) -> str:
    """Gera um selo resumido explicando por que o produto se destacou."""
    reasons: list[str] = []

    if product.estimated_commission >= Decimal("12.00"):
        reasons.append(f"Alta comissão (R$ {product.estimated_commission})")
    if product.rating >= 4.9:
        reasons.append(f"Nota excelente ({product.rating:.1f}★)")
    if product.sales_count >= 1000:
        reasons.append(f"Alta demanda ({product.sales_count} vendas)")

    if not reasons:
        reasons.append(f"{len(product.image_urls)} fotos prontas p/ vídeo")

    return " | ".join(reasons)


def rank_products(
    products: list[Product],
    criteria: SearchCriteria,
) -> list[RankedProduct]:
    """Filtra, pontua e ordena os produtos do maior para o menor Opportunity Score."""
    ranked: list[RankedProduct] = []

    for product in products:
        if not _passes_quality_filter(product, criteria):
            continue

        score = _calculate_score(product)
        reason = _build_highlight_reason(product)
        ranked.append(
            RankedProduct(
                product=product,
                opportunity_score=score,
                highlight_reason=reason,
            )
        )

    ranked.sort(key=lambda item: item.opportunity_score, reverse=True)
    return ranked[: criteria.limit]
