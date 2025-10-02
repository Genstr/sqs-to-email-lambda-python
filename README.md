# SQS to Email Lambda (Python)

Processes SQS events carrying email instructions and sends emails via Amazon SES using a simple Velocity-style template.

## Features
- Accepts AWS SQS event batch (Lambda trigger)
- Validates minimal schema (type == "email")
- Renders HTML body from a Velocity-like template (supports `$subject` and a `#foreach( $item in $properties ) ... #end` loop)
- Sends email via Amazon SES
- Logs significant steps to CloudWatch Logs
- Continues processing remaining records even if some are invalid
- OOP design (processor, renderer, email service)
- Unit + integration tests (>80% coverage)
- Packaging scripts for deployment artifact

## Message JSON Body Format
```
{
  "type": "email",
  "target": {
    "recipients": ["user@example.com"],
    "copy": ["cc@example.com"],
    "subject": "Subject"
  },
  "properties": [ {"Key": "Value"} ],
  "body": "Optional body text",
  "template": "<h1>$subject</h1>..."
}
```

## Default Template
```
<h1>$subject</h1>
<ul>
#foreach( $item in $properties )
<li>$item</li>
#end
</ul>
```

## Project Structure
```
sqs_to_email_lambda/  # Source package
scripts/               # Build scripts (Linux & Windows)
requirements.txt       # Dev + test dependencies
requirements-runtime.txt # Runtime-only dependencies
build.py               # Cross-platform build helper
README.md
```

## Lambda Handler
Entry point: `sqs_to_email_lambda.lambda_handler.lambda_handler`

## Running Tests
### Windows
```
python -m pip install -r requirements.txt
pytest --cov=sqs_to_email_lambda --cov-report=term-missing
```
### Linux / macOS
```
pip install -r requirements.txt
pytest --cov=sqs_to_email_lambda --cov-report=term-missing
```

## Building Deployment Artifact
### Cross-platform (Python helper)
```
python build.py
```
Artifact: `dist/sqs_to_email_lambda.zip`

### Linux
```
chmod +x scripts/build.sh
./scripts/build.sh
```
### Windows (cmd)
```
scripts\build.cmd
```

Upload the produced ZIP file directly to AWS Lambda (Python 3.13 runtime). The ZIP contains the package and dependencies.

## Environment Variables
| Name | Description | Default |
|------|-------------|---------|
| SOURCE_EMAIL | Verified SES sender email | no-reply@example.com |
| AWS_REGION | AWS region for SES | us-east-1 |
| LOG_LEVEL | Logging level | INFO |

## Example SQS Record Body
```
{
  "type": "email",
  "target": {
    "recipients": ["user1@example.com", "user2@example.com"],
    "copy": ["manager@example.com"],
    "subject": "Inventory Report"
  },
  "properties": [
    {"SKU": "12345"},
    {"Quantity": 42}
  ]
}
```

## Deployment Notes
- Ensure all recipient and source emails are verified in SES if your account is in the sandbox.
- Configure the Lambda trigger with the SQS queue.
- Review CloudWatch Logs for per-record statuses.

## Local Smoke Test
```
python - <<'PY'
from sqs_to_email_lambda.lambda_handler import lambda_handler
import json
body = {
  "type": "email",
  "target": {"recipients": ["user1@example.com"], "copy": [], "subject": "Test"},
  "properties": [{"Key1": "Val1"}]
}
event = {"Records": [{"body": json.dumps(body)}]}
print(lambda_handler(event, None))
PY
```

## Windows Installation Quick Start
```
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
pytest --cov=sqs_to_email_lambda
python build.py
```

## Linux Installation Quick Start
```
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pytest --cov=sqs_to_email_lambda
python build.py
```

## License
MIT
