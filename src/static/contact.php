<?php
/* ==========================================================
   Templus — envoi des formulaires (contact + candidature)
   Fonctionne sur l'hébergement mutualisé OVH (fonction mail()).
   ========================================================== */
$TO   = 'info@templus.co';            // destinataire
$FROM = 'no-reply@templus.co';        // expéditeur (doit être une adresse du domaine)
$MAX_FILE = 5 * 1024 * 1024;          // 5 Mo

header('Content-Type: application/json; charset=utf-8');
$EN = (($_POST['lang'] ?? '') === 'en');
function tr($fr, $en) { global $EN; return $EN ? $en : $fr; }
function out($ok, $msg, $code = 200) { http_response_code($code); echo json_encode(['ok' => $ok, 'message' => $msg]); exit; }

if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(false, 'Méthode non autorisée.', 405);
if (!empty($_POST['website'])) out(true, 'Merci !');                 // pot de miel anti-robots

$clean = fn($v) => trim(str_replace(["\r", "\n"], ' ', strip_tags((string)$v)));
$name    = $clean($_POST['name'] ?? '');
$email   = filter_var(trim($_POST['email'] ?? ''), FILTER_VALIDATE_EMAIL);
$phone   = $clean($_POST['phone'] ?? '');
$subject = $clean($_POST['subject'] ?? 'Message du site');
$message = trim(strip_tags((string)($_POST['message'] ?? '')));
$consent = !empty($_POST['consent']);
$company = $clean($_POST['company'] ?? '');
$size    = $clean($_POST['size'] ?? '');
$needs   = array_map($clean, (array)($_POST['needs'] ?? []));
$sector  = $clean($_POST['sector'] ?? '');
$slot    = $clean($_POST['slot'] ?? '');

if ($name === '' || !$email || ($message === '' && $phone === '')) out(false, tr('Merci de remplir les champs obligatoires.', 'Please fill in the required fields.'), 422);
if (!$consent) out(false, tr('Merci de cocher la case de consentement.', 'Please tick the consent box.'), 422);
if (mb_strlen($message) > 5000) out(false, 'Votre message est trop long.', 422);

// Limite simple : 1 envoi / 30 s par visiteur
session_start();
if (!empty($_SESSION['last']) && time() - $_SESSION['last'] < 30) out(false, 'Merci de patienter quelques secondes avant un nouvel envoi.', 429);
$_SESSION['last'] = time();

$body  = "Nouveau message depuis templus.co\n\n";
$body .= "Objet : $subject\nNom : $name\nE-mail : $email\nTéléphone : $phone\n";
if ($company !== '') $body .= "Société : $company\n";
if ($size !== '')    $body .= "Effectif : $size\n";
if ($needs)          $body .= "Besoins : " . implode(', ', $needs) . "\n";
if ($sector !== '')  $body .= "Secteur : $sector\n";
if ($slot !== '')    $body .= "Créneau de rappel : $slot\n";
$body .= "\n$message\n";

$boundary = md5(uniqid('', true));
$headers  = "From: Templus <$FROM>\r\nReply-To: $name <$email>\r\nMIME-Version: 1.0\r\n";
$headers .= "Content-Type: multipart/mixed; boundary=\"$boundary\"\r\n";

$mail  = "--$boundary\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit\r\n\r\n$body\r\n";

// Pièce jointe (CV) facultative
if (!empty($_FILES['cv']['name']) && $_FILES['cv']['error'] === UPLOAD_ERR_OK) {
  $f = $_FILES['cv'];
  $ext = strtolower(pathinfo($f['name'], PATHINFO_EXTENSION));
  if (!in_array($ext, ['pdf', 'doc', 'docx'], true)) out(false, 'Le CV doit être au format PDF ou Word.', 422);
  if ($f['size'] > $MAX_FILE) out(false, 'Le CV ne doit pas dépasser 5 Mo.', 422);
  $fname = preg_replace('/[^A-Za-z0-9._-]/', '_', basename($f['name']));
  $mail .= "--$boundary\r\nContent-Type: application/octet-stream; name=\"$fname\"\r\n";
  $mail .= "Content-Transfer-Encoding: base64\r\nContent-Disposition: attachment; filename=\"$fname\"\r\n\r\n";
  $mail .= chunk_split(base64_encode(file_get_contents($f['tmp_name']))) . "\r\n";
}
$mail .= "--$boundary--";

$subj = '=?UTF-8?B?' . base64_encode('[Templus] ' . $subject . ' – ' . $name) . '?=';
if (mail($TO, $subj, $mail, $headers, "-f$FROM")) {
  out(true, tr('Merci ! Votre message est bien parti. Nous vous répondons sous 24 h.', 'Thank you! Your message has been sent. We will reply within 24 hours.'));
}
out(false, "L'envoi n'a pas abouti. Écrivez-nous directement à $TO.", 500);
