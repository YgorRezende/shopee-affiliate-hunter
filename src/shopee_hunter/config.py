from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações da aplicação carregadas de variáveis de ambiente ou .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    shopee_app_id: str = Field(default="")
    shopee_app_secret: SecretStr = Field(default=SecretStr(""))
    shopee_api_url: str = Field(
        default="https://open-api.affiliate.shopee.com.br/graphql"
    )
    request_timeout_seconds: float = Field(default=15.0, gt=0.0)
    default_output_dir: Path = Field(default=Path("output"))

    @property
    def has_shopee_credentials(self) -> bool:
        """Indica se as credenciais reais da Shopee estão preenchidas."""
        return bool(
            self.shopee_app_id.strip()
            and self.shopee_app_secret.get_secret_value().strip()
        )
