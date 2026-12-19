from __future__ import annotations

import re
import textwrap
from datetime import datetime
from io import BytesIO
from pathlib import Path

import httpx
from PIL import Image, ImageDraw, ImageFont, ImageOps

from shopee_hunter.domain.models import Product

BG_COLOR = (255, 245, 242)
ACCENT_COLOR = (238, 77, 45)
DARK_TEXT = (30, 30, 30)
WHITE = (255, 255, 255)


def safe_slug(text: str, max_len: int = 40) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", text.strip().lower()).strip("_")
    return (cleaned or "busca")[:max_len]


def build_search_folder(base_dir: Path, keyword: str, with_timestamp: bool = True) -> Path:
    """Cria uma pasta dentro de output com o nome da busca (ex.: output/controle_de_ps4_20261218_215400)."""
    slug = safe_slug(keyword, max_len=40)
    folder_name = f"{slug}_{datetime.now().strftime('%Y%m%d_%H%M%S')}" if with_timestamp else slug
    folder = base_dir / folder_name
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["arialbd.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf"]
        if bold
        else ["arial.ttf", "segoeui.ttf", "DejaVuSans.ttf"]
    )
    for font_name in candidates:
        try:
            return ImageFont.truetype(font_name, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def build_google_flow_prompt(product: Product) -> str:
    """Gera um prompt otimizado para animar a foto original do produto no Google Flow."""
    title = product.title.strip()
    return (
        f"Commercial vertical product video (9:16) showcasing '{title}'. "
        "Keep the exact product design, colors, and details faithful to the reference image. "
        "Smooth cinematic slow push-in camera movement with gentle studio lighting reflections "
        "and a clean, modern soft-focus background. Subtle floating dust particles catching light, "
        "crisp 4K e-commerce showcase aesthetic, natural realistic motion, no text overlays, "
        "no watermarks, no distorted logos."
    )


def download_product_image(url: str, timeout: float = 15.0) -> bytes | None:
    if not url:
        return None
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()
            return response.content
    except httpx.HTTPError:
        return None


def generate_product_assets(
    product: Product,
    rank: int,
    target_dir: Path,
    timeout: float = 15.0,
) -> dict[str, str]:
    """Salva a imagem original, a arte 1080x1080 e o prompt do Google Flow dentro de target_dir."""
    target_dir.mkdir(parents=True, exist_ok=True)

    slug = f"{rank:02d}_{safe_slug(product.external_id, max_len=25)}"
    original_path = target_dir / f"{slug}_original.jpg"
    card_path = target_dir / f"{slug}_card.png"
    prompt_path = target_dir / f"{slug}_flow_prompt.txt"

    prompt_text = build_google_flow_prompt(product)
    prompt_path.write_text(prompt_text, encoding="utf-8")

    raw_bytes = download_product_image(
        product.image_urls[0] if product.image_urls else "",
        timeout=timeout,
    )
    if not raw_bytes:
        return {
            "original_image": "",
            "card_image": "",
            "flow_prompt_file": str(prompt_path),
            "flow_prompt": prompt_text,
        }

    product_img = Image.open(BytesIO(raw_bytes)).convert("RGB")
    product_img.save(original_path, format="JPEG", quality=95)

    canvas = Image.new("RGB", (1080, 1080), BG_COLOR)
    draw = ImageDraw.Draw(canvas)

    draw.rectangle([(0, 0), (1080, 110)], fill=ACCENT_COLOR)
    header_font = _load_font(42, bold=True)
    draw.text((540, 55), f"ACHADINHO #{rank} DA SHOPEE", font=header_font, fill=WHITE, anchor="mm")

    draw.rounded_rectangle([(190, 145), (890, 745)], radius=24, fill=WHITE)
    fitted = ImageOps.contain(product_img, (660, 560), method=Image.Resampling.LANCZOS)
    paste_x = 540 - (fitted.width // 2)
    paste_y = 445 - (fitted.height // 2)
    canvas.paste(fitted, (paste_x, paste_y))

    title_font = _load_font(34, bold=True)
    wrapped_title = textwrap.wrap(product.title.strip(), width=40)[:2]
    y_text = 775
    for line in wrapped_title:
        draw.text((540, y_text), line, font=title_font, fill=DARK_TEXT, anchor="mt")
        y_text += 44

    price_text = f"R$ {product.price:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    price_font = _load_font(64, bold=True)
    rating_font = _load_font(30, bold=False)

    draw.text((340, 915), price_text, font=price_font, fill=ACCENT_COLOR, anchor="mm")
    draw.text(
        (760, 915),
        f"Nota {product.rating:.1f}  |  {product.sales_count} vendidos",
        font=rating_font,
        fill=DARK_TEXT,
        anchor="mm",
    )

    draw.rounded_rectangle([(240, 975), (840, 1045)], radius=35, fill=ACCENT_COLOR)
    cta_font = _load_font(32, bold=True)
    draw.text((540, 1010), "LINK DE OFERTA NA DESCRICAO", font=cta_font, fill=WHITE, anchor="mm")

    canvas.save(card_path, format="PNG")

    return {
        "original_image": str(original_path),
        "card_image": str(card_path),
        "flow_prompt_file": str(prompt_path),
        "flow_prompt": prompt_text,
    }