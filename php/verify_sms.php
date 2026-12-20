<?php
/**
 * Verify an Ethiopian payment receipt by SMS text or bare transaction reference ID.
 *
 * Usage:
 *   export DINARCHECK_API_KEY="epv_live_your_key_here"
 *   php verify_sms.php [provider_slug] [sms_or_transaction_id]
 *
 * Docs: https://dinarcheck.com/docs
 */

declare(strict_types=1);

$baseUrl = rtrim(getenv('DINARCHECK_BASE_URL') ?: 'https://dinarcheck.com', '/');
$apiKey  = getenv('DINARCHECK_API_KEY');

if (!$apiKey) {
    fwrite(STDERR, "Error: DINARCHECK_API_KEY environment variable is not set.\n");
    fwrite(STDERR, "Get your API key at https://dinarcheck.com/signup\n");
    exit(1);
}

$provider = $argv[1] ?? 'telebirr';
$smsOrRef = $argv[2] ?? 'DLF5LB43T7';

$body = json_encode([
    'provider' => $provider,
    'sms'      => $smsOrRef,
], JSON_THROW_ON_ERROR);

$ch = curl_init($baseUrl . '/api/v1/verify');
curl_setopt_array($ch, [
    CURLOPT_POST           => true,
    CURLOPT_POSTFIELDS     => $body,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT        => 30,
    CURLOPT_HTTPHEADER     => [
        'X-API-Key: ' . $apiKey,
        'Content-Type: application/json',
        'Accept: application/json',
    ],
]);

$rawResponse = curl_exec($ch);
$curlError   = curl_error($ch);
$httpCode    = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);

if ($rawResponse === false) {
    fwrite(STDERR, "cURL error: {$curlError}\n");
    exit(1);
}

$payload = json_decode($rawResponse, true);
if (!is_array($payload)) {
    fwrite(STDERR, "Invalid JSON response (HTTP {$httpCode}): {$rawResponse}\n");
    exit(1);
}

if ($httpCode < 200 || $httpCode >= 300 || empty($payload['success'])) {
    $errorMsg = $payload['error'] ?? "HTTP {$httpCode}";
    fwrite(STDERR, "DinarCheck API error: {$errorMsg}\n");
    exit(1);
}

echo json_encode($payload, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES) . PHP_EOL;

// Always store $payload['data']['invoice_id'] with a UNIQUE constraint in your database
// to prevent duplicate or reused receipts.
