import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv(Path(__file__).parent / ".env")


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    api_key: str
    model: str
    base_url: str

    @property
    def configured(self) -> bool:
        return bool(self.api_key and self.model)


def create_provider(
    name: str,
    prefix: str,
    base_url: str
) -> ProviderConfig:

    return ProviderConfig(
        name=name,
        api_key=os.getenv(
            f"{prefix}_API_KEY", ""
        ),
        model=os.getenv(
            f"{prefix}_MODEL", ""
        ),
        base_url=base_url
    )


PROVIDERS = {
    "nvidia": create_provider(
        "NVIDIA",
        "NVIDIA",
        "https://integrate.api.nvidia.com/v1"
    ),

    "gemini": create_provider(
        "Gemini",
        "GEMINI",
        "https://generativelanguage.googleapis.com/v1beta/openai"
    ),

    "grok": create_provider(
        "Grok",
        "XAI",
        "https://api.x.ai/v1"
    ),

    "deepseek": create_provider(
        "DeepSeek",
        "DEEPSEEK",
        "https://api.deepseek.com/v1"
    ),

    "openai": create_provider(
        "ChatGPT",
        "OPENAI",
        "https://api.openai.com/v1"
    ),

    "claude": create_provider(
        "Claude",
        "ANTHROPIC",
        "https://api.anthropic.com/v1"
    ),

    "perplexity": create_provider(
        "Perplexity",
        "PERPLEXITY",
        "https://api.perplexity.ai"
    )
}


REQUEST_TIMEOUT = int(
    os.getenv("SAKHI_REQUEST_TIMEOUT", "60")
)

MAX_OUTPUT_TOKENS = int(
    os.getenv("SAKHI_MAX_OUTPUT_TOKENS", "1024")
)