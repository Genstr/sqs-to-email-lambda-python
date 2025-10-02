import json
import os
from sqs_to_email_lambda.processor import SqsEmailProcessor
from sqs_to_email_lambda.config import Config
from sqs_to_email_lambda.template_renderer import SimpleVelocityRenderer
from sqs_to_email_lambda.email_service import EmailService


def test_integration_send_email(sample_valid_body, ses_mock):
    # Use real EmailService with moto backend
    config = Config.load()
    svc = EmailService(region=config.region, source_email=os.getenv("SOURCE_EMAIL"))
    processor = SqsEmailProcessor(config=config, renderer=SimpleVelocityRenderer(), email_service=svc)
    event = {"Records": [{"body": json.dumps(sample_valid_body)}]}
    res = processor.process_event(event)
    assert res[0]["status"] == "sent"
    # Moto stores sent messages internally; absence of exception implies success


def test_integration_invalid_then_valid(sample_valid_body, ses_mock):
    bad = {"body": "not-json"}
    good = {"body": json.dumps(sample_valid_body)}
    event = {"Records": [bad, good]}
    processor = SqsEmailProcessor()
    res = processor.process_event(event)
    assert res[0]["status"] == "invalid"
    assert res[1]["status"] == "sent"