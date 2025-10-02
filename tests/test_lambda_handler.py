import json
from sqs_to_email_lambda.lambda_handler import lambda_handler


def test_lambda_handler_happy_path(monkeypatch):
    # Patch processor to capture calls
    captured = {}

    class DummyProcessor:
        def process_event(self, event):
            captured['event'] = event
            return [{"index": 0, "status": "sent"}]

    monkeypatch.setattr("sqs_to_email_lambda.lambda_handler._processor", DummyProcessor())
    event = {"Records": [{"body": json.dumps({"type": "email", "target": {"recipients": [], "copy": [], "subject": "S"}})}]}
    res = lambda_handler(event, None)
    assert res["results"][0]["status"] == "sent"
    assert captured['event'] == event
