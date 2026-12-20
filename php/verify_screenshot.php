<?php
/**
 * Verify an Ethiopian payment receipt using a screenshot or QR code image.
 *
 * Supported image formats: PNG, JPEG, WebP, GIF.
 * The `provider` field is optional — DinarCheck auto-detects it from QR/OCR if omitted.
 *
 * Usage:
 *   export DINARCHECK_API_KEY="epv_live_your_key_here"
 *   php verify_screenshot.php <path_to_image> [provider_slug]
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

if ($argc < 2) {
    fwrite(STDERR, "Usage: php verify_screenshot.php <path_to_image> [provider_slug]\n");
    exit(1);
}

$imagePath = $argv[1];
$provider  = $argv[2] ?? '';

if (!is_file($imagePath)) {
    fwrite(STDERR, "Error: Image file not found: {$imagePath}\n");
    exit(1);
}

$mimeTypes = [
    'png'  => 'image/png',
    'jpg'  => 'image/jpeg',
    'jpeg' => 'image/jpeg',
    'webp' => 'image/webp',
    'gif'  => 'image/gif',
];

$extension = strtolower(pathinfo($imagePath, PATHINFO_EXTENSION));
if (!isset($mimeTypes[$extension])) {
    fwrite(STDERR, "Error: Unsupported image extension '.{$extension}'. Allowed: png, jpg, jpeg, webp, gif\n");
    exit(1);
}

$postFields = [
    'image' => new CURLFile($imagePath, $mimeTypes[$extension], basename($imagePath)),
];

if ($provider !== '') {
    $postFields['provider'] = $provider;
}

$ch = curl_init($baseUrl . '/api/v1/verify');
curl_setopt_array($ch, [
    CURLOPT_POST           => true,
    CURLOPT_POSTFIELDS     => $postFields,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_TIMEOUT        => 45,
    CURLOPT_HTTPHEADER     => [
        'X-API-Key: ' . $apiKey,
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
