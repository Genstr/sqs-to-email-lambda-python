from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    region: str = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-east-1"))
    source_email: str = os.getenv("SOURCE_EMAIL", "no-reply@example.com")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    default_template: str = (
        "<h1>$subject</h1>\n"
        "<ul>\n"
        "#foreach( $item in $properties )\n"
        "<li>$item</li>\n"
        "#end\n"
        "</ul>"
    )

    @staticmethod
    def load() -> "Config":  # noqa: D401
        """Load config from environment (already evaluated by dataclass defaults)."""
        return Config()
