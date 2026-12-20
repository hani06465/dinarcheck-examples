# DinarCheck API Examples

Official developer integration examples for **[DinarCheck](https://dinarcheck.com)** (also searched as **Dinar Check**) — the Ethiopian payment receipt verification API.

Use these copy-paste-ready examples in **cURL**, **Node.js**, **Python**, and **PHP** to verify payment receipts from Telebirr, CBE Birr, CBE Mobile Banking, Bank of Abyssinia, M-Pesa Ethiopia, and more by SMS text, transaction reference ID, receipt screenshot, or QR code image.

- **Website:** https://dinarcheck.com
- **API Documentation:** https://dinarcheck.com/docs
- **Supported Providers:** https://dinarcheck.com/providers
- **Sign Up / Get an API Key:** https://dinarcheck.com/signup
- **Android App:** DinarCheck (`com.dinarcheck.app`)
- **Support:** support@dinarcheck.com

> **Disclaimer:** DinarCheck is a payment receipt verification tool only. It is **not** a bank, mobile wallet, or money transfer service, and it does not hold or move funds.

---

## Quick Start

1. Create an account and generate an API key at [dinarcheck.com/signup](https://dinarcheck.com/signup).
2. Clone this repository and copy the environment file:

```bash
git clone https://github.com/<your-username>/dinarcheck-examples.git
cd dinarcheck-examples
cp .env.example .env
```

3. Set your `DINARCHECK_API_KEY` environment variable (never commit real keys to source control):

```bash
# Linux / macOS
export DINARCHECK_API_KEY="epv_live_your_key_here"

# Windows PowerShell
$env:DINARCHECK_API_KEY="epv_live_your_key_here"
```

4. Run an example from your preferred language folder:

```bash
# cURL
bash curl/list_providers.sh
bash curl/verify_sms.sh telebirr DLF5LB43T7
bash curl/verify_screenshot.sh path/to/receipt.png

# Node.js (18+)
node nodejs/verify_sms.js telebirr DLF5LB43T7
node nodejs/verify_screenshot.js path/to/receipt.png

# Python (3.9+)
pip install -r python/requirements.txt
python python/verify_sms.py telebirr DLF5LB43T7
python python/verify_screenshot.py path/to/receipt.png

# PHP (7.4+ with cURL extension)
php php/verify_sms.php telebirr DLF5LB43T7
php php/verify_screenshot.php path/to/receipt.png
```

---

## API Overview

- **Base URL:** `https://dinarcheck.com`
- **Authentication:** `X-API-Key: epv_live_<your_key>`
- **Endpoints:**
  - `GET /api/v1/health` — API health check
  - `GET /api/v1/providers` — List operational providers
  - `POST /api/v1/verify` — Verify a payment receipt

`POST /api/v1/verify` accepts two input formats:

1. **JSON (`application/json`):**
   ```json
   {
     "provider": "telebirr",
     "sms": "<full SMS text OR bare transaction reference ID>"
   }
   ```
2. **Multipart Form (`multipart/form-data`):**
   - `image`: PNG, JPEG, WebP, or GIF receipt screenshot or QR code image
   - `provider` *(optional)*: Provider slug (auto-detected from QR/OCR if omitted)

For full request/response details and rate limits, see the [DinarCheck API Documentation](https://dinarcheck.com/docs).

### Sample Success Response

```json
{
  "success": true,
  "provider": "telebirr",
  "data": {
    "status": "Completed",
    "amount": "30.00",
    "currency": "ETB",
    "payer_name": "Sender Name",
    "payer_account": "2519****6461",
    "receiver_name": "Recipient Name",
    "receiver_account": "1000366254227",
    "bank_account_number": "0003",
    "bank_account_name": "Commercial Bank of Ethiopia",
    "payment_time": "2026-12-15T11:31:39",
    "payment_mode": "telebirr",
    "invoice_id": "DLF5LB43T7"
  },
  "error": null
}
```

> **Note for Telebirr mobile-to-bank transfers:** `receiver_account` and `receiver_name` contain the destination bank account number and holder name, while `bank_account_number` and `bank_account_name` contain the credited bank code and bank name.

---

## Supported Ethiopian Banks & Mobile Wallets

See the live operational status on [dinarcheck.com/providers](https://dinarcheck.com/providers) or call `GET /api/v1/providers`.

| Provider | Slug |
| --- | --- |
| Telebirr (Ethio Telecom) | `telebirr` |
| CBE Birr (Commercial Bank of Ethiopia) | `cbebirr` |
| CBE Mobile Banking | `cbe` |
| Bank of Abyssinia (BOA) | `boa` |
| M-Pesa (Safaricom Ethiopia) | `mpesa` |
| Dashen Bank | `dashen` |
| Bunna International Bank | `bunna` |
| ZamZam Bank | `zamzam` |
| Siinqee Bank | `siinqee` |
| Wegagen Bank | `wegagen` |

---

## Preventing Duplicate Receipts

Always store `data.invoice_id` with a `UNIQUE` constraint in your database so a customer cannot submit the same receipt twice to claim multiple orders or credits.

```sql
CREATE TABLE verified_receipts (
  id BIGSERIAL PRIMARY KEY,
  provider VARCHAR(32) NOT NULL,
  invoice_id VARCHAR(128) NOT NULL UNIQUE,
  amount NUMERIC(12, 2) NOT NULL,
  currency VARCHAR(8) NOT NULL,
  payment_time TIMESTAMP NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

When a verification succeeds:
1. Check `data.status` (e.g., `"Completed"`), `data.amount`, `data.currency`, and `data.receiver_account` against the expected order details.
2. Insert `data.invoice_id` into `verified_receipts`. If the database raises a unique constraint error, reject the receipt as already used.

See [python/verify_sms.py](python/verify_sms.py) for a working SQLite duplicate-check example.

---

## Repository Structure

```text
dinarcheck-examples/
├── README.md                 # Overview, providers table, duplicate detection guide, quick start
├── LICENSE                   # MIT License
├── .env.example              # Environment variable template
├── .gitignore                # Ignore .env, node_modules, __pycache__, .venv
├── curl/
│   ├── list_providers.sh     # GET /api/v1/providers
│   ├── verify_sms.sh         # Verify by SMS text or bare transaction ID
│   └── verify_screenshot.sh  # Verify by receipt screenshot / QR image (multipart)
├── nodejs/
│   ├── package.json          # Zero dependencies (Node 18+ built-in fetch + FormData)
│   ├── verify_sms.js         # Verify SMS / transaction ID with error handling
│   └── verify_screenshot.js  # Upload image file via FormData
├── python/
│   ├── requirements.txt      # requests
│   ├── verify_sms.py         # Verify SMS / transaction ID + duplicate check example
│   └── verify_screenshot.py  # Upload receipt image / QR screenshot
└── php/
    ├── verify_sms.php        # cURL example for SMS / transaction ID
    └── verify_screenshot.php # cURL multipart example for image upload
```

---

## Links & Legal

- [DinarCheck Home](https://dinarcheck.com)
- [Documentation](https://dinarcheck.com/docs)
- [Supported Providers](https://dinarcheck.com/providers)
- [Sign Up / Get API Key](https://dinarcheck.com/signup)
- [Privacy Policy](https://dinarcheck.com/privacy)
- [Terms of Service](https://dinarcheck.com/terms)
- [Account Deletion](https://dinarcheck.com/delete-account)

## License

This repository is licensed under the [MIT License](LICENSE).
