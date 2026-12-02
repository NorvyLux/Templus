/* ==========================================================
   Templus — assistant guidé (sans IA, sans cookie)
   Guide le visiteur puis ouvre un SMS / WhatsApp pré-rempli.
   ========================================================== */
(function () {
  const C = window.TEMPLUS || {};
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---- Contenus ---------------------------------------------------------
  const SERVICES = [
    { id: "courses", label: "🛒 Courses & livraison", ask: "j'aurais besoin de courses ou d'une livraison" },
    { id: "vehicule", label: "🚗 Entretien du véhicule", ask: "j'aurais besoin d'un entretien pour mon véhicule" },
    { id: "pressing", label: "👔 Pressing", ask: "j'aurais besoin d'un dépôt ou d'un retrait au pressing" },
    { id: "colis", label: "📦 Colis & courrier", ask: "j'aurais besoin d'aide pour un colis ou du courrier" },
    { id: "pharmacie", label: "💊 Pharmacie", ask: "j'aurais besoin d'un passage en pharmacie" },
    { id: "demarches", label: "📄 Démarches", ask: "j'aurais besoin d'aide pour une démarche" },
    { id: "autre", label: "✨ Autre chose", ask: "j'aurais besoin d'un service" }
  ];
  const VILLES = ["Metz", "Thionville", "Luxembourg", "Autre ville"];
  const QUAND = ["Dès que possible", "Aujourd'hui", "Demain", "Cette semaine"];
  const HINTS = {
    courses: "Ex. : liste de courses, magasin préféré, heure de livraison…",
    vehicule: "Ex. : marque, modèle, immatriculation, type d'entretien…",
    pressing: "Ex. : nombre de pièces, pressing habituel…",
    colis: "Ex. : dépôt ou retrait, point relais, taille du colis…",
    pharmacie: "Ex. : ordonnance à récupérer, pharmacie…",
    demarches: "Ex. : quel organisme, quel document…",
    autre: "Décrivez votre besoin en quelques mots…"
  };
  const FAQ = {
    prix: "Le prix dépend de la demande et de la zone. La livraison coûte en général <b>entre 5 et 10 €</b>. Les produits ou prestations (courses, garage…) sont facturés à leur prix. <b>Vous connaissez toujours le montant avant de valider</b>, sans abonnement.",
    zones: "Nous intervenons à <b>Metz</b>, <b>Thionville</b> et <b>Luxembourg</b>, ainsi qu'aux alentours.",
    horaires: "Nous sommes disponibles <b>de 7h à 20h</b>, et un opérateur vous répond en <b>5 minutes</b> environ.",
    paiement: "Vous recevez un <b>lien de paiement sécurisé</b> par SMS (Paytweak, certifié PCI-DSS). Vos coordonnées bancaires ne nous sont jamais visibles. Vous ne payez qu'après avoir validé le prix.",
    inscription: "Aucune inscription, aucune application. Un simple SMS suffit. Nous répondons aussi sur WhatsApp."
  };

  // ---- Interface --------------------------------------------------------
  const root = document.createElement("div");
  root.className = "tp-chat";
  root.innerHTML = `
    <button class="tp-fab" type="button" aria-expanded="false" aria-controls="tp-panel">
      <span class="tp-fab-ico" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M8 9h8M8 13h5"/></svg></span>
      <span class="tp-fab-txt">Besoin d'un coup de main&nbsp;?</span>
    </button>
    <section class="tp-panel" id="tp-panel" role="dialog" aria-label="Assistant Templus" hidden>
      <header class="tp-head">
        <span class="tp-av" aria-hidden="true"><svg viewBox="0 0 48 48"><rect x="7" y="8" width="5" height="5" rx="1" fill="#F4C651"/><rect x="14" y="5" width="4" height="4" rx="1" fill="#F4C651"/><path d="M22 12h9a10 10 0 0 1 10 10v3a10 10 0 0 1-10 10h-6l-8 6 1.5-7A10 10 0 0 1 12 25v-3a10 10 0 0 1 10-10z" fill="#F4C651"/></svg></span>
        <div><b>Assistant Templus</b><small>Préparez votre demande en 30 s</small></div>
        <button class="tp-restart" type="button" aria-label="Recommencer" title="Recommencer"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg></button>
        <button class="tp-close" type="button" aria-label="Fermer"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
      </header>
      <div class="tp-log" aria-live="polite"></div>
      <div class="tp-actions"></div>
    </section>`;
  document.body.appendChild(root);

  const fab = root.querySelector(".tp-fab");
  const panel = root.querySelector(".tp-panel");
  const log = root.querySelector(".tp-log");
  const actions = root.querySelector(".tp-actions");
  let state = {};
  let started = false;

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const scroll = () => { log.scrollTop = log.scrollHeight; };

  function bot(html) {
    return new Promise(res => {
      const typing = document.createElement("div");
      typing.className = "tp-msg tp-bot tp-typing";
      typing.innerHTML = "<i></i><i></i><i></i>";
      log.appendChild(typing); scroll();
      setTimeout(() => {
        typing.classList.remove("tp-typing");
        typing.innerHTML = html;
        scroll(); res();
      }, reduce ? 0 : 450);
    });
  }
  function me(text) {
    const d = document.createElement("div");
    d.className = "tp-msg tp-me";
    d.textContent = text;
    log.appendChild(d); scroll();
  }
  function choices(list, cb) {
    actions.innerHTML = "";
    const wrap = document.createElement("div");
    wrap.className = "tp-choices";
    list.forEach(item => {
      const o = typeof item === "string" ? { label: item, value: item } : item;
      const b = document.createElement("button");
      b.type = "button";
      b.className = "tp-choice" + (o.primary ? " tp-primary" : "");
      b.textContent = o.label;
      b.addEventListener("click", () => { actions.innerHTML = ""; me(o.label); cb(o.value !== undefined ? o.value : o.label, o); });
      wrap.appendChild(b);
    });
    actions.appendChild(wrap);
    requestAnimationFrame(scroll);
    const first = wrap.querySelector("button");
    if (first && panel.contains(document.activeElement)) first.focus({ preventScroll: true });
  }

  // ---- Parcours ---------------------------------------------------------
  async function start() {
    state = {};
    log.innerHTML = ""; actions.innerHTML = "";
    await bot("Bonjour 👋 Je suis l'assistant Templus.<br>Que puis-je faire pour vous&nbsp;?");
    menu();
  }
  function menu() {
    choices([
      { label: "📝 Faire une demande", value: "demande", primary: true },
      { label: "💶 Combien ça coûte ?", value: "prix" },
      { label: "📍 Où intervenez-vous ?", value: "zones" },
      { label: "🕖 Vos horaires", value: "horaires" },
      { label: "🔒 Le paiement", value: "paiement" },
      { label: "❓ Faut-il s'inscrire ?", value: "inscription" }
    ], v => v === "demande" ? askService() : answer(v));
  }
  async function answer(key) {
    await bot(FAQ[key]);
    choices([
      { label: "📝 Faire une demande", value: "demande", primary: true },
      { label: "Une autre question", value: "menu" }
    ], v => v === "demande" ? askService() : (bot("Je vous écoute :").then(menu)));
  }
  async function askService() {
    await bot("Avec plaisir&nbsp;! De quoi avez-vous besoin&nbsp;?");
    choices(SERVICES.map(s => ({ label: s.label, value: s.id })), id => {
      state.service = SERVICES.find(s => s.id === id);
      askVille();
    });
  }
  async function askVille() {
    await bot("Dans quelle ville&nbsp;?");
    choices(VILLES, v => { state.ville = v; askQuand(); });
  }
  async function askQuand() {
    await bot("Pour quand&nbsp;?");
    choices(QUAND, v => { state.quand = v; askDetails(); });
  }
  async function askDetails() {
    await bot("Ajoutez quelques précisions si vous le souhaitez (facultatif).");
    actions.innerHTML = `
      <form class="tp-form">
        <label class="tp-sr" for="tp-details">Précisions</label>
        <textarea id="tp-details" rows="2" maxlength="400" placeholder="${esc(HINTS[state.service.id])}"></textarea>
        <div class="tp-row">
          <button type="button" class="tp-choice tp-skip">Passer</button>
          <button type="submit" class="tp-choice tp-primary">Continuer →</button>
        </div>
      </form>`;
    const form = actions.querySelector("form");
    const ta = form.querySelector("textarea");
    ta.focus({ preventScroll: true });
    requestAnimationFrame(scroll);
    const go = txt => { actions.innerHTML = ""; if (txt) me(txt); state.details = txt; recap(); };
    form.addEventListener("submit", e => { e.preventDefault(); go(ta.value.trim()); });
    form.querySelector(".tp-skip").addEventListener("click", () => go(""));
    ta.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); } });
  }
  function message() {
    let m = `Bonjour Templus, ${state.service.ask}`;
    if (state.ville !== "Autre ville") m += ` à ${state.ville}`;
    m += `, ${state.quand.toLowerCase()}.`;
    if (state.details) m += ` ${state.details}`;
    return m;
  }
  async function recap() {
    const msg = message();
    const lux = state.ville === "Luxembourg";
    const tel = lux ? C.telLu : C.telFr;
    const sms = `sms:${tel}?body=${encodeURIComponent(msg)}`;
    const wa = `https://wa.me/${C.whatsapp}?text=${encodeURIComponent(msg)}`;
    await bot(`Parfait&nbsp;! Voici votre demande, prête à envoyer&nbsp;:<div class="tp-recap">${esc(msg)}</div>Un opérateur vous répond en 5 minutes environ avec un prix.`);
    actions.innerHTML = `
      <div class="tp-send">
        <a class="tp-btn tp-btn-sms" href="${sms}">Envoyer par SMS <small>${esc(lux ? C.telLuTxt : C.telFrTxt)}</small></a>
        <a class="tp-btn tp-btn-wa" href="${wa}" target="_blank" rel="noopener">Envoyer par WhatsApp</a>
        <div class="tp-row">
          <button type="button" class="tp-choice tp-copy">Copier le texte</button>
          <button type="button" class="tp-choice tp-again">Nouvelle demande</button>
        </div>
      </div>`;
    requestAnimationFrame(() => { const last = log.lastElementChild; if (last) last.scrollIntoView({ block: "start" }); });
    actions.querySelector(".tp-again").addEventListener("click", start);
    const copy = actions.querySelector(".tp-copy");
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(msg); copy.textContent = "Copié ✓"; }
      catch (e) { copy.textContent = "Copie impossible"; }
    });
    actions.querySelectorAll(".tp-btn").forEach(a => a.addEventListener("click", () => {
      if (window.gtag) gtag("event", "chat_envoi", { canal: a.classList.contains("tp-btn-wa") ? "whatsapp" : "sms", service: state.service.id, ville: state.ville });
    }));
  }

  // ---- Ouverture / fermeture --------------------------------------------
  function open() {
    panel.hidden = false;
    root.classList.add("open");
    fab.setAttribute("aria-expanded", "true");
    if (!started) { started = true; start(); }
    setTimeout(() => { const b = actions.querySelector("button, textarea"); (b || panel.querySelector(".tp-close")).focus({ preventScroll: true }); }, reduce ? 0 : 500);
  }
  function close() {
    panel.hidden = true;
    root.classList.remove("open");
    fab.setAttribute("aria-expanded", "false");
    fab.focus({ preventScroll: true });
  }
  fab.addEventListener("click", () => panel.hidden ? open() : close());
  root.querySelector(".tp-close").addEventListener("click", close);
  root.querySelector(".tp-restart").addEventListener("click", start);
  document.addEventListener("keydown", e => { if (e.key === "Escape" && !panel.hidden) close(); });
  document.querySelectorAll("[data-open-chat]").forEach(el => el.addEventListener("click", e => { e.preventDefault(); open(); }));

  // Réduit la bulle à l'icône après quelques secondes de défilement
  let shrinkT;
  window.addEventListener("scroll", () => {
    clearTimeout(shrinkT);
    shrinkT = setTimeout(() => root.classList.toggle("compact", window.scrollY > 400), 120);
  }, { passive: true });
})();
