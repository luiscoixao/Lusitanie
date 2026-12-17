/* Moteur de recherche Lusitanie : loupe dans la barre du haut, index chargé à la première ouverture. */
(function () {
  var index = null, chargement = null, fenetre, champ, liste, info;

  function norm(s) {
    return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[’']/g, " ");
  }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }

  function charger() {
    if (index) return Promise.resolve(index);
    if (!chargement) {
      chargement = fetch("assets/recherche.json").then(function (r) { return r.json(); }).then(function (d) {
        d.forEach(function (a) { a.nt = norm(a.t); a.ne = norm(a.e); a.nx = norm(a.x); });
        return (index = d);
      });
    }
    return chargement;
  }

  function extrait(a, mots) {
    var i = a.nx.indexOf(mots[0]);
    if (i < 0) return esc(a.e);
    var debut = Math.max(0, i - 70), fin = Math.min(a.x.length, i + 150);
    if (debut > 0) { var sp = a.x.indexOf(" ", debut); if (sp > 0 && sp < i) debut = sp + 1; }
    if (fin < a.x.length) { var sf = a.x.lastIndexOf(" ", fin); if (sf > i) fin = sf; }
    var t = (debut > 0 ? "… " : "") + a.x.slice(debut, fin) + (fin < a.x.length ? " …" : "");
    return esc(t);
  }

  function chercher() {
    var q = norm(champ.value).trim();
    if (q.length < 2) { liste.innerHTML = ""; info.textContent = ""; return; }
    var mots = q.split(/\s+/).filter(function (m) { return m.length > 1; });
    if (!mots.length) return;
    charger().then(function (d) {
      var res = [];
      d.forEach(function (a) {
        var score = 0;
        for (var k = 0; k < mots.length; k++) {
          var m = mots[k], s = 0;
          if (a.nt.indexOf(m) >= 0) s += 10;
          if (a.ne.indexOf(m) >= 0) s += 4;
          if (a.nx.indexOf(m) >= 0) s += 1 + Math.min(5, a.nx.split(m).length - 1) * 0.3;
          if (!s) return; // tous les mots doivent être présents
          score += s;
        }
        res.push([score, a]);
      });
      res.sort(function (x, y) { return y[0] - x[0]; });
      info.textContent = res.length ? res.length + (res.length > 1 ? " articles" : " article") : "Aucun article ne correspond à cette recherche.";
      liste.innerHTML = res.slice(0, 30).map(function (r) {
        var a = r[1];
        return '<li><a href="' + a.u + '"><span class="surtitre">' + esc(a.r) + "</span><strong>" + esc(a.t) +
          "</strong><span class=\"r-extrait\">" + extrait(a, mots) + '</span><span class="r-date">' + esc(a.d) + "</span></a></li>";
      }).join("");
    }).catch(function () { info.textContent = "La recherche est indisponible pour le moment."; });
  }

  function construire() {
    fenetre = document.createElement("div");
    fenetre.className = "recherche";
    fenetre.hidden = true;
    fenetre.setAttribute("role", "dialog");
    fenetre.setAttribute("aria-modal", "true");
    fenetre.setAttribute("aria-label", "Rechercher sur Lusitanie");
    fenetre.innerHTML = '<div class="recherche-boite"><div class="recherche-champ">' +
      '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><line x1="15.5" y1="15.5" x2="21" y2="21"/></svg>' +
      '<input type="search" placeholder="Rechercher un article, un nom, un lieu…" autocomplete="off" aria-label="Rechercher">' +
      '<button type="button" class="recherche-fermer" aria-label="Fermer">×</button></div>' +
      '<p class="recherche-info" aria-live="polite"></p><ul class="recherche-resultats"></ul></div>';
    document.body.appendChild(fenetre);
    champ = fenetre.querySelector("input");
    liste = fenetre.querySelector("ul");
    info = fenetre.querySelector(".recherche-info");
    var minuterie;
    champ.addEventListener("input", function () { clearTimeout(minuterie); minuterie = setTimeout(chercher, 120); });
    fenetre.querySelector(".recherche-fermer").addEventListener("click", fermer);
    fenetre.addEventListener("click", function (e) { if (e.target === fenetre) fermer(); });
  }

  function ouvrir() {
    if (!fenetre) construire();
    fenetre.hidden = false;
    document.documentElement.classList.add("recherche-ouverte");
    champ.focus();
    charger();
  }
  function fermer() {
    if (!fenetre) return;
    fenetre.hidden = true;
    document.documentElement.classList.remove("recherche-ouverte");
  }

  document.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest(".loupe")) ouvrir();
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") fermer();
    var t = e.target.tagName;
    if (e.key === "/" && t !== "INPUT" && t !== "TEXTAREA" && !e.target.isContentEditable) { e.preventDefault(); ouvrir(); }
  });
})();
