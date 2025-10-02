# Installation & Deployment Guide

## Prerequisites
- Python 3.13 (or 3.11+/compatible for local build) installed
- AWS account with SES + SQS + Lambda permissions
- Verified sender + recipient emails in SES (sandbox mode)
- AWS CLI configured if deploying manually

## 1. Clone Repository
```
.git clone <repo-url>
cd sqs-to-email-lambda-python
```

## 2. Set Up Virtual Environment
### Windows
```
python -m venv .venv
.venv\Scripts\activate
```
### Linux
```
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install Dependencies (Dev + Test)
```
pip install -r requirements.txt
```

## 4. Run Tests with Coverage
```
pytest --cov=sqs_to_email_lambda --cov-report=term-missing
```
(Ensure coverage > 80%)

## 5. Build Lambda Artifact
Option A (Cross-platform Python helper):
```
python build.py
```
Option B (Linux):
```
chmod +x scripts/build.sh
./scripts/build.sh
```
Option C (Windows):
```
scripts\build.cmd
```
Result: `dist/sqs_to_email_lambda.zip`

## 6. Create/Update Lambda Function
```
aws lambda create-function \
  --function-name sqs-to-email-lambda \
  --runtime python3.13 \
  --role <IAM_ROLE_ARN> \
  --handler sqs_to_email_lambda.lambda_handler.lambda_handler \
  --zip-file fileb://dist/sqs_to_email_lambda.zip
```
Or update:
```
aws lambda update-function-code \
  --function-name sqs-to-email-lambda \
  --zip-file fileb://dist/sqs_to_email_lambda.zip
```

## 7. Configure Environment Variables
```
aws lambda update-function-configuration \
  --function-name sqs-to-email-lambda \
  --environment "Variables={SOURCE_EMAIL=no-reply@example.com,LOG_LEVEL=INFO}"
```

## 8. Attach SQS Trigger
```
aws lambda create-event-source-mapping \
  --function-name sqs-to-email-lambda \
  --event-source-arn <SQS_QUEUE_ARN> \
  --batch-size 10
```

## 9. Monitoring
- Check CloudWatch Logs group: `/aws/lambda/sqs-to-email-lambda`
- Look for per-record status: sent / invalid / error

## 10. Cleanup
- Delete event source mapping
- Delete Lambda function
- Remove verified SES identities if no longer needed

## Troubleshooting
| Issue | Cause | Fix |
|-------|-------|-----|
| AccessDenied for SES | IAM role lacks ses:SendEmail | Attach policy allowing ses:SendEmail |
| Emails not received | SES sandbox | Verify all recipient emails or move out of sandbox |
| Invalid status | Malformed JSON or type != email | Inspect original SQS message body |

## Security Notes
- Avoid logging full sensitive message content beyond necessary diagnostics.
- Restrict IAM policy to only required SES + CloudWatch + SQS actions.
