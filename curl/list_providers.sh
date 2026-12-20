#!/usr/bin/env bash
# List all operational payment providers from DinarCheck.
# Docs: https://dinarcheck.com/docs

set -euo pipefail

BASE_URL="${DINARCHECK_BASE_URL:-https://dinarcheck.com}"

if [[ -z "${DINARCHECK_API_KEY:-}" ]]; then
  echo "Error: DINARCHECK_API_KEY environment variable is not set." >&2
  echo "Get your API key at https://dinarcheck.com/signup and export it:" >&2
  echo "  export DINARCHECK_API_KEY=\"epv_live_your_key_here\"" >&2
  exit 1
fi

curl --silent --show-error --fail-with-body \
  -X GET "${BASE_URL}/api/v1/providers" \
  -H "X-API-Key: ${DINARCHECK_API_KEY}" \
  -H "Accept: application/json"
echo
