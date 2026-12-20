#!/usr/bin/env bash
# Verify an Ethiopian payment receipt using a screenshot or QR code image.
# Usage: ./verify_screenshot.sh <path_to_image> [provider_slug]
# Example: ./verify_screenshot.sh receipt.png
# Example: ./verify_screenshot.sh receipt.png telebirr
# Docs: https://dinarcheck.com/docs

set -euo pipefail

BASE_URL="${DINARCHECK_BASE_URL:-https://dinarcheck.com}"

if [[ -z "${DINARCHECK_API_KEY:-}" ]]; then
  echo "Error: DINARCHECK_API_KEY environment variable is not set." >&2
  echo "Get your API key at https://dinarcheck.com/signup and export it:" >&2
  echo "  export DINARCHECK_API_KEY=\"epv_live_your_key_here\"" >&2
  exit 1
fi

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <path_to_image> [provider_slug]" >&2
  exit 1
fi

IMAGE_PATH="$1"
PROVIDER="${2:-}"

if [[ ! -f "$IMAGE_PATH" ]]; then
  echo "Error: Image file not found: ${IMAGE_PATH}" >&2
  exit 1
fi

# Build multipart form fields. Provider is optional (auto-detected from QR/OCR if omitted).
FORM_ARGS=(-F "image=@${IMAGE_PATH}")
if [[ -n "$PROVIDER" ]]; then
  FORM_ARGS+=(-F "provider=${PROVIDER}")
fi

curl --silent --show-error --fail-with-body \
  -X POST "${BASE_URL}/api/v1/verify" \
  -H "X-API-Key: ${DINARCHECK_API_KEY}" \
  -H "Accept: application/json" \
  "${FORM_ARGS[@]}"
echo
