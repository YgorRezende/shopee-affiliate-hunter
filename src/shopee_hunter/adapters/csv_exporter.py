import csv
from pathlib import Path

from shopee_hunter.core.security import sanitize_csv_cell
from shopee_hunter.domain.models import RankedProduct


class CsvResultExporter:
    """Exporta produtos ranqueados para CSV seguro contra Formula Injection."""

    def export(self, results: list[RankedProduct], destination: Path) -> Path:
        """Grava os resultados no destino e retorna o caminho final do arquivo."""
        destination.parent.mkdir(parents=True, exist_ok=True)

        headers = [
            "Rank",
            "Score",
            "ID_Produto",
            "Titulo",
            "Preco_BRL",
            "Comissao_Pct",
            "Ganho_Estimado_BRL",
            "Nota",
            "Vendas",
            "Destaque",
            "Link_Produto",
            "Imagens_Para_Video",
        ]

        with destination.open(mode="w", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file, delimiter=";")
            writer.writerow(headers)

            for index, item in enumerate(results, start=1):
                prod = item.product
                commission_pct = f"{(prod.commission_rate * 100):.1f}%"
                images_joined = " | ".join(prod.image_urls)

                writer.writerow(
                    [
                        index,
                        f"{item.opportunity_score:.2f}",
                        sanitize_csv_cell(prod.external_id),
                        sanitize_csv_cell(prod.title),
                        f"{prod.price:.2f}",
                        commission_pct,
                        f"{prod.estimated_commission:.2f}",
                        f"{prod.rating:.1f}",
                        prod.sales_count,
                        sanitize_csv_cell(item.highlight_reason),
                        prod.product_url,
                        images_joined,
                    ]
                )

        return destination
