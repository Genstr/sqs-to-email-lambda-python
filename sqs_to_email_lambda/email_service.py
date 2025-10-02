from __future__ import annotations

import boto3
from botocore.exceptions import ClientError
from .logging_utils import get_logger
from .models import EmailMessage


class EmailService:
    def __init__(self, region: str, source_email: str, logger=None):
        self._region = region
        self._source_email = source_email
        self._logger = logger or get_logger(__name__)
        self._ses = boto3.client("ses", region_name=region)

    def send(self, message: EmailMessage, html_body: str) -> str | None:
        if not message.target.recipients:
            self._logger.warning("No recipients provided – skipping SES send.")
            return None
        try:
            response = self._ses.send_email(
                Source=self._source_email,
                Destination={
                    "ToAddresses": message.target.recipients,
                    "CcAddresses": message.target.copy,
                },
                Message={
                    "Subject": {"Data": message.target.subject, "Charset": "UTF-8"},
                    "Body": {"Html": {"Data": html_body, "Charset": "UTF-8"}},
                },
            )
            message_id = response.get("MessageId")
            self._logger.info("SES send success", extra={"message_id": message_id})
            return message_id
        except ClientError as e:
            self._logger.error("SES send failed", extra={"error": str(e)})
            return None
