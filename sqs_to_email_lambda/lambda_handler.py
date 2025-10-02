from __future__ import annotations

from .processor import SqsEmailProcessor
from .logging_utils import get_logger

_logger = get_logger(__name__)
_processor = SqsEmailProcessor()


def lambda_handler(event, context):  # AWS Lambda entry point
    _logger.info("Lambda invocation", extra={"records": len(event.get('Records', []))})
    results = _processor.process_event(event)
    _logger.info("Lambda processing complete", extra={"results_count": len(results)})
    # Always return success style structure; individual record status captured in results
    return {"results": results}
