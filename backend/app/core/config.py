from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "local"
    enable_live_actions: bool = False
    workspace: str = "/workspace"
    database_url: str = "sqlite:///./automadev.db"
    prometheus_url: str = "http://prometheus:9090"
    grafana_url: str = "http://grafana:3000"
    loki_url: str = "http://loki:3100"
    github_org: str = "example-org"
    aws_region: str = "us-east-1"
    default_cluster_name: str = "automadev-dev"
    allowed_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]


@lru_cache
def get_settings() -> Settings:
    return Settings(
        environment=_env("AUTOMADEV_ENV", "local"),
        enable_live_actions=_env("AUTOMADEV_ENABLE_LIVE_ACTIONS", "false").lower() == "true",
        workspace=_env("AUTOMADEV_WORKSPACE", "/workspace"),
        database_url=_env("DATABASE_URL", "sqlite:///./automadev.db"),
        prometheus_url=_env("PROMETHEUS_URL", "http://prometheus:9090"),
        grafana_url=_env("GRAFANA_URL", "http://grafana:3000"),
        loki_url=_env("LOKI_URL", "http://loki:3100"),
        github_org=_env("GITHUB_ORG", "example-org"),
        aws_region=_env("AWS_REGION", "us-east-1"),
        default_cluster_name=_env("DEFAULT_CLUSTER_NAME", "automadev-dev"),
    )


def _env(name: str, default: str) -> str:
    import os

    return os.getenv(name, default)


settings = get_settings()
