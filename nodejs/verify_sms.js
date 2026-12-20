/**
 * Verify an Ethiopian payment receipt by SMS text or bare transaction reference ID.
 * Uses Node.js 18+ built-in fetch (zero external dependencies).
 *
 * Usage:
 *   export DINARCHECK_API_KEY="epv_live_your_key_here"
 *   node verify_sms.js [provider_slug] [sms_or_transaction_id]
 *
 * Docs: https://dinarcheck.com/docs
 */

const BASE_URL = process.env.DINARCHECK_BASE_URL || "https://dinarcheck.com";
const API_KEY = process.env.DINARCHECK_API_KEY;

if (!API_KEY) {
  console.error("Error: DINARCHECK_API_KEY environment variable is not set.");
  console.error("Get your API key at https://dinarcheck.com/signup");
  process.exit(1);
}

/**
 * Verify a receipt using a provider slug and either full SMS text or a bare transaction ID.
 *
 * @param {string} provider - Provider slug (e.g. "telebirr", "cbe", "cbebirr", "boa", "mpesa")
 * @param {string} smsOrRef - Full confirmation SMS text or bare transaction reference ID
 * @returns {Promise<object>} Parsed API response
 */
export async function verifySms(provider, smsOrRef) {
  const response = await fetch(`${BASE_URL}/api/v1/verify`, {
    method: "POST",
    headers: {
      "X-API-Key": API_KEY,
      "Content-Type": "application/json",
      Accept: "application/json",
    },
    body: JSON.stringify({
      provider,
      sms: smsOrRef,
    }),
  });

  const payload = await response.json().catch(() => null);

  if (!response.ok) {
    const message = payload?.error || `HTTP ${response.status} ${response.statusText}`;
    throw new Error(`DinarCheck API error: ${message}`);
  }

  if (!payload?.success) {
    throw new Error(`Verification failed: ${payload?.error || "Unknown error"}`);
  }

  return payload;
}

const provider = process.argv[2] || "telebirr";
const smsOrRef = process.argv[3] || "DLF5LB43T7";

try {
  const result = await verifySms(provider, smsOrRef);
  console.log(JSON.stringify(result, null, 2));

  // Always check data.status, data.amount, data.currency, and store data.invoice_id
  // with a UNIQUE database constraint to prevent duplicate/reused receipts.
  const { data } = result;
  console.error(
    `Verified ${result.provider} receipt ${data.invoice_id}: ${data.amount} ${data.currency} (${data.status})`
  );
} catch (error) {
  console.error(error.message);
  process.exit(1);
}
