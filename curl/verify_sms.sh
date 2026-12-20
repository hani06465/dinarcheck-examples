#!/usr/bin/env bash
# Verify an Ethiopian payment receipt by SMS text or bare transaction reference ID.
# Usage: ./verify_sms.sh <provider_slug> "<sms_text_or_tx_id>"
# Example: ./verify_sms.sh telebirr DLF5LB43T7
# Docs: https://dinarcheck.com/docs

set -euo pipefail

BASE_URL="${DINARCHECK_BASE_URL:-https://dinarcheck.com}"

if [[ -z "${DINARCHECK_API_KEY:-}" ]]; then
  echo "Error: DINARCHECK_API_KEY environment variable is not set." >&2
  echo "Get your API key at https://dinarcheck.com/signup and export it:" >&2
  echo "  export DINARCHECK_API_KEY=\"epv_live_your_key_here\"" >&2
  exit 1
fi

PROVIDER="${1:-telebirr}"
SMS_OR_REF="${2:-DLF5LB43T7}"

# Safely encode provider and sms fields as JSON (supports multi-line SMS text).
if command -v jq >/dev/null 2>&1; then
  PAYLOAD="$(jq -n --arg provider "$PROVIDER" --arg sms "$SMS_OR_REF" '{provider: $provider, sms: $sms}')"
elif command -v python3 >/dev/null 2>&1; then
  PAYLOAD="$(python3 -c 'import json, sys; print(json.dumps({"provider": sys.argv[1], "sms": sys.argv[2]}))' "$PROVIDER" "$SMS_OR_REF")"
else
  # Pure bash fallback for escaping backslashes, quotes, and newlines.
  json_escape() {
    local s="$1"
    s="${s//\\/\\\\}"
    s="${s//\"/\\\"}"
    s="${s//$'\n'/\\n}"
    s="${s//$'\r'/\\r}"
    s="${s//$'\t'/\\t}"
    printf '%s' "$s"
  }
  PAYLOAD="{\"provider\":\"$(json_escape "$PROVIDER")\",\"sms\":\"$(json_escape "$SMS_OR_REF")\"}"
fi

curl --silent --show-error --fail-with-body \
  -X POST "${BASE_URL}/api/v1/verify" \
  -H "X-API-Key: ${DINARCHECK_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d "$PAYLOAD"
echo
