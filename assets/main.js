/* ==========================================================
   Templus — scripts
   ========================================================== */
// --- Réglages -------------------------------------------------
// Identifiant Google Analytics 4 (ex. "G-XXXXXXX"). Laisser vide pour ne rien charger.
const GA_ID = "";
// --------------------------------------------------------------

(function () {
  // Menu mobile
  const burger = document.querySelector(".burger");
  const nav = document.querySelector(".nav");
  if (burger && nav) {
    burger.addEventListener("click", () => {
      const open = nav.classList.toggle("open");
      burger.setAttribute("aria-expanded", open);
    });
    nav.querySelectorAll("a").forEach(a => a.addEventListener("click", () => {
      nav.classList.remove("open");
      burger.setAttribute("aria-expanded", "false");
    }));
  }

  // Liens vers une section de la même page : défilement sans ajouter #section à l'adresse
  // (sinon un rechargement ramène à cette section, souvent en bas de page)
  document.addEventListener("click", e => {
    const a = e.target.closest('a[href*="#"]');
    if (!a || a.hasAttribute("data-open-chat")) return;
    const url = new URL(a.href, location.href);
    if (url.pathname !== location.pathname || url.search !== location.search || url.hash.length < 2) return;
    const el = document.getElementById(decodeURIComponent(url.hash.slice(1)));
    if (!el) return;
    e.preventDefault();
    el.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    if (el.id === "main") el.setAttribute("tabindex", "-1"), el.focus({ preventScroll: true });
  });

  // Ombre de l'en-tête au défilement
  const header = document.querySelector(".header");
  const onScroll = () => header && header.classList.toggle("scrolled", window.scrollY > 10);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // Apparition des blocs
  const els = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { threshold: .12 });
    els.forEach(el => io.observe(el));
  } else {
    els.forEach(el => el.classList.add("in"));
  }

  // Vidéo : lecture seulement quand elle est visible (économise la batterie et les données)
  document.querySelectorAll("video.promo").forEach(v => {
    const reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) { v.controls = true; return; }
    if (!("IntersectionObserver" in window)) { v.play().catch(() => {}); return; }
    new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { v.play().catch(() => { v.controls = true; }); } else v.pause();
    }), { threshold: .35 }).observe(v);
  });

  // Calculateur de temps gagné
  const ct = document.getElementById("c-trips");
  if (ct) {
    const EN = document.documentElement.lang === "en";
    const $ = id => document.getElementById(id);
    const fmt = n => Math.round(n).toLocaleString(EN ? "en-GB" : "fr-FR");
    const calc = () => {
      const trips = +ct.value, min = +$("c-min").value, rate = +$("c-rate").value;
      const hours = trips * 52 / 12 * min / 60;
      $("o-trips").textContent = trips;
      $("o-min").textContent = min >= 60 ? (Math.floor(min / 60) + " h" + (min % 60 ? " " + (min % 60) : "")) : min + " min";
      $("o-rate").textContent = EN ? "€" + rate : rate + " €";
      $("r-hours").textContent = fmt(hours) + " h";
      $("r-cost").textContent = EN ? "€" + fmt(hours * rate) : fmt(hours * rate) + " €";
    };
    ["c-trips", "c-min", "c-rate"].forEach(id => $(id).addEventListener("input", calc));
    calc();
  }

  // Année du pied de page
  document.querySelectorAll("[data-year]").forEach(el => el.textContent = new Date().getFullYear());

  // Consentement cookies (RGPD) : rien n'est chargé avant le clic sur « Accepter »
  const KEY = "templus-consent";
  const banner = document.querySelector(".cookie");
  const read = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const save = v => { try { localStorage.setItem(KEY, v); } catch (e) {} };
  const loadGA = () => {
    if (!GA_ID || window.__gaLoaded) return;
    window.__gaLoaded = true;
    const s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag("js", new Date());
    gtag("config", GA_ID, { anonymize_ip: true });
  };
  const choice = read();
  if (choice === "yes") loadGA();
  if (!choice && banner && GA_ID) banner.classList.add("show");
  document.querySelectorAll("[data-consent]").forEach(btn => btn.addEventListener("click", () => {
    const v = btn.dataset.consent;
    save(v);
    banner && banner.classList.remove("show");
    if (v === "yes") loadGA();
  }));
  document.querySelectorAll("[data-cookie-settings]").forEach(btn => btn.addEventListener("click", () => {
    if (banner) banner.classList.add("show");
  }));

  // Formulaires (contact.php)
  document.querySelectorAll("form[data-ajax]").forEach(form => {
    form.addEventListener("submit", async e => {
      e.preventDefault();
      const msg = form.querySelector(".form-msg");
      const btn = form.querySelector("button[type=submit]");
      msg.className = "form-msg";
      btn.disabled = true;
      const label = btn.innerHTML;
      btn.textContent = document.documentElement.lang === "en" ? "Sending…" : "Envoi…";
      try {
        const r = await fetch(form.action, { method: "POST", body: new FormData(form), headers: { "Accept": "application/json" } });
        const data = await r.json().catch(() => ({}));
        if (r.ok && data.ok) {
          form.reset();
          msg.textContent = data.message || "Merci ! Nous revenons vers vous très vite.";
          msg.classList.add("ok");
        } else {
          throw new Error(data.message || "Erreur");
        }
      } catch (err) {
        msg.textContent = (err && err.message && err.message !== "Erreur" && err.message !== "Failed to fetch") ? err.message : (document.documentElement.lang === "en" ? "Sending failed. Please email us at info@templus.co." : "L'envoi n'a pas abouti. Écrivez-nous directement à info@templus.co.");
        msg.classList.add("err");
      } finally {
        btn.disabled = false;
        btn.innerHTML = label;
      }
    });
  });
})();
