import asyncio
import json
import time
from decimal import Decimal
from typing import Any

import httpx

from shopee_hunter.config import Settings
from shopee_hunter.core.security import build_shopee_auth_header
from shopee_hunter.domain.models import Product, SearchCriteria


class ShopeeApiError(RuntimeError):
    """Erro de comunicação ou autenticação com a Shopee Affiliate Open API."""


class ShopeeAffiliateClient:
    """Conector oficial para a API GraphQL de Afiliados da Shopee."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def search(self, criteria: SearchCriteria) -> list[Product]:
        """Consulta ofertas na Shopee Open API com assinatura SHA-256 e retry."""
        if not self._settings.has_shopee_credentials:
            raise ShopeeApiError(
                "Credenciais da Shopee ausentes no .env. "
                "Configure SHOPEE_APP_ID e SHOPEE_APP_SECRET ou use --mock."
            )

        query = """
        query ProductOfferSearch($keyword: String, $limit: Int) {
            productOfferV2(keyword: $keyword, limit: $limit) {
                nodes {
                    itemId
                    productName
                    priceMin
                    commissionRate
                    ratingStar
                    sales
                    offerLink
                    imageUrl
                }
            }
        }
        """
        body_dict: dict[str, Any] = {
            "query": " ".join(query.split()),
            "variables": {
                "keyword": criteria.keyword,
                "limit": min(criteria.limit * 2, 50),
            },
        }
        payload = json.dumps(body_dict, separators=(",", ":"), ensure_ascii=False)

        last_errors: Any = None
        async with httpx.AsyncClient(
            timeout=self._settings.request_timeout_seconds
        ) as client:
            for attempt in range(1, 4):
                timestamp = int(time.time())
                auth_header = build_shopee_auth_header(
                    app_id=self._settings.shopee_app_id,
                    app_secret=self._settings.shopee_app_secret.get_secret_value(),
                    payload=payload,
                    timestamp=timestamp,
                )
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": auth_header,
                }

                try:
                    response = await client.post(
                        self._settings.shopee_api_url,
                        content=payload.encode("utf-8"),
                        headers=headers,
                    )
                    response.raise_for_status()
                except httpx.HTTPError as exc:
                    if attempt == 3:
                        raise ShopeeApiError(
                            f"Falha HTTP ao consultar Shopee: {exc}"
                        ) from exc
                    await asyncio.sleep(1.5 * attempt)
                    continue

                data: dict[str, Any] = response.json()
                if "errors" not in data:
                    nodes: list[dict[str, Any]] = (
                        data.get("data", {})
                        .get("productOfferV2", {})
                        .get("nodes", [])
                    )
                    return [self._parse_node(node) for node in nodes]

                last_errors = data["errors"]
                is_system_error = any(
                    err.get("extensions", {}).get("code") == 10000
                    for err in last_errors
                    if isinstance(err, dict)
                )
                if is_system_error and attempt < 3:
                    await asyncio.sleep(1.5 * attempt)
                    continue

                raise ShopeeApiError(
                    f"Erro GraphQL retornado pela Shopee: {last_errors}"
                )

        raise ShopeeApiError(f"Erro GraphQL retornado pela Shopee: {last_errors}")

    @staticmethod
    def _parse_node(node: dict[str, Any]) -> Product:
        """Converte um nó JSON da Shopee no modelo imutável Product."""
        image_url = str(node.get("imageUrl") or "").strip()
        images = (image_url,) if image_url else ()

        return Product(
            external_id=str(node.get("itemId", "")),
            title=str(node.get("productName", "Sem título")),
            price=Decimal(str(node.get("priceMin", "0"))),
            commission_rate=Decimal(str(node.get("commissionRate", "0"))),
            rating=float(node.get("ratingStar", 0.0)),
            sales_count=int(node.get("sales", 0)),
            product_url=str(node.get("offerLink", "")),
            image_urls=images,
        )