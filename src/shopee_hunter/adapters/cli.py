import asyncio
from datetime import datetime
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from shopee_hunter.adapters.csv_exporter import CsvResultExporter
from shopee_hunter.adapters.image_generator import (
    build_search_folder,
    generate_product_assets,
)
from shopee_hunter.adapters.mock_shopee import MockShopeeProvider
from shopee_hunter.adapters.shopee_api import (
    ShopeeAffiliateClient,
    ShopeeApiError,
)
from shopee_hunter.config import Settings
from shopee_hunter.core.ranker import rank_products
from shopee_hunter.domain.models import (
    RankedProduct,
    SearchCriteria,
    SearchProfile,
)
from shopee_hunter.domain.ports import CatalogProvider

app = typer.Typer(
    name="hunter",
    help="Buscador e ranqueador de produtos para afiliados Shopee.",
    add_completion=False,
)
console = Console()


def _render_table(results: list[RankedProduct], profile: SearchProfile) -> None:
    """Exibe uma tabela formatada no terminal com os melhores produtos."""
    table = Table(
        title=f"Top Oportunidades Shopee — Perfil: {profile.value.upper()}",
        show_lines=True,
    )
    table.add_column("Rank", justify="center", style="bold cyan", width=6)
    table.add_column("Score", justify="right", style="bold green", width=8)
    table.add_column("Produto", style="white", max_width=42)
    table.add_column("Preço", justify="right", style="yellow", width=11)
    table.add_column("Comissão", justify="right", style="bold magenta", width=12)
    table.add_column("Nota / Vendas", justify="center", width=15)
    table.add_column("Destaque", style="cyan")

    for idx, item in enumerate(results, start=1):
        prod = item.product
        pct = f"{(prod.commission_rate * 100):.0f}%"
        table.add_row(
            f"#{idx}",
            f"{item.opportunity_score:.2f}",
            prod.title,
            f"R$ {prod.price:.2f}",
            f"R$ {prod.estimated_commission:.2f} ({pct})",
            f"{prod.rating:.1f}★ | {prod.sales_count}",
            item.highlight_reason,
        )

    console.print(table)


@app.command()
def hunt(
    keyword: Annotated[
        str,
        typer.Argument(help="Palavra-chave da busca (ex: 'mouse', 'cozinha')."),
    ],
    profile: Annotated[
        SearchProfile,
        typer.Option("--profile", "-p", help="Perfil: gamer, casa ou custom."),
    ] = SearchProfile.CUSTOM,
    mock: Annotated[
        bool,
        typer.Option("--mock", help="Usa o catálogo simulado offline."),
    ] = False,
    limit: Annotated[
        int,
        typer.Option("--limit", "-l", min=1, max=50, help="Limite no ranking."),
    ] = 10,
) -> None:
    """Busca, filtra, ranqueia produtos, exporta CSV e gera artes/prompts."""
    settings = Settings()
    base_criteria = SearchCriteria.from_profile(keyword=keyword, profile=profile)
    criteria = SearchCriteria(
        keyword=base_criteria.keyword,
        profile=base_criteria.profile,
        min_rating=base_criteria.min_rating,
        min_sales=base_criteria.min_sales,
        min_commission_rate=base_criteria.min_commission_rate,
        max_price=base_criteria.max_price,
        limit=limit,
    )

    provider: CatalogProvider
    if mock:
        console.print("[yellow]Modo Simulação (--mock) ativo.[/yellow]")
        provider = MockShopeeProvider()
    else:
        provider = ShopeeAffiliateClient(settings=settings)

    try:
        raw_products = asyncio.run(provider.search(criteria))
    except ShopeeApiError as exc:
        console.print(f"[bold red]Erro:[/bold red] {exc}")
        raise typer.Exit(code=1) from exc

    ranked = rank_products(raw_products, criteria)
    if not ranked:
        console.print(
            "[yellow]Nenhum produto passou nos filtros de qualidade.[/yellow]"
        )
        raise typer.Exit(code=0)

    _render_table(ranked, profile)

    search_folder = build_search_folder(
        base_dir=Path(settings.default_output_dir),
        keyword=keyword,
        with_timestamp=True,
    )

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"shopee_{profile.value}_{timestamp}.csv"
    output_path = search_folder / filename

    exporter = CsvResultExporter()
    saved_path = exporter.export(ranked, output_path)

    console.print("[cyan]Gerando artes e prompts para Google Flow...[/cyan]")
    for rank, item in enumerate(ranked, start=1):
        generate_product_assets(
            product=item.product,
            rank=rank,
            target_dir=search_folder,
            timeout=settings.request_timeout_seconds,
        )

    console.print(f"\n[bold green]Pasta da busca:[/bold green] {search_folder}")
    console.print(f"[bold green]Planilha exportada:[/bold green] {saved_path}")