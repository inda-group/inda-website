<?php
// Contact and newsletter form handler for {{SITE}}.
// Runs on the existing LiteSpeed/PHP hosting. Contact requests are emailed; newsletter signups go to Brevo (double opt-in).
// Where each kind of message goes: deploy/form-routes.json ("dev" for the review copy, "live" for inda-group.com).

$ROUTES = json_decode('{{ROUTES}}', true) ?: [];
$FROM = 'no-reply@{{DOMAIN}}';   // must be an address on this domain so the mail passes SPF
$SITE = '{{SITE}}';

// The booking modal ("Book a call" / "Book a demo") posts with ajax=1 and expects JSON.
$AJAX = ($_POST['ajax'] ?? '') === '1';
function done_ok($location) { global $AJAX; if ($AJAX) { header('Content-Type: application/json'); exit('{"ok":true}'); } header('Location: ' . $location, true, 303); exit; }
function fail($code, $msg) { global $AJAX; http_response_code($code); if ($AJAX) { header('Content-Type: application/json'); exit(json_encode(['ok' => false, 'error' => $msg])); } exit($msg); }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { fail(405, 'Method not allowed'); }

// Spam guards: hidden honeypot field and a simple per-IP rate limit.
if (!empty($_POST['website'])) { done_ok('/'); }
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$lock = sys_get_temp_dir() . '/form_' . md5($SITE . $ip);
if (file_exists($lock) && time() - filemtime($lock) < 30) { fail(429, 'Please wait a moment and try again.'); }
@touch($lock);

$clean = fn($k, $max = 2000) => trim(mb_substr(str_replace(["\r", "\n"], ' ', strip_tags($_POST[$k] ?? '')), 0, $max));
$email = filter_var($_POST['email'] ?? '', FILTER_VALIDATE_EMAIL);
if (!$email) { fail(400, 'Please go back and enter a valid email address.'); }
$rawType = $clean('type', 30);
$type = $rawType === 'newsletter' ? 'newsletter' : 'contact';
$booking = in_array($rawType, ['call', 'demo'], true) ? $rawType : '';
// Route: newsletter, careers (the "Careers" topic in any language) or sales (everything else).
$CAREERS = ['careers', 'karriere', 'empleo', 'carrières', 'karijera'];
$route = $type === 'newsletter' ? 'newsletter'
  : (in_array(mb_strtolower($clean('interest', 120)), $CAREERS, true) ? 'careers' : 'sales');
$TO = $ROUTES[$route] ?? $ROUTES['default'] ?? '';
if ($TO === '') { fail(500, 'Sorry, the message could not be sent. Please email us directly.'); }

if ($type === 'contact' && (empty($_POST['consent']) || $clean('name') === '' || $clean('company') === '')) {
  fail(400, 'Please go back and fill in name, company and the consent box.');
}

// Newsletter: Brevo double opt-in. The API key lives OUTSIDE the web root in brevo-config.php:
//   <?php return ['api_key' => 'xkeysib-…', 'list_id' => 2, 'template_id' => 1,
//                 'redirect' => 'https://inda-group.com/insights/?confirmed=1'];
// On hosting where FTP cannot reach above the web root, the live build writes it to _private/ (web access denied).
// Without that file the signup is emailed to $TO instead, as before.
if ($type === 'newsletter' && empty($_POST['consent'])) {
  fail(400, 'Please go back and tick the newsletter box.');
}
if ($type === 'newsletter') {
  $cfg = null;
  foreach ([dirname($_SERVER['DOCUMENT_ROOT'] ?? __DIR__) . '/brevo-config.php', dirname(__DIR__) . '/brevo-config.php', __DIR__ . '/_private/brevo-config.php'] as $f) {
    if (is_readable($f)) { $cfg = include $f; break; }
  }
  if (is_array($cfg) && !empty($cfg['api_key']) && function_exists('curl_init')) {
    $ch = curl_init('https://api.brevo.com/v3/contacts/doubleOptinConfirmation');
    curl_setopt_array($ch, [
      CURLOPT_POST => true,
      CURLOPT_RETURNTRANSFER => true,
      CURLOPT_TIMEOUT => 10,
      CURLOPT_HTTPHEADER => ['accept: application/json', 'content-type: application/json', 'api-key: ' . $cfg['api_key']],
      CURLOPT_POSTFIELDS => json_encode([
        'email' => $email,
        'includeListIds' => [(int) $cfg['list_id']],
        'templateId' => (int) $cfg['template_id'],
        'redirectionUrl' => $cfg['redirect'],
        'attributes' => ['SOURCE' => $SITE],
      ]),
    ]);
    curl_exec($ch);
    $code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    if ($code >= 200 && $code < 300) {
      $ref = parse_url($_SERVER['HTTP_REFERER'] ?? '', PHP_URL_PATH) ?: '/';
      header('Location: ' . $ref . '?subscribed=1', true, 303); exit;
    }
    // Brevo unavailable: fall through and email the signup so it is not lost.
  }
}

if ($type === 'newsletter') {
  $subject = "[$SITE] Newsletter signup";
  $body = "New newsletter subscriber\n\nEmail: $email\nSite: $SITE\nTime: " . date('c') . "\n";
  $back = 'subscribed=1';
} else {
  $kind = $booking === 'demo' ? 'Product interest' : ($booking === 'call' ? 'Call request' : '');
  $subject = "[$SITE] " . ($kind ? "$kind: " : '') . ($clean('interest', 120) ?: 'Contact request') . ' — ' . $clean('company', 120);
  $message = trim(mb_substr(strip_tags($_POST['message'] ?? ''), 0, 5000));
  $body  = "New request from $SITE\n\n";
  $body .= "Name:      " . $clean('name') . "\n";
  $body .= "Company:   " . $clean('company') . "\n";
  $body .= "Email:     $email\n";
  $body .= "Phone:     " . $clean('phone') . "\n";
  $body .= "Interest:  " . $clean('interest') . "\n";
  $body .= $booking ? "Preferred: " . $clean('start') . "\n" : "";
  $body .= "Country:   " . $clean('country') . "\n\n";
  $body .= "Message:\n$message\n\n";
  $body .= "Consent given: yes\nTime: " . date('c') . "\n";
  $back = 'sent=1';
}

$headers = "From: $SITE <$FROM>\r\nReply-To: $email\r\nContent-Type: text/plain; charset=UTF-8\r\n";
$ok = mail($TO, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $headers, "-f$FROM");
if (!$ok) { fail(500, 'Sorry, the message could not be sent. Please email us directly.'); }
// Send the visitor back to the page they came from (works on staging subfolders too).
$ref = parse_url($_SERVER['HTTP_REFERER'] ?? '', PHP_URL_PATH) ?: '/contact/';
done_ok($ref . '?' . $back);
