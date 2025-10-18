import os
import json
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv
from typing import Dict, List, Optional
from copy import deepcopy

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.json"


def _load_json_config() -> dict:
    if not CONFIG_PATH.exists():
        return {}

    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def _apply_json_config(config: dict):
    server_config = config.get("server", {})
    api_config = config.get("api", {})

    if server_config:
        os.environ.setdefault("HOST", str(server_config.get("host", "0.0.0.0")))
        os.environ.setdefault("PORT", str(server_config.get("port", "8001")))
        os.environ.setdefault("DEBUG", str(server_config.get("debug", False)))
        os.environ.setdefault("WORKERS", str(server_config.get("workers", 1)))
        os.environ.setdefault("LOG_LEVEL", str(server_config.get("log_level", "INFO")))

    if api_config:
        os.environ.setdefault("PROXY_URL", str(api_config.get("proxy_url", "https://chat.z.ai")))
        os.environ.setdefault("REQUEST_TIMEOUT", str(api_config.get("request_timeout", 300)))


load_dotenv()

default_config = _load_json_config()
_apply_json_config(default_config)

JSON_ALLOWED_MODELS = default_config.get("models", {}).get("allowed")
JSON_MODELS_MAPPING = default_config.get("models", {}).get("mapping")


class Settings(BaseSettings):
    # Server settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8001"))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    WORKERS: int = int(os.getenv("WORKERS", "1"))
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    # API settings
    PROXY_URL: str = os.getenv("PROXY_URL", "https://chat.z.ai")
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", "300"))

    # Headers
    HEADERS: Dict[str, str] = {
        "Accept": "*/*",
        "Accept-Language": "zh-CN",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Content-Type": "application/json",
        "Origin": "https://chat.z.ai",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "X-FE-Version": "prod-fe-1.0.95",
    }

    ALLOWED_MODELS: List[Dict[str, str]] = JSON_ALLOWED_MODELS or [
        {"id": "glm-4.6", "name": "GLM-4.6"},
        {"id": "glm-4.5V", "name": "GLM-4.5V"},
        {"id": "glm-4.5", "name": "GLM-4.5"},
        {"id": "glm-4.6-search", "name": "GLM-4.6-SEARCH"},
        {"id": "glm-4.6-advanced-search", "name": "GLM-4.6-ADVANCED-SEARCH"},
        {"id": "glm-4.6-nothinking", "name": "GLM-4.6-NOTHINKING"},
    ]

    MODELS_MAPPING: Dict[str, str] = JSON_MODELS_MAPPING or {
        "glm-4.6": "GLM-4-6-API-V1",
        "glm-4.6-nothinking": "GLM-4-6-API-V1",
        "glm-4.6-search": "GLM-4-6-API-V1",
        "glm-4.6-advanced-search": "GLM-4-6-API-V1",
        "glm-4.5V": "glm-4.5v",
        "glm-4.5": "0727-360B-API",
    }

    def build_headers(self, access_token: str, signature: Optional[str] = None) -> Dict[str, str]:
        headers = deepcopy(self.HEADERS)
        headers["Authorization"] = f"Bearer {access_token}"
        if signature:
            headers["X-Signature"] = signature
        return headers

    def map_model(self, model: str) -> str:
        mapped = self.MODELS_MAPPING.get(model)
        if not mapped:
            raise ValueError(f"Model mapping not found for '{model}'")
        return mapped

    class Config:
        env_file = ".env"
        case_sensitive = True


_settings = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
