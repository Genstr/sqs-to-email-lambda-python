import json
import os
import pytest
from moto import mock_aws
import boto3

os.environ.setdefault("SOURCE_EMAIL", "no-reply@example.com")
os.environ.setdefault("AWS_REGION", "us-east-1")


@pytest.fixture()
def sample_valid_body():
    return {
        "type": "email",
        "target": {
            "recipients": ["user1@example.com"],
            "copy": ["cc@example.com"],
            "subject": "Hello Subject",
        },
        "properties": [
            {"Key1": "Val1"},
            {"Key2": "Val2"},
        ],
        "body": "Optional body text",
    }


@pytest.fixture()
def sample_sqs_event(sample_valid_body):
    return {
        "Records": [
            {"body": json.dumps(sample_valid_body)}
        ]
    }


@pytest.fixture()
def ses_mock():
    with mock_aws():
        ses = boto3.client("ses", region_name=os.getenv("AWS_REGION", "us-east-1"))
        # Verify emails to allow sending in moto
        for address in ["no-reply@example.com", "user1@example.com", "cc@example.com", "user2@example.com"]:
            ses.verify_email_identity(EmailAddress=address)
        yield ses
