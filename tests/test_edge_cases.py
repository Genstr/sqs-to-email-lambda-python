import json
import types
import boto3
import pytest

from sqs_to_email_lambda.models import EmailMessage
from sqs_to_email_lambda.template_renderer import SimpleVelocityRenderer
from sqs_to_email_lambda.email_service import EmailService
from sqs_to_email_lambda.processor import SqsEmailProcessor
from sqs_to_email_lambda.config import Config


def test_email_message_from_dict_defaults():
    data = {"type": "email", "target": {}}
    m = EmailMessage.from_dict(data)
    assert m.target.subject == "(no-subject)"
    assert m.target.recipients == []
    assert m.properties == []


def test_renderer_empty_properties():
    tpl = "<h1>$subject</h1>\n<ul>\n#foreach( $item in $properties )\n<li>$item</li>\n#end\n</ul>"
    out = SimpleVelocityRenderer().render(tpl, {"subject": "S", "properties": []})
    # Ensure no dangling $item and subject replaced
    assert "$item" not in out
    assert "<h1>S</h1>" in out


def test_email_service_no_recipients(monkeypatch):
    calls = {}

    def fake_client(name, region_name=None):  # noqa: ARG001
        class FakeSes:
            def send_email(self, **kwargs):  # noqa: D401
                calls['called'] = True
                return {"MessageId": "123"}
        return FakeSes()

    monkeypatch.setattr("boto3.client", fake_client)
    svc = EmailService(region="us-east-1", source_email="src@example.com")
    # Build message with no recipients
    msg = EmailMessage.from_dict({
        "type": "email",
        "target": {"recipients": [], "copy": [], "subject": "Sub"},
        "properties": []
    })
    mid = svc.send(msg, "<h1>X</h1>")
    assert mid is None
    assert 'called' not in calls  # SES should not be invoked


def test_processor_empty_event():
    proc = SqsEmailProcessor()
    res = proc.process_event({"Records": []})
    assert res == []


def test_processor_multiple_records(sample_valid_body):
    event = {"Records": [
        {"body": json.dumps(sample_valid_body)},
        {"body": "not-json"},
        {"body": json.dumps({"type": "email", "target": {"recipients": ["x@example.com"], "copy": [], "subject": "S"}, "properties": []})}
    ]}
    proc = SqsEmailProcessor()
    res = proc.process_event(event)
    assert [r['status'] for r in res] == ['sent', 'invalid', 'sent']
