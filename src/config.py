"""Configurações centrais do projeto e carregamento de variáveis de ambiente."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = BASE_DIR / "prompts"
EXEMPLOS_DIR = BASE_DIR / "dados" / "exemplos"
AVALIACAO_DIR = BASE_DIR / "avaliacao"

DEFAULT_MODEL = "qwen/qwen3.8-27b"
AVAILABLE_MODELS = [
    "qwen/qwen3.8-27b",
]
DEPRECATED_MODELS = {
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "meta-llama/llama-4-maverick-17b-128e-instruct",
}
# Limite documentado na Groq para qwen/qwen3.8-27b (3 imagens por requisição)
MAX_IMAGES_PER_REQUEST = 3


@dataclass(frozen=True)
class AppConfig:
    """Configuração carregada do ambiente (.env)."""

    groq_api_key: str
    groq_model: str
    prompt_version: str


def load_config() -> AppConfig:
    """Carrega variáveis do arquivo .env (se existir) e retorna AppConfig."""
    load_dotenv(BASE_DIR / ".env", override=False)
    modelo_env = os.getenv("GROQ_MODEL", "").strip()
    if not modelo_env or modelo_env in DEPRECATED_MODELS or "/" not in modelo_env:
        modelo_env = DEFAULT_MODEL

    return AppConfig(
        groq_api_key=os.getenv("GROQ_API_KEY", "").strip(),
        groq_model=modelo_env,
        prompt_version=os.getenv("PROMPT_VERSION", "v2").strip() or "v2",
    )
