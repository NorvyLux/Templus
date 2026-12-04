/* ==========================================================
   Templus — assistant guidé (sans IA, sans cookie)
   Guide le visiteur puis ouvre un SMS / WhatsApp pré-rempli.
   ========================================================== */
(function () {
  const C = window.TEMPLUS || {};
  const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---- Contenus (FR / EN) -----------------------------------------------
  const EN = document.documentElement.lang === "en";
  const L = EN ? {
    fab: "A mission for us?", title: "Templus assistant", sub: "Prepare your request in 30 s",
    restart: "Start again", close: "Close", hello: "Hi 👋 I'm the Templus assistant.<br>How can I help?",
    request: "📝 Make a request", price: "💶 How much is it?", zones: "📍 Where do you operate?", hours: "🕖 Opening hours",
    pay: "🔒 Payment", signup: "❓ Do I need to sign up?", another: "Another question", listen: "Go ahead:",
    what: "Happy to help! What do you need?", city: "Which city?", when: "When?",
    details: "Add a few details if you like (optional).", detailsLabel: "Details", skip: "Skip", next: "Continue →",
    ready: "Perfect! Here is your request, ready to send:", reply: "An operator will reply within about 5 minutes with a price.",
    sms: "Send by text", wa: "Send by WhatsApp", copy: "Copy text", copied: "Copied ✓", nocopy: "Copy not available", again: "New request",
    hello_msg: "Hello Templus, ", in: " in ", otherCity: "Other city",
    pro: "🏢 Business request", perso: "🙋 Personal request", proWhat: "Sure! What kind of mission?", proHello: "Hello Templus (business request), ",
    proDetails: "Add your company name and a few details (optional)."
  } : {
    fab: "Une mission à nous confier\u00a0?", title: "Assistant Templus", sub: "Préparez votre demande en 30 s",
    restart: "Recommencer", close: "Fermer", hello: "Bonjour 👋 Je suis l'assistant Templus.<br>Que puis-je faire pour vous&nbsp;?",
    request: "📝 Faire une demande", price: "💶 Combien ça coûte ?", zones: "📍 Où intervenez-vous ?", hours: "🕖 Vos horaires",
    pay: "🔒 Le paiement", signup: "❓ Faut-il s'inscrire ?", another: "Une autre question", listen: "Je vous écoute :",
    what: "Avec plaisir&nbsp;! De quoi avez-vous besoin&nbsp;?", city: "Dans quelle ville&nbsp;?", when: "Pour quand&nbsp;?",
    details: "Ajoutez quelques précisions si vous le souhaitez (facultatif).", detailsLabel: "Précisions", skip: "Passer", next: "Continuer →",
    ready: "Parfait&nbsp;! Voici votre demande, prête à envoyer&nbsp;:", reply: "Un opérateur vous répond en 5 minutes environ avec un prix.",
    sms: "Envoyer par SMS", wa: "Envoyer par WhatsApp", copy: "Copier le texte", copied: "Copié ✓", nocopy: "Copie impossible", again: "Nouvelle demande",
    hello_msg: "Bonjour Templus, ", in: " à ", otherCity: "Autre ville",
    pro: "🏢 Demande professionnelle", perso: "🙋 Demande personnelle", proWhat: "Très bien&nbsp;! Quel type de mission&nbsp;?", proHello: "Bonjour Templus (demande professionnelle), ",
    proDetails: "Indiquez le nom de votre entreprise et quelques précisions (facultatif)."
  };
  const SERVICES_PRO = EN ? [
    { id: "vehicule", label: "🚗 Vehicle (garage, tyres, inspection)", ask: "we need a vehicle taken care of" },
    { id: "docs", label: "📄 Documents & mail", ask: "we need documents delivered or collected" },
    { id: "cles", label: "🔑 Key handover", ask: "we need a key handover" },
    { id: "bureau", label: "📦 Office errands & parcels", ask: "we need an office errand" },
    { id: "autre", label: "✨ Other mission", ask: "we have a mission for you" }
  ] : [
    { id: "vehicule", label: "🚗 Véhicule (garage, pneus, CT)", ask: "nous avons besoin d'une prise en charge de véhicule" },
    { id: "docs", label: "📄 Plis & documents", ask: "nous avons un pli ou des documents à déposer ou récupérer" },
    { id: "cles", label: "🔑 Remise de clés", ask: "nous avons besoin d'une remise de clés" },
    { id: "bureau", label: "📦 Courses & colis de bureau", ask: "nous avons besoin d'une course pour le bureau" },
    { id: "autre", label: "✨ Autre mission", ask: "nous avons une mission à vous confier" }
  ];
  const HINTS_PRO = EN ? "E.g. company, address, deadline, contact on site…" : "Ex. : entreprise, adresse, délai, contact sur place…";
  const SERVICES = EN ? [
    { id: "courses", label: "🛒 Groceries & delivery", ask: "I need groceries or a delivery" },
    { id: "vehicule", label: "🚗 Car servicing", ask: "I need my car serviced" },
    { id: "pressing", label: "👔 Dry cleaning", ask: "I need a dry cleaning drop-off or pick-up" },
    { id: "colis", label: "📦 Parcels & mail", ask: "I need help with a parcel or mail" },
    { id: "pharmacie", label: "💊 Pharmacy", ask: "I need a pharmacy run" },
    { id: "demarches", label: "📄 Paperwork", ask: "I need help with some paperwork" },
    { id: "autre", label: "✨ Something else", ask: "I need a service" }
  ] : [
    { id: "courses", label: "🛒 Courses & livraison", ask: "j'aurais besoin de courses ou d'une livraison" },
    { id: "vehicule", label: "🚗 Entretien du véhicule", ask: "j'aurais besoin d'un entretien pour mon véhicule" },
    { id: "pressing", label: "👔 Pressing", ask: "j'aurais besoin d'un dépôt ou d'un retrait au pressing" },
    { id: "colis", label: "📦 Colis & courrier", ask: "j'aurais besoin d'aide pour un colis ou du courrier" },
    { id: "pharmacie", label: "💊 Pharmacie", ask: "j'aurais besoin d'un passage en pharmacie" },
    { id: "demarches", label: "📄 Démarches", ask: "j'aurais besoin d'aide pour une démarche" },
    { id: "autre", label: "✨ Autre chose", ask: "j'aurais besoin d'un service" }
  ];
  const VILLES = EN ? ["Luxembourg", "Metz", "Thionville", L.otherCity] : ["Metz", "Thionville", "Luxembourg", L.otherCity];
  const QUAND = EN ? ["As soon as possible", "Today", "Tomorrow", "This week"] : ["Dès que possible", "Aujourd'hui", "Demain", "Cette semaine"];
  const HINTS = EN ? {
    courses: "E.g. shopping list, preferred shop, delivery time…", vehicule: "E.g. make, model, registration, type of service…",
    pressing: "E.g. number of items, usual dry cleaner…", colis: "E.g. drop-off or pick-up, parcel point, size…",
    pharmacie: "E.g. prescription to collect, pharmacy…", demarches: "E.g. which office, which document…", autre: "Describe what you need in a few words…"
  } : {
    courses: "Ex. : liste de courses, magasin préféré, heure de livraison…", vehicule: "Ex. : marque, modèle, immatriculation, type d'entretien…",
    pressing: "Ex. : nombre de pièces, pressing habituel…", colis: "Ex. : dépôt ou retrait, point relais, taille du colis…",
    pharmacie: "Ex. : ordonnance à récupérer, pharmacie…", demarches: "Ex. : quel organisme, quel document…", autre: "Décrivez votre besoin en quelques mots…"
  };
  const FAQ = EN ? {
    prix: "It depends on the request and the area. Delivery usually costs <b>between €5 and €10</b>. Products and services (groceries, garage…) are charged at their price. <b>You always know the total before approving</b>, with no subscription.",
    zones: "We operate in <b>Luxembourg</b>, <b>Metz</b> and <b>Thionville</b> and their surroundings.",
    horaires: "We're available <b>from 7am to 8pm</b>, and an operator replies within about <b>5 minutes</b>.",
    paiement: "You receive a <b>secure payment link</b> by text (Paytweak, PCI-DSS certified). We never see your card details. You only pay once you've approved the price.",
    inscription: "No sign-up, no app. A simple text is enough. We also reply on WhatsApp."
  } : {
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
      <span class="tp-fab-txt">${L.fab}</span>
    </button>
    <section class="tp-panel" id="tp-panel" role="dialog" aria-label="${L.title}" hidden>
      <header class="tp-head">
        <span class="tp-av" aria-hidden="true"><svg viewBox="0 0 115 131"><defs><linearGradient id="chatav" x1="40" y1="28" x2="112" y2="112" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F7E80E"/><stop offset=".5" stop-color="#F8C80C"/><stop offset="1" stop-color="#F27A06"/></linearGradient><linearGradient id="chatavs" x1="0" y1="0" x2="30" y2="52" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#F9DC10"/><stop offset="1" stop-color="#F6C70C"/></linearGradient></defs><g fill="url(#chatavs)"><rect x="1.3" y="8" width="8.3" height="8.3" rx="2"/><rect x="26" y="1.6" width="11.5" height="11.5" rx="2.6"/><rect x="11.2" y="17.8" width="18.3" height="18.3" rx="3.8"/><rect x="0" y="40.6" width="10.9" height="11.6" rx="2.6"/></g><path fill="url(#chatav)" d="M42.5 20H63Q68.3 20 68.3 25.5V34.5H102Q114.1 34.5 114.1 46.5V96Q114.1 116 94 116H68.5Q70.5 123 75 130.5Q61 126.5 51 120Q37.5 112 36.9 96V75H23Q17.9 75 17.9 70V48.5Q17.9 43.5 23 43.5H36.9V26Q36.9 20 42.5 20Z"/></svg></span>
        <div><b>${L.title}</b><small>${L.sub}</small></div>
        <button class="tp-restart" type="button" aria-label="${L.restart}" title="${L.restart}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg></button>
        <button class="tp-close" type="button" aria-label="${L.close}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg></button>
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
    await bot(L.hello);
    menu();
  }
  function menu() {
    choices([
      { label: L.pro, value: "pro", primary: true },
      { label: L.perso, value: "demande" },
      { label: L.price, value: "prix" },
      { label: L.zones, value: "zones" },
      { label: L.hours, value: "horaires" },
      { label: L.pay, value: "paiement" },
      { label: L.signup, value: "inscription" }
    ], v => v === "pro" ? askPro() : v === "demande" ? askService() : answer(v));
  }
  async function answer(key) {
    await bot(FAQ[key]);
    choices([
      { label: L.pro, value: "pro", primary: true },
      { label: L.perso, value: "demande" },
      { label: L.another, value: "menu" }
    ], v => v === "pro" ? askPro() : v === "demande" ? askService() : (bot(L.listen).then(menu)));
  }
  async function askPro() {
    state.pro = true;
    await bot(L.proWhat);
    choices(SERVICES_PRO.map(s => ({ label: s.label, value: s.id })), id => {
      state.service = SERVICES_PRO.find(s => s.id === id);
      askVille();
    });
  }
  async function askService() {
    state.pro = false;
    await bot(L.what);
    choices(SERVICES.map(s => ({ label: s.label, value: s.id })), id => {
      state.service = SERVICES.find(s => s.id === id);
      askVille();
    });
  }
  async function askVille() {
    await bot(L.city);
    choices(VILLES, v => { state.ville = v; askQuand(); });
  }
  async function askQuand() {
    await bot(L.when);
    choices(QUAND, v => { state.quand = v; askDetails(); });
  }
  async function askDetails() {
    await bot(state.pro ? L.proDetails : L.details);
    actions.innerHTML = `
      <form class="tp-form">
        <label class="tp-sr" for="tp-details">${L.detailsLabel}</label>
        <textarea id="tp-details" rows="2" maxlength="400" placeholder="${esc(state.pro ? HINTS_PRO : HINTS[state.service.id])}"></textarea>
        <div class="tp-row">
          <button type="button" class="tp-choice tp-skip">${L.skip}</button>
          <button type="submit" class="tp-choice tp-primary">${L.next}</button>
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
    let m = (state.pro ? L.proHello : L.hello_msg) + state.service.ask;
    if (state.ville !== L.otherCity) m += L.in + state.ville;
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
    await bot(`${L.ready}<div class="tp-recap">${esc(msg)}</div>${L.reply}`);
    actions.innerHTML = `
      <div class="tp-send">
        <a class="tp-btn tp-btn-sms" href="${sms}">${L.sms} <small>${esc(lux ? C.telLuTxt : C.telFrTxt)}</small></a>
        <a class="tp-btn tp-btn-wa" href="${wa}" target="_blank" rel="noopener">${L.wa}</a>
        <div class="tp-row">
          <button type="button" class="tp-choice tp-copy">${L.copy}</button>
          <button type="button" class="tp-choice tp-again">${L.again}</button>
        </div>
      </div>`;
    requestAnimationFrame(() => { const last = log.lastElementChild; if (last) last.scrollIntoView({ block: "start" }); });
    actions.querySelector(".tp-again").addEventListener("click", start);
    const copy = actions.querySelector(".tp-copy");
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(msg); copy.textContent = L.copied; }
      catch (e) { copy.textContent = L.nocopy; }
    });
    actions.querySelectorAll(".tp-btn").forEach(a => a.addEventListener("click", () => {
      if (window.gtag) gtag("event", "chat_envoi", { canal: a.classList.contains("tp-btn-wa") ? "whatsapp" : "sms", service: state.service.id, ville: state.ville, pro: !!state.pro });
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
