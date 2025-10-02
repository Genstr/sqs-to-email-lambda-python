#!/usr/bin/env bash
set -euo pipefail
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIST_DIR="$PROJECT_ROOT/dist"
BUILD_DIR="$DIST_DIR/build"
ZIP_FILE="$DIST_DIR/sqs_to_email_lambda.zip"
rm -rf "$DIST_DIR" && mkdir -p "$BUILD_DIR"
cp -r "$PROJECT_ROOT/sqs_to_email_lambda" "$BUILD_DIR/"
pip install -r "$PROJECT_ROOT/requirements-runtime.txt" -t "$BUILD_DIR" --no-cache-dir
# Remove tests & pyc
find "$BUILD_DIR" -name "tests" -type d -exec rm -rf {} + 2>/dev/null || true
find "$BUILD_DIR" -name "__pycache__" -type d -exec rm -rf {} +
( cd "$BUILD_DIR" && zip -r9 "$ZIP_FILE" . )
echo "Created artifact: $ZIP_FILE"