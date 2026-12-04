# Templus — site templus.co

Site de Templus, assistant terrain pour les professionnels (véhicules, plis, clés, courses de bureau) avec une offre particuliers, à Luxembourg, Metz et Thionville. Site statique + `contact.php`, prévu pour l'hébergement OVH.

## Organisation

| Dossier / fichier | Rôle |
|---|---|
| `site/` | **Le site prêt à mettre en ligne** (contenu à copier dans `www` chez OVH) |
| `src/` | Contenu de chaque page (sans en-tête ni pied de page) + fichiers statiques (`.htaccess`, `contact.php`, `robots.txt`, `sitemap.xml`) |
| `assets/` | CSS, JavaScript, logo, favicon |
| `build.py` | Assemble les pages : en-tête et pied communs, numéros de téléphone, icônes → `site/` |

## Modifier le site

1. Modifier un fichier dans `src/` ou `assets/` (les numéros, l'e-mail et WhatsApp sont en haut de `build.py`).
2. Lancer `python3 build.py` (Python 3, aucune dépendance).
3. Mettre en ligne le contenu de `site/`.

## Mise en ligne

```
TEMPLUS — NOUVEAU SITE (statique, prêt pour OVH)
=================================================

CONTENU
  index.html              Page d'accueil (héros, comment ça marche, services, tarifs, zones, FAQ, contact)
  recrutement.html        Offre opérateur / livreur + formulaire de candidature (CV en pièce jointe)
  mentions-legales.html   Les 2 établissements (France EI SIREN 889 932 976 / Luxembourg RCS A44832)
  confidentialite.html    Politique RGPD
  404.html                Page d'erreur
  contact.php             Envoi des formulaires par e-mail vers info@templus.co
  .htaccess               HTTPS, redirections des anciennes URL WordPress, sécurité, cache
  robots.txt, sitemap.xml Référencement
  assets/                 Feuille de style, script, logo, favicon

MISE EN LIGNE SUR OVH (hébergement web)
  1. Sauvegardez l'ancien site WordPress (FTP + base de données) depuis l'espace client OVH.
  2. Connectez-vous en FTP (FileZilla) et videz le dossier « www » (gardez la sauvegarde !).
  3. Envoyez TOUT le contenu du dossier « site » de ce dépôt dans « www », y compris le fichier caché .htaccess.
  4. Vérifiez dans l'espace client OVH que la version PHP est 7.4 ou plus (8.x conseillé).
  5. Créez si besoin l'adresse no-reply@templus.co (ou modifiez $FROM dans contact.php).
  6. Testez : https://templus.co, le formulaire de contact, et https://templus.co/faq/
     (doit rediriger vers la FAQ de la nouvelle page).

RÉGLAGES RAPIDES
  - Numéros, WhatsApp, e-mail : en haut de build.py (puis relancer « python3 build.py »)
    ou directement par rechercher/remplacer dans les fichiers .html.
  - Google Analytics : mettre l'identifiant G-XXXX dans assets/main.js (const GA_ID).
    Il ne se charge qu'après acceptation dans le bandeau cookies.
  - Logo : remplacer le dessin vectoriel par votre fichier si vous préférez.

À COMPLÉTER
  - Médiateur de la consommation (France) dans mentions-legales.html : obligatoire.
  - Vérifier que le numéro WhatsApp est bien le +33 7 49 54 32 10.
```
