"""Verify an Ethiopian payment receipt using a screenshot or QR code image.

Supported image formats: PNG, JPEG, WebP, GIF.
The `provider` parameter is optional — DinarCheck auto-detects it from QR/OCR if omitted.

Usage:
    export DINARCHECK_API_KEY="epv_live_your_key_here"
    python verify_screenshot.py <path_to_image> [provider_slug]

Docs: https://dinarcheck.com/docs
"""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from pathlib import Path
from typing import Any

import requests

BASE_URL = os.getenv("DINARCHECK_BASE_URL", "https://dinarcheck.com")
ALLOWED_MIME_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}


def get_api_key() -> str:
    api_key = os.getenv("DINARCHECK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "DINARCHECK_API_KEY environment variable is not set. "
            "Get your API key at https://dinarcheck.com/signup"
        )
    return api_key


def verify_screenshot(
    image_path: str | Path,
    provider: str | None = None,
    timeout: int = 45,
) -> dict[str, Any]:
    """Upload a receipt screenshot or QR image to POST /api/v1/verify."""
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Image file not found: {path}")

    mime_type, _ = mimetypes.guess_type(path.name)
    if mime_type not in ALLOWED_MIME_TYPES:
        raise ValueError(
            f"Unsupported image type '{mime_type}' for {path.name}. "
            f"Allowed: {', '.join(sorted(ALLOWED_MIME_TYPES))}"
        )

    form_data: dict[str, str] = {}
    if provider:
        form_data["provider"] = provider

    with path.open("rb") as image_file:
        response = requests.post(
            f"{BASE_URL}/api/v1/verify",
            headers={
                "X-API-Key": get_api_key(),
                "Accept": "application/json",
            },
            files={"image": (path.name, image_file, mime_type)},
            data=form_data,
            timeout=timeout,
        )

    try:
        payload = response.json()
    except ValueError as exc:
        response.raise_for_status()
        raise RuntimeError(f"Invalid JSON response from API: {response.text}") from exc

    if not response.ok:
        error_msg = payload.get("error") or f"HTTP {response.status_code}"
        raise RuntimeError(f"DinarCheck API error: {error_msg}")

    if not payload.get("success"):
        raise RuntimeError(f"Verification failed: {payload.get('error') or 'Unknown error'}")

    return payload


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python verify_screenshot.py <path_to_image> [provider_slug]", file=sys.stderr)
        return 1

    image_path = sys.argv[1]
    provider = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        result = verify_screenshot(image_path, provider)
    except (FileNotFoundError, ValueError, RuntimeError, requests.RequestException) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
