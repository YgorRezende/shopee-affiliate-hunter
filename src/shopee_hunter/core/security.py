import hashlib
import hmac

_DANGEROUS_CSV_PREFIXES: tuple[str, ...] = ("=", "+", "-", "@", "\t", "\r")


def build_shopee_signature(
    app_id: str,
    app_secret: str,
    payload: str,
    timestamp: int,
) -> str:
    """Gera a assinatura SHA-256 exigida pela Shopee Affiliate Open API.

    Fórmula oficial: SHA256(AppId + Timestamp + Payload + AppSecret)
    """
    raw_factor = f"{app_id}{timestamp}{payload}{app_secret}"
    return hashlib.sha256(raw_factor.encode("utf-8")).hexdigest()


def build_shopee_auth_header(
    app_id: str,
    app_secret: str,
    payload: str,
    timestamp: int,
) -> str:
    """Monta o valor completo do cabeçalho HTTP Authorization da Shopee."""
    signature = build_shopee_signature(
        app_id=app_id,
        app_secret=app_secret,
        payload=payload,
        timestamp=timestamp,
    )
    return f"SHA256 Credential={app_id}, Timestamp={timestamp}, Signature={signature}"


def verify_signature_constant_time(expected: str, provided: str) -> bool:
    """Compara duas assinaturas em tempo constante para mitigar timing attacks."""
    return hmac.compare_digest(
        expected.encode("utf-8"),
        provided.encode("utf-8"),
    )


def sanitize_csv_cell(value: object) -> str:
    """Neutraliza fórmulas maliciosas (CSV / Formula Injection) em células."""
    text = str(value)
    if text.startswith(_DANGEROUS_CSV_PREFIXES):
        return f"'{text}"
    return text
