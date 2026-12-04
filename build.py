#!/usr/bin/env python3
"""Assemble les pages du site Templus (en-tête et pied communs) dans dist/."""
import pathlib, shutil, re, hashlib

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / "site"

# ---------------------------------------------------------------- réglages
SITE = "https://templus.co"
TEL_FR = "+33749543210"; TEL_FR_TXT = "+33 7 49 54 32 10"
TEL_LU = "+352691543212"; TEL_LU_TXT = "+352 691 543 212"
WHATSAPP = "33749543210"          # numéro WhatsApp, sans le +
EMAIL = "info@templus.co"
SMS_BODY = "?body=Bonjour%20Templus%2C%20"
# --------------------------------------------------------------------------

I = {  # icônes (traits, 24x24)
 "sms":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 9h8M8 13h5"/></svg>',
 "wa":'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.2.6.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg>',
 "phone":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
 "mail":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
 "pin":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></svg>',
 "clock":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>',
 "check":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>',
 "lock":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
 "bolt":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/></svg>',
 "cart":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6"/></svg>',
 "car":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 17h14M5 17a2 2 0 1 0 4 0M15 17a2 2 0 1 0 4 0M3 17v-5l2-5h14l2 5v5"/><path d="M3 12h18"/></svg>',
 "shirt":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.4 6.6 16 4a4 4 0 0 1-8 0L3.6 6.6a1 1 0 0 0-.5 1.2l1.2 3a1 1 0 0 0 1.2.6L7 11v9a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1v-9l1.5.4a1 1 0 0 0 1.2-.6l1.2-3a1 1 0 0 0-.5-1.2z"/></svg>',
 "box":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 16V8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7l7 4a2 2 0 0 0 2 0l7-4a2 2 0 0 0 1-1.7z"/><path d="M3.3 7 12 12l8.7-5M12 22V12"/></svg>',
 "file":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg>',
 "pill":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m10.5 20.5 10-10a4.9 4.9 0 0 0-7-7l-10 10a4.9 4.9 0 0 0 7 7z"/><path d="m8.5 8.5 7 7"/></svg>',
 "gift":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12v10H4V12M2 7h20v5H2zM12 22V7M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7zM12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg>',
 "key":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6M15.5 7.5l3 3L22 7l-3-3"/></svg>',
 "card":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="1" y="4" width="22" height="16" rx="2"/><path d="M1 10h22"/></svg>',
 "fb":'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M14 8h3V4h-3a4 4 0 0 0-4 4v2H8v4h2v8h4v-8h3l1-4h-4V8z"/></svg>',
 "ig":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>',
 "in":'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9z"/></svg>',
 "menu":'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/></svg>',
}

LOGO = '<svg viewBox="0 0 250 131" role="img" aria-label="Templus"><defs><linearGradient id="tl" x1="40" y1="28" x2="112" y2="112" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F7E80E"/><stop offset=".5" stop-color="#F8C80C"/><stop offset="1" stop-color="#F27A06"/></linearGradient><linearGradient id="tls" x1="0" y1="0" x2="30" y2="52" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F9DC10"/><stop offset="1" stop-color="#F6C70C"/></linearGradient></defs><g fill="url(#tls)"><rect x="1.3" y="8" width="8.3" height="8.3" rx="2"/><rect x="26" y="1.6" width="11.5" height="11.5" rx="2.6"/><rect x="11.2" y="17.8" width="18.3" height="18.3" rx="3.8"/><rect x="0" y="40.6" width="10.9" height="11.6" rx="2.6"/></g><path fill="url(#tl)" d="M42.5 20H63Q68.3 20 68.3 25.5V34.5H102Q114.1 34.5 114.1 46.5V96Q114.1 116 94 116H68.5Q70.5 123 75 130.5Q61 126.5 51 120Q37.5 112 36.9 96V75H23Q17.9 75 17.9 70V48.5Q17.9 43.5 23 43.5H36.9V26Q36.9 20 42.5 20Z"/><g fill="none" stroke="currentColor" stroke-width="4.2"><path d="M61.9 57.5H82.4M72.1 57.5V91.4"/><path d="M86.4 80.45H105.3A9.45 9.45 0 1 0 102.5 87.1"/><path d="M114.9 92V79.45A7.45 7.45 0 0 1 129.8 79.45V92M129.8 79.45A7.45 7.45 0 0 1 144.7 79.45V92"/><path d="M156.4 98.4V72"/><ellipse cx="165.8" cy="80.6" rx="9.4" ry="9.3"/><path d="M187 63.1V92"/><path d="M199.2 69.6V81.25A8.65 8.65 0 0 0 216.5 81.25V69.6"/><path d="M201 94.6Q207.85 100.4 214.7 94.6" stroke-linecap="round"/><path d="M242.6 72H231A4.5 4.5 0 0 0 231 81H236.05A4.45 4.45 0 0 1 236.05 89.9H224.4"/></g><circle cx="246.5" cy="66.2" r="3.2" fill="currentColor"/></svg>'

# ------------------------------------------------------------------ textes communs FR / EN
T = {
 "fr": dict(locale="fr_FR", skip="Aller au contenu", hours="7h – 20h · Metz · Thionville · Luxembourg",
   home_label="Templus, retour à l'accueil", menu="Ouvrir le menu", nav_label="Navigation principale",
   nav=[("vehicules.html","Véhicules"),("#secteurs","Secteurs"),("#fonctionnement","Fonctionnement"),("#formules","Formules"),("particuliers.html","Particuliers")],
   send="Planifier un appel", tagline="L'assistant terrain des professionnels à Luxembourg, Metz et Thionville : plis, clés, véhicules et courses de bureau, à un SMS près.",
   links_title="Templus", links=[("vehicules.html","Véhicules & flottes"),("cabinets.html","Cabinets & fiduciaires"),("immobilier.html","Immobilier & syndics"),("entreprises.html","PME & bureaux"),("particuliers.html","Particuliers"),("recrutement.html","Recrutement")],
   write="Nous écrire", fr="En France", lu="Au Luxembourg", rights="Tous droits réservés.",
   legal="Mentions légales", privacy="Confidentialité", cookies="Cookies", call="Appeler",
   cookie_txt="Nous utilisons un outil de mesure d'audience (Google Analytics) uniquement si vous l'acceptez. Vous pouvez changer d'avis à tout moment.",
   more="En savoir plus", accept="Accepter", refuse="Refuser", aut="Aut. d'établissement n°", vat="TVA",
   other_lang="EN", other_label="English version", slogan="Votre super assistant,<br>à un SMS près.", zones_label="Zones d'intervention", border="Frontière"),
 "en": dict(locale="en_GB", skip="Skip to content", hours="7am – 8pm · Metz · Thionville · Luxembourg",
   home_label="Templus, back to home", menu="Open menu", nav_label="Main navigation",
   nav=[("#vehicles","Vehicles"),("#sectors","Sectors"),("#how","How it works"),("#plans","Plans"),("personal.html","Personal")],
   send="Book a call", tagline="The on-the-ground assistant for businesses in Luxembourg, Metz and Thionville: documents, keys, vehicles and office errands, one text away.",
   links_title="Templus", links=[("#vehicles","Vehicles & fleets"),("#sectors","Sectors"),("#plans","Plans"),("personal.html","Personal customers"),("/","Version française")],
   write="Contact us", fr="In France", lu="In Luxembourg", rights="All rights reserved.",
   legal="Legal notice", privacy="Privacy", cookies="Cookies", call="Call",
   cookie_txt="We only use an audience measurement tool (Google Analytics) if you agree. You can change your mind at any time.",
   more="Learn more", accept="Accept", refuse="Decline", aut="Business permit no.", vat="VAT",
   other_lang="FR", other_label="Version française", slogan="Your super assistant,<br>one text away.", zones_label="Areas we cover", border="Border"),
}

def head(lang, title, desc, path, alt, extra=""):
    t = T[lang]; p = "/" if lang == "fr" else "/en/"
    nav = "\n".join(f'    <a href="{p}{h if not h.startswith("#") else h}">{l}</a>' for h, l in t["nav"])
    alt_fr, alt_en = (path, alt) if lang == "fr" else (alt, path)
    hreflang = ""
    if alt:
        hreflang = (f'<link rel="alternate" hreflang="fr" href="{SITE}{alt_fr}">\n'
                    f'<link rel="alternate" hreflang="en" href="{SITE}{alt_en}">\n')
    switch = f'<a class="lang" href="{alt or ("/" if lang=="en" else "/en/")}" hreflang="{"en" if lang=="fr" else "fr"}" aria-label="{t["other_label"]}">{t["other_lang"]}</a>'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}{path}">
{hreflang}<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:image" content="{SITE}/assets/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#173B4E">
<script>/* Toujours ouvrir en haut de page ; un lien vers une section y mène une fois, sans rester dans l'adresse */
(function () {{
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  var hash = location.hash;
  if (hash && hash.length > 1) {{
    history.replaceState(null, "", location.pathname + location.search);
    addEventListener("load", function () {{ var el = document.getElementById(hash.slice(1)); if (el) el.scrollIntoView(); }});
  }} else {{
    var top = function () {{ scrollTo(0, 0); }};
    top(); addEventListener("DOMContentLoaded", top); addEventListener("load", function () {{ top(); setTimeout(top, 60); setTimeout(top, 300); }});
    addEventListener("pageshow", function (e) {{ if (e.persisted) top(); }});
  }}
}})();
</script>
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.bunny.net">
<link href="https://fonts.bunny.net/css?family=plus-jakarta-sans:400,500,600,700,800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
{extra}</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="header"><div class="container">
  <a class="logo" href="{p}" aria-label="{t['home_label']}">{LOGO}</a>
  <div class="head-right">{switch}
  <button class="burger" aria-label="{t['menu']}" aria-expanded="false" aria-controls="nav">{I['menu']}</button></div>
  <nav class="nav" id="nav" aria-label="{t['nav_label']}">
{nav}
    <a class="btn btn-primary" href="{p}#contact">{I['phone']} {t['send']}</a>
  </nav>
</div></header>
<main id="main">
"""

def foot(lang):
    t = T[lang]; p = "/" if lang == "fr" else "/en/"
    legal = "/mentions-legales.html"; priv = "/confidentialite.html"
    links = "\n".join(f'        <li><a href="{h if h.startswith("/") else p + h}">{l}</a></li>' for h, l in t["links"])
    return f"""</main>
<footer class="footer motif"><div class="container">
  <div class="foot-top">
    <p class="foot-slogan">{t['slogan']}</p>
    <div class="foot-map"><span>{t['zones_label']}</span>
      <svg class="zone-map" viewBox="0 0 260 200" role="img" aria-label="{t['zones_label']} : Luxembourg, Thionville, Metz">
        <path d="M10 70 C70 60 120 84 250 66" stroke="rgba(255,255,255,.35)" stroke-width="1.5" stroke-dasharray="5 5" fill="none"/>
        <text x="250" y="58" text-anchor="end" font-size="10" fill="rgba(255,255,255,.55)">LU</text><text x="250" y="86" text-anchor="end" font-size="10" fill="rgba(255,255,255,.55)">FR</text>
        <path d="M112 34 C118 70 96 100 104 118 C112 140 132 150 128 176" stroke="#F4C651" stroke-width="3" stroke-linecap="round" fill="none" stroke-dasharray="1 7"/>
        <g font-family="Plus Jakarta Sans,Arial,sans-serif" font-weight="700" font-size="14" fill="#fff">
          <circle cx="112" cy="34" r="8" fill="#F4C651"/><circle cx="112" cy="34" r="15" fill="none" stroke="#F4C651" stroke-opacity=".4" stroke-width="2"/><text x="132" y="39">Luxembourg</text>
          <circle cx="104" cy="118" r="7" fill="#F4C651"/><text x="122" y="123">Thionville</text>
          <circle cx="128" cy="176" r="7" fill="#F4C651"/><text x="146" y="181">Metz</text>
        </g>
      </svg>
    </div>
  </div>
  <div class="foot-grid">
    <div>
      <a class="logo" href="{p}" aria-label="Templus">{LOGO}</a>
      <p style="margin-top:14px">{t['tagline']}</p>
      <div class="socials">
        <a href="https://www.facebook.com/Templus-Metz-109044794131904" aria-label="Facebook" rel="noopener" target="_blank">{I['fb']}</a>
        <a href="https://www.instagram.com/templus_conciergerie_par_sms/" aria-label="Instagram" rel="noopener" target="_blank">{I['ig']}</a>
        <a href="https://www.linkedin.com/company/templus-conciergerie/" aria-label="LinkedIn" rel="noopener" target="_blank">{I['in']}</a>
      </div>
    </div>
    <div>
      <h4>{t['write']}</h4>
      <ul>
        <li>🇫🇷 <a href="sms:{TEL_FR}{SMS_BODY_L[lang]}">{TEL_FR_TXT}</a></li>
        <li>🇱🇺 <a href="sms:{TEL_LU}{SMS_BODY_L[lang]}">{TEL_LU_TXT}</a></li>
        <li><a href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">WhatsApp</a></li>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul>
    </div>
    <div>
      <h4>{t['links_title']}</h4>
      <ul>
{links}
      </ul>
    </div>
    <div class="entity">
      <h4>{t['fr']}</h4>
      <b>Templus</b> – Abderahim Chouhad (EI)<br>33, rue de Jemmapes<br>57100 Thionville<br>
      <small>SIREN 889 932 976</small>
    </div>
    <div class="entity">
      <h4>{t['lu']}</h4>
      <b>Templus</b> – Abderahim Chouhad<br>177, rue de Luxembourg<br>L-8077 Bertrange<br>
      <small>RCS Luxembourg A44832<br>{t['aut']} 10162782/0<br>{t['vat']} LU35531729</small>
    </div>
  </div>
  <div class="foot-bottom">
    <span>© <span data-year></span> Templus. {t['rights']}</span>
    <span><a href="{legal}">{t['legal']}</a> · <a href="{priv}">{t['privacy']}</a> · <button class="linkbtn" type="button" data-cookie-settings>{t['cookies']}</button></span>
  </div>
</div></footer>
<div class="mobile-bar">
  <a class="btn btn-primary" href="sms:{TEL_FR}{SMS_BODY_L[lang]}">{I['sms']} SMS</a>
  <a class="btn btn-wa" href="https://wa.me/{WHATSAPP}" rel="noopener" target="_blank">{I['wa']} WhatsApp</a>
  <a class="btn btn-dark" href="tel:{TEL_FR}" aria-label="{t['call']}">{I['phone']}</a>
</div>
<div class="cookie" role="dialog" aria-live="polite" aria-label="Cookies">
  <p>{t['cookie_txt']} <a href="{priv}">{t['more']}</a></p>
  <div class="actions">
    <button class="btn btn-primary" data-consent="yes">{t['accept']}</button>
    <button class="btn btn-outline" data-consent="no">{t['refuse']}</button>
  </div>
</div>
<script>window.TEMPLUS={{telFr:"{TEL_FR}",telFrTxt:"{TEL_FR_TXT}",telLu:"{TEL_LU}",telLuTxt:"{TEL_LU_TXT}",whatsapp:"{WHATSAPP}"}};</script>
<script src="/assets/main.js" defer></script>
<script src="/assets/chat.js" defer></script>
</body>
</html>
"""

SMS_BODY_L = {"fr": SMS_BODY, "en": "?body=Hello%20Templus%2C%20"}

# fichier source, chemin publié, langue, titre, description, page équivalente dans l'autre langue
PAGES = [
 ("index.html", "/", "fr", "Templus — Assistant terrain pour les professionnels | Luxembourg, Metz, Thionville",
  "Plis et documents, remises de clés, véhicules au garage, courses de bureau : Templus prend en charge les déplacements de vos équipes. Une demande par SMS, un prix confirmé. Luxembourg, Metz, Thionville.", "/en/"),
 ("vehicules.html", "/vehicules.html", "fr", "Prise en charge de véhicules d'entreprise — Templus",
  "Entretien, pneus, contrôle technique, convoyage : Templus conduit vos véhicules d'entreprise au garage et vous les ramène. Luxembourg, Metz, Thionville.", "/en/#vehicles"),
 ("cabinets.html", "/cabinets.html", "fr", "Coursier et assistant terrain pour cabinets et fiduciaires — Templus",
  "Dépôt de plis au tribunal et au greffe, documents clients, courses de bureau : Templus accompagne les cabinets d'avocats, d'audit et les fiduciaires.", "/en/#sectors"),
 ("immobilier.html", "/immobilier.html", "fr", "Remise de clés et assistance terrain pour agences et syndics — Templus",
  "Remises de clés, accueil d'artisans, affichage en copropriété, dépôt de documents : Templus épaule les agences immobilières et les syndics.", "/en/#sectors"),
 ("entreprises.html", "/entreprises.html", "fr", "Assistant terrain pour PME et bureaux — Templus",
  "Courses de bureau, colis, fournitures, petites urgences et conciergerie pour vos salariés : Templus libère vos équipes à Luxembourg, Metz et Thionville.", "/en/#sectors"),
 ("particuliers.html", "/particuliers.html", "fr", "Templus pour les particuliers — Conciergerie par SMS",
  "Courses, garage, pressing, colis… Envoyez un SMS à Templus, un opérateur vous répond en 5 minutes. Sans inscription ni abonnement, paiement sécurisé.", "/en/personal.html"),
 ("recrutement.html", "/recrutement.html", "fr", "Recrutement — Templus", "Rejoignez Templus, l'assistant terrain du Grand Est et du Luxembourg : opérateur / livreur.", None),
 ("mentions-legales.html", "/mentions-legales.html", "fr", "Mentions légales — Templus", "Mentions légales du site templus.co (Templus France et Templus Luxembourg).", None),
 ("confidentialite.html", "/confidentialite.html", "fr", "Politique de confidentialité — Templus", "Comment Templus collecte et protège vos données personnelles.", None),
 ("404.html", "/404.html", "fr", "Page introuvable — Templus", "Cette page n'existe pas.", None),
 ("en/index.html", "/en/", "en", "Templus — On-the-ground assistant for businesses | Luxembourg, Metz, Thionville",
  "Documents, key handovers, vehicles to the garage, office errands: Templus handles your team's runs. One text, a confirmed price. Luxembourg, Metz, Thionville.", "/"),
 ("en/personal.html", "/en/personal.html", "en", "Templus for individuals — Concierge by text",
  "Groceries, car servicing, dry cleaning, parcels… Text Templus and an operator replies within 5 minutes with a price. No sign-up, no subscription.", "/particuliers.html"),
]

def render(text, lang="fr"):
    ctx = dict(TEL_FR=TEL_FR, TEL_FR_TXT=TEL_FR_TXT, TEL_LU=TEL_LU, TEL_LU_TXT=TEL_LU_TXT,
               WHATSAPP=WHATSAPP, EMAIL=EMAIL, SMS_BODY=SMS_BODY_L[lang], SITE=SITE)
    text = re.sub(r"\{\{icon:(\w+)\}\}", lambda m: I[m.group(1)], text)
    text = re.sub(r"\{\{client:([\w-]+)\}\}", lambda m: (ROOT / "assets" / "clients" / f"{m.group(1)}.svg").read_text(encoding="utf-8").strip(), text)
    return re.sub(r"\{\{(\w+)\}\}", lambda m: ctx[m.group(1)], text)

def relativize(html, depth):
    """Chemins relatifs : marche sur templus.co comme sur GitHub Pages (sous-dossier)."""
    up = "../" * depth
    def fix(m):
        attr, url = m.group(1), m.group(2)
        if url == "" : url = "./" if not depth else up
        elif url.startswith("#"): url = ("./" if not depth else up) + url
        else: url = up + url
        if url.startswith("../") and url.endswith("/#"): pass
        return f'{attr}="{url}"'
    html = re.sub(r'(href|src|action)="/(?!/)([^"]*)"', fix, html)
    # "/en/" depuis /en/ -> "./"
    if depth: html = html.replace('href="../en/#', 'href="./#').replace('href="../en/', 'href="')
    return html.replace('href=""', 'href="./"')

def main():
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    shutil.copytree(ROOT / "assets", DIST / "assets")
    vers = {f: hashlib.md5((ROOT / "assets" / f).read_bytes()).hexdigest()[:8] for f in ("style.css", "main.js", "chat.js")}
    for src, path, lang, title, desc, alt in PAGES:
        body = (SRC / src).read_text(encoding="utf-8")
        extra = ""
        if (SRC / (src + ".head")).exists():
            extra = render((SRC / (src + ".head")).read_text(encoding="utf-8"), lang)
        html = head(lang, title, desc, path, alt, extra) + render(body, lang) + foot(lang)
        depth = src.count("/")
        html = relativize(html, depth)
        for f, v in vers.items():
            html = html.replace(f'assets/{f}"', f'assets/{f}?v={v}"')
        out = DIST / src
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
    for f in (SRC / "static").iterdir():
        shutil.copy(f, DIST / f.name)
    print("OK ->", DIST)

if __name__ == "__main__":
    main()
