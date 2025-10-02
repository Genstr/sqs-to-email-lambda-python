import json
import pytest

from sqs_to_email_lambda.processor import SqsEmailProcessor
from sqs_to_email_lambda.email_service import EmailService
from sqs_to_email_lambda.config import Config


class DummyEmailService(EmailService):
    def __init__(self):
        self.sent = []

    def send(self, message, html_body):  # type: ignore[override]
        self.sent.append({
            "subject": message.target.subject,
            "recipients": message.target.recipients,
            "html": html_body,
        })
        return f"dummy-{len(self.sent)}"


def make_processor(email_service=None):
    return SqsEmailProcessor(config=Config.load(), email_service=email_service or DummyEmailService())


def test_processor_valid_message(sample_sqs_event):
    svc = DummyEmailService()
    proc = make_processor(svc)
    results = proc.process_event(sample_sqs_event)
    assert results[0]["status"] == "sent"
    assert len(svc.sent) == 1
    assert "<h1>Hello Subject</h1>" in svc.sent[0]["html"]


def test_processor_invalid_type(sample_valid_body):
    body = sample_valid_body.copy()
    body["type"] = "something_else"
    event = {"Records": [{"body": json.dumps(body)}]}
    proc = make_processor()
    res = proc.process_event(event)
    assert res[0]["status"] == "invalid"


def test_processor_invalid_json():
    event = {"Records": [{"body": "not-json"}]}
    proc = make_processor()
    res = proc.process_event(event)
    assert res[0]["status"] == "invalid"


def test_processor_continues_after_error(sample_valid_body):
    bad_record = {"body": "{"}  # malformed json
    good_record = {"body": json.dumps(sample_valid_body)}
    event = {"Records": [bad_record, good_record]}
    svc = DummyEmailService()
    proc = make_processor(svc)
    res = proc.process_event(event)
    assert res[0]["status"] == "invalid"
    assert res[1]["status"] == "sent"
    assert len(svc.sent) == 1
