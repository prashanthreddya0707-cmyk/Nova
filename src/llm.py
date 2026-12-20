import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_PROVIDERS = {
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "key_env": "OPENROUTER_API_KEY",
        "default_model": "meta-llama/llama-3.3-70b-instruct:free",
    },
    "nvidia": {
        "base_url": "https://integrate.api.nvidia.com/v1",
        "key_env": "NVIDIA_API_KEY",
        "default_model": "nvidia/nemotron-3.5-lightning-30b-a3b",
    },
}


def get_client() -> tuple[OpenAI, str]:
    provider = os.getenv("NOVA_PROVIDER", "openrouter").lower()
    if provider not in _PROVIDERS:
        raise RuntimeError(
            f"Unknown NOVA_PROVIDER '{provider}'. Use 'openrouter' or 'nvidia'."
        )
    cfg = _PROVIDERS[provider]
    api_key = os.getenv(cfg["key_env"])
    if not api_key:
        raise RuntimeError(
            f"Missing {cfg['key_env']}. Copy .env.example to .env and set it."
        )
    model = os.getenv("NOVA_MODEL", cfg["default_model"])
    client = OpenAI(api_key=api_key, base_url=cfg["base_url"])
    return client, model
