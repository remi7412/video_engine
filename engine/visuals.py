"""Optional extensible AI image provider interface (manual local images always supported)."""

import os


class ImageProviderError(RuntimeError):
    """Raised when an external AI image provider is requested without configuration."""


class ImageProvider:
    """Base interface for optional AI image generation backends."""

    name: str = "local"

    def generate(self, prompt: str, output_path: str) -> str:
        raise NotImplementedError


class EnvGatedImageProvider(ImageProvider):
    """Example extensible provider stub requiring an explicit environment API key."""

    def __init__(self, provider_name: str, env_var: str) -> None:
        self.name = provider_name
        self.env_var = env_var

    def generate(self, prompt: str, output_path: str) -> str:
        api_key = os.environ.get(self.env_var, "").strip()
        if not api_key:
            raise ImageProviderError(
                f"AI image provider '{self.name}' requested, but {self.env_var} is not configured. "
                "Supply local PNG/JPG/WebP assets in scene 'src' instead."
            )
        raise ImageProviderError(
            f"Provider '{self.name}' generation transport is not enabled in Milestone 2; "
            "supply pre-generated PNG/JPG/WebP assets locally."
        )
