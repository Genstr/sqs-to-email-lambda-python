from __future__ import annotations

import json
from typing import Any, Dict, List

from .exceptions import InvalidMessageFormat
from .logging_utils import get_logger
from .models import EmailMessage
from .template_renderer import SimpleVelocityRenderer
from .email_service import EmailService
from .config import Config


class SqsEmailProcessor:
    def __init__(self, config: Config | None = None, renderer: SimpleVelocityRenderer | None = None,
                 email_service: EmailService | None = None, logger=None):
        self._config = config or Config.load()
        self._renderer = renderer or SimpleVelocityRenderer()
        self._logger = logger or get_logger(__name__)
        self._email_service = email_service or EmailService(
            region=self._config.region,
            source_email=self._config.source_email,
            logger=self._logger,
        )

    def process_event(self, event: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process the AWS Lambda SQS event structure.

        Returns a list of result dicts for each record with status information.
        """
        records = event.get("Records", []) or []
        results: List[Dict[str, Any]] = []
        for idx, record in enumerate(records):
            body = record.get("body", "")
            self._logger.info("Processing record", extra={"index": idx})
            try:
                parsed = json.loads(body)
                msg = EmailMessage.from_dict(parsed)
                if msg.type != "email":
                    raise InvalidMessageFormat("Unsupported type", {"type": msg.type})
                html_body = self._render_body(msg)
                message_id = self._email_service.send(msg, html_body)
                results.append({"index": idx, "status": "sent", "message_id": message_id})
            except (json.JSONDecodeError, InvalidMessageFormat) as e:
                self._logger.error("Invalid message format", extra={"error": str(e), "body": body})
                results.append({"index": idx, "status": "invalid"})
            except Exception as e:  # noqa: BLE001
                # Log unexpected errors but continue processing
                self._logger.error("Unexpected error", extra={"error": str(e)})
                results.append({"index": idx, "status": "error"})
        return results

    def _render_body(self, message: EmailMessage) -> str:
        template = message.template or self._config.default_template
        context = {
            "subject": message.target.subject,
            "properties": message.properties,
            "body": message.body,
        }
        return self._renderer.render(template, context)
