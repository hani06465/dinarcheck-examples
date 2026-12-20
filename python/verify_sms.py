"""Verify an Ethiopian payment receipt by SMS text or bare transaction reference ID.

Includes a minimal SQLite example showing how to prevent duplicate/reused receipts
by storing `data.invoice_id` with a UNIQUE constraint.

Usage:
    export DINARCHECK_API_KEY="epv_live_your_key_here"
    python verify_sms.py [provider_slug] [sms_or_transaction_id]

Docs: https://dinarcheck.com/docs
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from typing import Any

import requests

BASE_URL = os.getenv("DINARCHECK_BASE_URL", "https://dinarcheck.com")


def get_api_key() -> str:
    api_key = os.getenv("DINARCHECK_API_KEY")
    if not api_key:
        raise RuntimeError(
            "DINARCHECK_API_KEY environment variable is not set. "
            "Get your API key at https://dinarcheck.com/signup"
        )
    return api_key


def verify_sms(provider: str, sms_or_ref: str, timeout: int = 30) -> dict[str, Any]:
    """Call POST /api/v1/verify with a provider slug and SMS text or transaction ID."""
    response = requests.post(
        f"{BASE_URL}/api/v1/verify",
        headers={
            "X-API-Key": get_api_key(),
            "Accept": "application/json",
        },
        json={
            "provider": provider,
            "sms": sms_or_ref,
        },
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


def record_invoice_once(conn: sqlite3.Connection, provider: str, data: dict[str, Any]) -> bool:
    """Persist `data.invoice_id` with a UNIQUE constraint.

    Returns True if the receipt is new and stored, or False if it was already used.
    """
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS verified_receipts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            provider TEXT NOT NULL,
            invoice_id TEXT NOT NULL UNIQUE,
            amount TEXT NOT NULL,
            currency TEXT NOT NULL,
            payment_time TEXT
        )
        """
    )

    try:
        conn.execute(
            """
            INSERT INTO verified_receipts (provider, invoice_id, amount, currency, payment_time)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                provider,
                data["invoice_id"],
                str(data.get("amount", "")),
                str(data.get("currency", "")),
                data.get("payment_time"),
            ),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def main() -> int:
    provider = sys.argv[1] if len(sys.argv) > 1 else "telebirr"
    sms_or_ref = sys.argv[2] if len(sys.argv) > 2 else "DLF5LB43T7"

    try:
        result = verify_sms(provider, sms_or_ref)
    except (RuntimeError, requests.RequestException) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))

    # Example duplicate detection using an in-memory SQLite database.
    # In production, use your persistent application database with a UNIQUE index.
    data = result.get("data", {})
    with sqlite3.connect(":memory:") as conn:
        if record_invoice_once(conn, result["provider"], data):
            print(
                f"Stored new receipt {data.get('invoice_id')}: "
                f"{data.get('amount')} {data.get('currency')} ({data.get('status')})",
                file=sys.stderr,
            )
        else:
            print(
                f"Duplicate receipt detected for invoice_id={data.get('invoice_id')}",
                file=sys.stderr,
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
