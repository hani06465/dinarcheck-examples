/**
 * Verify an Ethiopian payment receipt using a screenshot or QR code image.
 * Uses Node.js 18+ built-in fetch, FormData, and Blob (zero external dependencies).
 *
 * Supported image formats: PNG, JPEG, WebP, GIF.
 * The `provider` field is optional — DinarCheck auto-detects it from QR/OCR if omitted.
 *
 * Usage:
 *   export DINARCHECK_API_KEY="epv_live_your_key_here"
 *   node verify_screenshot.js <path_to_image> [provider_slug]
 *
 * Docs: https://dinarcheck.com/docs
 */

import { readFile } from "node:fs/promises";
import { basename, extname } from "node:path";

const BASE_URL = process.env.DINARCHECK_BASE_URL || "https://dinarcheck.com";
const API_KEY = process.env.DINARCHECK_API_KEY;

if (!API_KEY) {
  console.error("Error: DINARCHECK_API_KEY environment variable is not set.");
  console.error("Get your API key at https://dinarcheck.com/signup");
  process.exit(1);
}

const MIME_TYPES = {
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".webp": "image/webp",
  ".gif": "image/gif",
};

/**
 * Upload a receipt screenshot or QR image to DinarCheck for verification.
 *
 * @param {string} imagePath - Path to PNG, JPEG, WebP, or GIF image
 * @param {string} [provider] - Optional provider slug (auto-detected if omitted)
 * @returns {Promise<object>} Parsed API response
 */
export async function verifyScreenshot(imagePath, provider) {
  const fileBuffer = await readFile(imagePath);
  const ext = extname(imagePath).toLowerCase();
  const contentType = MIME_TYPES[ext];

  if (!contentType) {
    throw new Error(
      `Unsupported image extension "${ext}". Allowed: ${Object.keys(MIME_TYPES).join(", ")}`
    );
  }

  const form = new FormData();
  form.append("image", new Blob([fileBuffer], { type: contentType }), basename(imagePath));
  if (provider) {
    form.append("provider", provider);
  }

  const response = await fetch(`${BASE_URL}/api/v1/verify`, {
    method: "POST",
    headers: {
      "X-API-Key": API_KEY,
      Accept: "application/json",
    },
    body: form,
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

const imagePath = process.argv[2];
const provider = process.argv[3];

if (!imagePath) {
  console.error("Usage: node verify_screenshot.js <path_to_image> [provider_slug]");
  process.exit(1);
}

try {
  const result = await verifyScreenshot(imagePath, provider);
  console.log(JSON.stringify(result, null, 2));
} catch (error) {
  console.error(error.message);
  process.exit(1);
}
