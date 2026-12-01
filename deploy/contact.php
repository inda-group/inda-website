<?php
// Contact and newsletter form handler for {{SITE}}.
// Runs on the existing LiteSpeed/PHP hosting. Contact requests are emailed; newsletter signups go to Brevo (double opt-in).
// Before launch: set $TO to the inbox that should receive leads for this site.

$TO   = '{{TO}}';
$FROM = 'no-reply@{{DOMAIN}}';   // must be an address on this domain so the mail passes SPF
$SITE = '{{SITE}}';

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); exit('Method not allowed'); }

// Spam guards: hidden honeypot field and a simple per-IP rate limit.
if (!empty($_POST['website'])) { header('Location: /'); exit; }
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$lock = sys_get_temp_dir() . '/form_' . md5($SITE . $ip);
if (file_exists($lock) && time() - filemtime($lock) < 30) { http_response_code(429); exit('Please wait a moment and try again.'); }
@touch($lock);

$clean = fn($k, $max = 2000) => trim(mb_substr(str_replace(["\r", "\n"], ' ', strip_tags($_POST[$k] ?? '')), 0, $max));
$email = filter_var($_POST['email'] ?? '', FILTER_VALIDATE_EMAIL);
if (!$email) { http_response_code(400); exit('Please go back and enter a valid email address.'); }
$type = $clean('type', 30) === 'newsletter' ? 'newsletter' : 'contact';

if ($type === 'contact' && (empty($_POST['consent']) || $clean('name') === '' || $clean('company') === '')) {
  http_response_code(400); exit('Please go back and fill in name, company and the consent box.');
}

// Newsletter: Brevo double opt-in. The API key lives OUTSIDE the web root in brevo-config.php:
//   <?php return ['api_key' => 'xkeysib-…', 'list_id' => 2, 'template_id' => 1,
//                 'redirect' => 'https://inda-group.com/insights/?confirmed=1'];
// Without that file the signup is emailed to $TO instead, as before.
if ($type === 'newsletter' && empty($_POST['consent'])) {
  http_response_code(400); exit('Please go back and tick the newsletter box.');
}
if ($type === 'newsletter') {
  $cfg = null;
  foreach ([dirname($_SERVER['DOCUMENT_ROOT'] ?? __DIR__) . '/brevo-config.php', dirname(__DIR__) . '/brevo-config.php'] as $f) {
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
  $subject = "[$SITE] " . ($clean('interest', 120) ?: 'Contact request') . ' — ' . $clean('company', 120);
  $message = trim(mb_substr(strip_tags($_POST['message'] ?? ''), 0, 5000));
  $body  = "New request from $SITE\n\n";
  $body .= "Name:      " . $clean('name') . "\n";
  $body .= "Company:   " . $clean('company') . "\n";
  $body .= "Email:     $email\n";
  $body .= "Phone:     " . $clean('phone') . "\n";
  $body .= "Interest:  " . $clean('interest') . "\n";
  $body .= "Start:     " . $clean('start') . "\n\n";
  $body .= "Message:\n$message\n\n";
  $body .= "Consent given: yes\nTime: " . date('c') . "\n";
  $back = 'sent=1';
}

$headers = "From: $SITE <$FROM>\r\nReply-To: $email\r\nContent-Type: text/plain; charset=UTF-8\r\n";
$ok = mail($TO, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $headers, "-f$FROM");
if (!$ok) { http_response_code(500); exit('Sorry, the message could not be sent. Please email us directly.'); }
// Send the visitor back to the page they came from (works on staging subfolders too).
$ref = parse_url($_SERVER['HTTP_REFERER'] ?? '', PHP_URL_PATH) ?: '/contact/';
header('Location: ' . $ref . '?' . $back, true, 303);
