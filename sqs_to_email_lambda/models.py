from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Dict


@dataclass
class EmailTarget:
    recipients: List[str]
    copy: List[str]
    subject: str


@dataclass
class EmailMessage:
    type: str
    target: EmailTarget
    properties: List[Dict[str, Any]] = field(default_factory=list)
    body: str | None = None
    template: str | None = None

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "EmailMessage":
        target_data = data.get("target", {})
        target = EmailTarget(
            recipients=target_data.get("recipients", []) or [],
            copy=target_data.get("copy", []) or [],
            subject=target_data.get("subject", "(no-subject)"),
        )
        return EmailMessage(
            type=data.get("type", ""),
            target=target,
            properties=data.get("properties", []) or [],
            body=data.get("body"),
            template=data.get("template"),
        )
