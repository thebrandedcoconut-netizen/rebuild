<?php
// Sends the website enquiry forms to the inbox below.
$to = 'events@thebrandedcoconut.com.au';
$from = 'noreply@thebrandedcoconut.com.au'; // must be an address on this domain

function back($q) {
  $ref = isset($_SERVER['HTTP_REFERER']) ? parse_url($_SERVER['HTTP_REFERER'], PHP_URL_PATH) : '/';
  if (!$ref || $ref[0] !== '/') $ref = '/';
  header('Location: ' . $ref . '?' . $q . '#quote-form', true, 303);
  exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: /', true, 303); exit; }
if (!empty($_POST['website'])) back('sent=1');            // spam trap filled in: pretend success

$form = isset($_POST['form_name']) ? substr(strip_tags($_POST['form_name']), 0, 80) : 'Website';
$email = isset($_POST['email']) ? trim($_POST['email']) : '';
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) back('error=1');

$lines = [];
foreach ($_POST as $k => $v) {
  if (in_array($k, ['website', 'form_name'], true)) continue;
  if (is_array($v)) $v = implode(', ', $v);
  $v = trim(strip_tags((string)$v));
  if ($v === '') continue;
  $label = ucfirst(str_replace('_', ' ', preg_replace('/[^a-z0-9_]/i', '', $k)));
  $lines[] = $label . ': ' . $v;
}
$first = isset($_POST['first_name']) ? $_POST['first_name'] : '';
$last = isset($_POST['last_name']) ? $_POST['last_name'] : '';
$name = trim(preg_replace('/[\r\n]+/', ' ', strip_tags($first . ' ' . $last)));
$subject = 'New enquiry: ' . $form . ($name ? ' from ' . $name : '');
$body = implode("\n", $lines) . "\n\nSent from " . ($_SERVER['HTTP_REFERER'] ?? 'the website');
$headers = 'From: The Branded Coconut <' . $from . ">\r\n"
         . 'Reply-To: ' . $email . "\r\n"
         . "Content-Type: text/plain; charset=UTF-8\r\n";

if (mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $headers, '-f' . $from)) back('sent=1');
back('error=1');
