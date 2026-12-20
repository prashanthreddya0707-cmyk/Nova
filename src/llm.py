import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

_PROVIDERS = {
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "key_env": "OPENROUTER_API_KEY",
        # Free-tier models come and go; override with NOVA_MODELS (comma-separated)
        # once you've checked https://openrouter.ai/models?q=free for what's current.
        "default_models": ["prime-intellect/intellect-4:free"],
    },
    "nvidia": {
        "base_url": "https://integrate.api.nvidia.com/v1",
        "key_env": "NVIDIA_API_KEY",
        "default_models": ["nvidia/nemotron-3.5-lightning-30b-a3b"],
    },
}


def get_client() -> tuple[OpenAI, list[str]]:
    """Returns (client, models) where models is an ordered fallback list.

    Set NOVA_MODELS (comma-separated) to try several free models in order,
    falling back to the next one on a 429 (rate limited) or 404 (model no
    longer free/available). Set NOVA_MODEL for a single model instead.
    """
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

    models_env = os.getenv("NOVA_MODELS")
    if models_env:
        models = [m.strip() for m in models_env.split(",") if m.strip()]
    else:
        single = os.getenv("NOVA_MODEL")
        models = [single] if single else list(cfg["default_models"])

    client = OpenAI(api_key=api_key, base_url=cfg["base_url"])
    return client, models
