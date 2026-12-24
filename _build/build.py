"""Génère le site lusitanie.blog à partir de _articles/ et _pages/.

Usage : python3 _build/build.py
Chaque article est un fichier _articles/<slug>.html : un bloc <!--META {json} META-->
suivi du corps HTML. Le script réécrit les pages .html à la racine, l'accueil,
les pages rubriques et le sitemap.
"""
import os, re, json, html, datetime, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://lusitanie.blog"

RUBRIQUES = [  # (slug, libellé)
    ("culture", "Culture"), ("histoire", "Histoire"), ("musique", "Musique"),
    ("voyage", "Voyage"), ("diaspora", "Diaspora"),
]
SECTION_DE = {  # rubrique affichée -> section de navigation
    "culture": "culture", "cinéma": "culture", "langue": "culture", "langue portugaise": "culture", "architecture": "culture", "bande dessinée": "culture", "philosophie": "culture", "littérature": "culture",
    "histoire": "histoire", "patrimoine": "histoire",
    "musique": "musique", "fado": "musique",
    "voyage": "voyage", "carnet de voyage": "voyage",
    "diaspora": "diaspora", "société": "diaspora",
    "football": "football", "sport": "football",
}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]

HEAD_TRACKING = """<!-- Google Analytics GA4 -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-0E4SEHN0TT"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag("js", new Date());
  gtag("config", "G-0E4SEHN0TT");
</script>
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({"gtm.start":
new Date().getTime(),event:"gtm.js"});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!="dataLayer"?"&l="+l:"";j.async=true;j.src=
"https://www.googletagmanager.com/gtm.js?id="+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,"script","dataLayer","GTM-KBSPNMDP");</script>
<!-- Google AdSense -->
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6217390274263347" crossorigin="anonymous"></script>"""
BODY_TRACKING = """<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=GTM-KBSPNMDP" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>"""

LIENS = [("Facebook", "https://facebook.com/lusitanie"),
         ("Instagram", "https://instagram.com/lusitanie.insta"),
         ("Boutique", "https://payhip.com/Lusitanie")]


def esc(s):
    return html.escape(s or "", quote=True)


def date_fr(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day}{'er' if d.day == 1 else ''} {MOIS[d.month - 1]} {d.year}"


MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]


def date_pt(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def section(a):
    return SECTION_DE.get(a["rubrique"].lower(), a.get("cat") or "culture")


def lecture(corps):
    mots = len(re.sub(r"<[^>]+>", " ", corps).split())
    return max(1, math.ceil(mots / 230))


# Boutique Payhip affichée en bas de chaque page : (id produit, titre, type, prix, couverture)
# Couverture : nom d'un fichier de images/boutique/ (sans .jpg) ou adresse complète de l'image Payhip.
# Ne lister que les produits visibles sur payhip.com/Lusitanie, ou une adresse complète (Amazon) à la place de l'id. Prix vide = non affiché.
PAYHIP_IMG = "https://payhip.com/cdn-cgi/image/format=auto,width=500/https://pe56d.s3.amazonaws.com/"
BOUTIQUE = [
    ("https://www.amazon.fr/dp/B0HWJXWG1T", "Le Portugal dans la Grande Guerre — De l'Afrique aux tranchées de la Lys", "Livre numérique · Amazon", "",
     PAYHIP_IMG + "o_1k7nmr1k67qtnuq61i7lua6u1f.jpg"),
    ("9WB5R", "Les oubliés de la Lys — Le Portugal dans la Grande Guerre", "Livre audio", "Prix libre",
     PAYHIP_IMG + "o_1k7dekh0nteshlf7gn1aqi1iu61f.jpg"),
    ("https://www.amazon.fr/dp/B0HWK15B4L", "L'émigration portugaise vers la France racontée par les enfants", "Livre numérique · Amazon", "",
     PAYHIP_IMG + "o_1k6lv7efd1iht1urt1h0i1ooo1i1f1f.jpg"),
    ("GXDCf", "L'émigration portugaise vers la France racontée par les enfants", "Livre audio", "2,99 €",
     PAYHIP_IMG + "o_1k61bdc10v818p9d5d70erpn1r.jpg"),
    ("6YWyV", "Portugal — Là où finit la terre, là où commence l'horizon", "Ebook", "2,99 €", "6YWyV"),
]


def boutique():
    cartes = "".join(
        f'<li><a href="{i if i.startswith("http") else "https://payhip.com/b/" + i}" target="_blank" rel="noopener">'
        f'<img src="{c if c.startswith("http") else f"images/boutique/{c}.jpg"}" alt="" loading="lazy" width="500" height="500">'
        f'<span class="b-type">{esc(t)}</span><span class="b-titre">{esc(n)}</span>'
        f'{f"<span class=\"b-prix\">{p}</span>" if p else ""}</a></li>'
        for i, n, t, p, c in BOUTIQUE)
    return f"""<section class="boutique" aria-labelledby="boutique-titre"><div class="wrap">
  <div class="boutique-tete"><h2 class="titre-section" id="boutique-titre">La boutique Lusitanie</h2>
  <a class="boutique-tout" href="https://payhip.com/Lusitanie" target="_blank" rel="noopener">Tout le catalogue →</a></div>
  <p class="boutique-intro">Livres audio, récits et chansons, à télécharger.</p>
  <ul class="boutique-bande">{cartes}</ul>
</div></section>"""


CSS_VERSION = __import__("hashlib").md5(open(os.path.join(ROOT, "assets", "lusitanie.css"), "rb").read()).hexdigest()[:8]
JS_VERSION = __import__("hashlib").md5(open(os.path.join(ROOT, "assets", "recherche.js"), "rb").read()).hexdigest()[:8]

LOUPE = ('<button type="button" class="loupe" aria-label="Rechercher" title="Rechercher">'
         '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
         '<circle cx="10.5" cy="10.5" r="6.5"/><line x1="15.5" y1="15.5" x2="21" y2="21"/></svg></button>')


def ld_json(donnees):
    """Bloc de données structurées schema.org (JSON-LD)."""
    if not donnees:
        return ""
    txt = json.dumps(donnees, ensure_ascii=False, indent=1).replace("</", "<\\/")
    return f'\n<script type="application/ld+json">\n{txt}\n</script>'


EDITEUR = {"@type": "Organization", "name": "Lusitanie", "url": f"{SITE}/",
           "sameAs": ["https://www.facebook.com/lusitanie", "https://www.instagram.com/lusitanie.insta"]}


def ld_article(a, url):
    img = a.get("image") or ""
    if img and not img.startswith("http"):
        img = f"{SITE}/{img}"
    sec = section(a)
    libelle = dict(RUBRIQUES).get(sec, a["rubrique"])
    article = {
        "@context": "https://schema.org", "@type": "Article",
        "headline": a["title"][:110],
        "description": a.get("description") or a["excerpt"],
        "datePublished": a["date"], "dateModified": a.get("maj") or a["date"],
        "inLanguage": a.get("lang", "fr"), "articleSection": a["rubrique"],
        "mainEntityOfPage": url, "url": url,
        "author": EDITEUR, "publisher": EDITEUR,
    }
    if img:
        article["image"] = [img]
    fil = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Accueil", "item": f"{SITE}/"},
        {"@type": "ListItem", "position": 2, "name": libelle, "item": f"{SITE}/rubrique-{sec}.html"},
        {"@type": "ListItem", "position": 3, "name": a["title"], "item": url}]}
    return [article, fil]


def page(titre, description, contenu, *, canonical, image=None, courant=None, type_og="website", donnees=None, lang="fr", alternates="", head_extra=""):
    if image and not image.startswith("http"):
        image = f"{SITE}/{image}"
    og_img = f'\n<meta property="og:image" content="{esc(image)}">' if image else ""
    nav = "".join(
        f'<li><a href="rubrique-{s}.html"{" aria-current=\"page\"" if s == courant else ""}>{l}</a></li>'
        for s, l in RUBRIQUES)
    liens = "".join(f'<a href="{u}" target="_blank" rel="noopener">{n}</a>' for n, u in LIENS)
    aujourd_hui = date_fr(datetime.date.today().isoformat())
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
{HEAD_TRACKING}
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">{alternates}{head_extra}
<meta property="og:title" content="{esc(titre)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{type_og}">
<meta property="og:site_name" content="Lusitanie">
<meta property="og:url" content="{canonical}">{og_img}
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,400..800;1,14..32,400..600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/lusitanie.css?v={CSS_VERSION}">
<script src="assets/recherche.js?v={JS_VERSION}" defer></script>{ld_json(donnees)}
</head>
<body>
{BODY_TRACKING}
<div class="barre"><div class="wrap"><span class="date">{aujourd_hui}</span><nav>{liens}{LOUPE}</nav></div></div>
<header class="entete">
  <a class="logo" href="index.html">LUSITANIE</a>
  <p class="devise">Culture portugaise, histoire et mémoire</p>
  <nav class="rubriques" aria-label="Rubriques"><ul>{nav}</ul></nav>
</header>
<main>
{contenu}
</main>
{boutique()}
<footer class="pied"><div class="wrap">
  <div><a class="logo" href="index.html">LUSITANIE</a><p>Culture portugaise, histoire et mémoire.</p></div>
  <nav>{liens}<a href="a-propos.html">À propos</a><a href="contact.html">Contact</a><a href="mentions-legales.html">Mentions légales</a><a href="confidentialite.html">Confidentialité</a></nav>
</div></footer>
</body>
</html>
"""


def charger():
    arts = []
    d = os.path.join(ROOT, "_articles")
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".html"):
            continue
        raw = open(os.path.join(d, fn), encoding="utf-8").read()
        m = re.match(r"<!--META\n(.*?)\nMETA-->\n(.*)", raw, re.S)
        meta = json.loads(m.group(1))
        meta["corps"] = m.group(2)
        if meta.get("brouillon"):
            continue
        meta["section"] = section(meta)
        meta["libelle"] = dict(RUBRIQUES).get(meta["section"], meta["rubrique"])  # étiquette affichée = rubrique de navigation
        meta["minutes"] = lecture(meta["corps"])
        arts.append(meta)
    arts.sort(key=lambda a: a["date"], reverse=True)
    trads = [a for a in arts if a.get("traduction_de")]
    arts = [a for a in arts if not a.get("traduction_de")]
    return arts, trads


def vignette(img, w):
    """Image Cloudinary redimensionnée pour les cartes."""
    if "res.cloudinary.com" in img and "/upload/" in img:
        return img.replace("/upload/q_auto/f_auto/", "/upload/").replace("/upload/", f"/upload/c_fill,w_{w},ar_3:2,q_auto,f_auto/", 1)
    return img


def position(a):
    """Cadrage des vignettes recadrées : "image_position" (ex. "50% 45%") dans les métadonnées."""
    pos = a.get("image_position")
    return f' style="object-position: {esc(pos)}"' if pos else ""


def carte(a):
    entiere = " entiere" if a.get("image_entiere") else ""
    return f"""<a class="carte" href="{a['slug']}.html">
  <div class="carte-image{entiere}"><img src="{esc(vignette(a['image'], 720))}"{position(a)} alt="{esc(a.get('image_alt') or a['title'])}" loading="lazy"></div>
  <span class="surtitre">{esc(a['libelle'])}</span>
  <h3>{esc(a['title'])}</h3>
  <p>{esc(a['excerpt'])}</p>
  <div class="meta"><span>{date_fr(a['date'])}</span><span>{a['minutes']} min</span></div>
</a>"""


def ligne(a):
    return f"""<a href="{a['slug']}.html"><img class="{'entiere' if a.get('image_entiere') else ''}" src="{esc(vignette(a['image'], 300))}"{position(a)} alt="" loading="lazy"><div><span class="surtitre">{esc(a['libelle'])}</span><h3>{esc(a['title'])}</h3></div></a>"""


def titre_h1(a):
    th = a.get("title_html")
    if th and re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", th)).strip() == a["title"]:
        return th
    return esc(a["title"])



def partage(a, pt):
    """Petite icône de partage dans la ligne d'infos : partage natif sur téléphone, sinon copie du lien."""
    url = f"{SITE}/{a['slug']}.html"
    L = ("Partilhar", "Ligação copiada") if pt else ("Partager", "Lien copié")
    return (f'<button type="button" class="partage-icone" data-url="{esc(url)}" data-titre="{esc(a["title"])}" data-ok="{L[1]}" title="{L[0]}" aria-label="{L[0]}">'
            '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
            '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>'
            '<line x1="8.6" y1="13.5" x2="15.4" y2="17.5"/><line x1="15.4" y1="6.5" x2="8.6" y2="10.5"/></svg></button>'
            '<script>(function(){var b=document.querySelector(".partage-icone");if(!b)return;b.addEventListener("click",function(){var url=b.dataset.url;'
            'if(navigator.share){navigator.share({title:b.dataset.titre,url:url}).catch(function(){});return;}'
            '(navigator.clipboard?navigator.clipboard.writeText(url):Promise.reject()).then(function(){b.classList.add("ok");b.setAttribute("data-msg",b.dataset.ok);setTimeout(function(){b.classList.remove("ok");},2000);}).catch(function(){window.prompt("",url);});});})();</script>')

def article(a, tous, trads=()):
    ep = a.get("epigraph")
    exergue = ""
    if ep and ep.get("text"):
        cite = f"<cite>{esc(ep['attr'])}</cite>" if ep.get("attr") else ""
        exergue = f'<blockquote class="exergue"><p>{ep["text"]}</p>{cite}</blockquote>'
    legende = f"<figcaption>{esc(a['legende'])}</figcaption>" if a.get("legende") else ""
    visuel = f'<figure class="article-visuel"><img src="{esc(a["image"])}" alt="{esc(a.get("image_alt") or a["title"])}">{legende}</figure>' if a.get("image") else ""
    encarts = ""
    for x in a.get("asides", []):
        externe = ' target="_blank" rel="noopener"' if x["href"].startswith("http") else ""
        encarts += f"""<aside class="encart-produit"><div><div><span class="surtitre">{esc(x['label'])}</span><h3>{esc(x['title'])}</h3><p>{x['desc']}</p></div><a class="bouton" href="{esc(x['href'])}"{externe}>{esc(x['button'] or 'Découvrir')}</a></div></aside>"""
    source = ""
    pt = a.get("lang", "fr").startswith("pt")
    if a.get("traduction_de"):
        orig = a["traduction_de"]
        paires = [("fr", orig), (a["lang"], a["slug"])]
    else:
        paires = [("fr", a["slug"])] + [(t["lang"], t["slug"]) for t in trads if t["traduction_de"] == a["slug"]]
    alternates = ""
    langue = ""
    if len(paires) > 1:
        alternates = "".join(f'\n<link rel="alternate" hreflang="{l}" href="{SITE}/{s}.html">' for l, s in paires)
        alternates += f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/{paires[0][1]}.html">'
        if a.get("traduction_de"):
            langue = f'<p class="langue"><a href="{paires[0][1]}.html" hreflang="fr" lang="fr">Lire en français</a></p>'
        else:
            langue = "".join(f'<p class="langue"><a href="{s}.html" hreflang="{l}" lang="{l}">Ler em português</a></p>' for l, s in paires[1:] if l.startswith("pt"))
    voisins = [b for b in tous if b["slug"] != a["slug"] and b["section"] == a["section"]]
    voisins += [b for b in tous if b["slug"] != a["slug"] and b not in voisins]
    suite = "".join(carte(b) for b in voisins[:3])
    contenu = f"""<article>
<header class="article-entete">
  <a class="surtitre" href="rubrique-{a['section']}.html">{esc(a.get('rubrique_affichee') or a['libelle'])}</a>
  <h1>{titre_h1(a)}</h1>
  <p class="chapo">{a['deck']}</p>
  <div class="meta"><span>{'A redação' if pt else 'La rédaction'}</span><span><time datetime="{a['date']}">{date_pt(a['date']) if pt else date_fr(a['date'])}</time></span><span>{a['minutes']} {'min de leitura' if pt else 'min de lecture'}</span>{partage(a, pt)}</div>
  {langue}
</header>
{visuel}
{exergue}
<div class="corps">
{a['corps']}
</div>
{source}
{encarts}
</article>
<div class="wrap"><h2 class="titre-section">{'Leia também (em francês)' if pt else 'À lire aussi'}</h2><div class="grille">{suite}</div></div>"""
    titre = a.get("seo_title") or f"{a['title']} — Lusitanie"
    return page(titre, a.get("description") or a["excerpt"], contenu,
                canonical=f"{SITE}/{a['slug']}.html", image=a.get("image"),
                courant=a["section"], type_og="article",
                donnees=ld_article(a, f"{SITE}/{a['slug']}.html"),
                lang=a.get("lang", "fr"), alternates=alternates)


def accueil(arts):
    une = next((a for a in arts if a.get("featured")), arts[0])
    reste = [a for a in arts if a is not une]
    contenu = f"""<div class="wrap">
<a class="une" href="{une['slug']}.html">
  <div class="une-image{' entiere' if une.get('image_entiere') else ''}"><img src="{esc(vignette(une['image'], 1200))}"{position(une)} alt="{esc(une.get('image_alt') or une['title'])}"></div>
  <div>
    <span class="surtitre">{esc(une['libelle'])}</span>
    <h2>{esc(une['title'])}</h2>
    <p>{esc(une['excerpt'])}</p>
    <div class="meta"><span>{date_fr(une['date'])}</span><span>{une['minutes']} min de lecture</span></div>
  </div>
</a>
<h2 class="titre-section">Derniers articles</h2>
<div class="grille">{''.join(carte(a) for a in reste[:9])}</div>
"""
    if len(reste) > 9:
        contenu += f"""<h2 class="titre-section">Toutes nos lectures</h2>
<div class="liste-compacte">{''.join(ligne(a) for a in reste[9:])}</div>
"""
    contenu += "</div>"
    return page("Lusitanie — Culture portugaise, histoire et mémoire",
                "Lusitanie : la culture portugaise et lusophone. Fado, littérature, histoire, voyage, diaspora, football.",
                contenu, canonical=f"{SITE}/", image=une.get("image"),
                donnees=[{"@context": "https://schema.org", "@type": "WebSite", "name": "Lusitanie",
                          "url": f"{SITE}/", "inLanguage": "fr"},
                         dict(EDITEUR, **{"@context": "https://schema.org"})])


# Pages rubriques : (titre de page, titre affiché, chapeau). Le chapeau sert aussi de description pour Google.
RUBRIQUE_INFO = {
    "culture": ("Culture portugaise : littérature, peinture, cinéma et langue — Lusitanie",
                "Culture portugaise",
                "Écrivains, poètes, peintres, sculpteurs et cinéastes du Portugal : Camões, Pessoa, Saramago, Sophia de Mello Breyner Andresen, "
                "Amadeo de Souza-Cardoso, José Malhoa… Portraits, œuvres, films et regards sur la langue portugaise et ses accents."),
    "histoire": ("Histoire du Portugal et patrimoine portugais — Lusitanie",
                 "Histoire du Portugal",
                 "Du traité de Zamora à la République de 1910, de l'épopée maritime aux soldats portugais de la Lys : les grandes dates de l'histoire "
                 "portugaise, et le patrimoine qui en garde la trace, des Jerónimos à Batalha, des azulejos à la calçada portuguesa."),
    "musique": ("Fado et musique portugaise : chanteurs, chansons, albums — Lusitanie",
                "Fado et musique portugaise",
                "Histoire du fado, chansons emblématiques et artistes d'hier et d'aujourd'hui : Amália Rodrigues, José Mário Branco, Camané, "
                "Carminho, Salvador Sobral… L'histoire des chansons et les nouveaux albums."),
    "voyage": ("Voyage au Portugal : Lisbonne, Sintra et lieux à découvrir — Lusitanie",
               "Voyager au Portugal",
               "Lisbonne, Sintra, Cascais : quartiers, palais, jardins et paysages, avec leur histoire, pour préparer un séjour ou "
               "retrouver des lieux connus."),
    "diaspora": ("Immigration portugaise en France et diaspora — Lusitanie",
                 "Immigration portugaise et diaspora",
                 "L'histoire de l'immigration portugaise en France, des bidonvilles aux générations d'aujourd'hui : témoignages, livres, "
                 "expositions, géographie de la présence portugaise et communautés de la diaspora dans le monde."),
}


def rubrique(slug, libelle, arts):
    liste = [a for a in arts if a["section"] == slug]
    corps = "".join(carte(a) for a in liste) or "<p>Aucun article pour le moment.</p>"
    titre_page, titre_h, chapo = RUBRIQUE_INFO.get(slug, (f"{libelle} — Lusitanie", libelle, f"Tous les articles {libelle.lower()} de Lusitanie."))
    contenu = f"""<div class="wrap">
<header class="intro-rubrique"><h1>{esc(titre_h)}</h1><p class="chapo">{esc(chapo)}</p></header>
<h2 class="titre-section">{len(liste)} article{'s' if len(liste) > 1 else ''}</h2>
<div class="grille">{corps}</div>
</div>"""
    return page(titre_page, chapo, contenu,
                canonical=f"{SITE}/rubrique-{slug}.html", courant=slug)


def pages_simples():
    d = os.path.join(ROOT, "_pages")
    for fn in sorted(os.listdir(d)):
        raw = open(os.path.join(d, fn), encoding="utf-8").read()
        m = re.match(r"<!--TITLE (.*?) -->\n(.*)", raw, re.S)
        titre, corps = m.group(1), m.group(2)
        yield fn, page(titre, titre, f'<div class="page">{corps}</div>', canonical=f"{SITE}/{fn}")


def page_404(arts):
    """Page d'erreur servie par GitHub Pages pour toute adresse inexistante (hors sitemap, noindex)."""
    contenu = f"""<div class="wrap">
<header class="intro-rubrique"><h1>Page introuvable</h1></header>
<p>Cette page n'existe pas ou n'est plus en ligne. Vous pouvez revenir à l'<a href="index.html">accueil</a> ou parcourir les rubriques ci-dessus.</p>
<h2 class="titre-section">Derniers articles</h2>
<div class="grille">{''.join(carte(a) for a in arts[:6])}</div>
</div>"""
    html_ = page("Page introuvable — Lusitanie", "Cette page n'existe pas ou n'est plus en ligne.", contenu,
                 canonical=f"{SITE}/", head_extra='\n<meta name="robots" content="noindex">\n<base href="/">')
    return html_.replace(f'<link rel="canonical" href="{SITE}/">', "", 1)


def sitemap(arts, trads=()):
    urls = [(f"{SITE}/", datetime.date.today().isoformat(), "1.0")]
    urls += [(f"{SITE}/rubrique-{s}.html", datetime.date.today().isoformat(), "0.6") for s, _ in RUBRIQUES]
    urls += [(f"{SITE}/{a['slug']}.html", a.get("maj") or a["date"], "0.9") for a in list(arts) + list(trads)]
    lignes = "".join(f"  <url><loc>{u}</loc><lastmod>{d}</lastmod><priority>{p}</priority></url>\n" for u, d, p in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{lignes}</urlset>\n'


def index_recherche(arts):
    """Index du moteur de recherche (chargé seulement quand on ouvre la loupe)."""
    def texte(h):
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
        t = re.sub(r"</?(em|i|strong|b|a|span|sup|sub|abbr)\b[^>]*>", "", t)
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t))).strip()
        return re.sub(r" ([,.)])", r"\1", t)
    data = [{"u": f"{a['slug']}.html", "t": a["title"], "r": a["libelle"], "d": date_fr(a["date"]),
             "e": a["excerpt"], "x": texte(a["corps"])} for a in arts]
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def ecrire(nom, contenu):
    with open(os.path.join(ROOT, nom), "w", encoding="utf-8") as f:
        f.write(contenu)


def main():
    arts, trads = charger()
    for a in arts:
        ecrire(f"{a['slug']}.html", article(a, arts, trads))
    for a in trads:
        ecrire(f"{a['slug']}.html", article(a, arts, trads))
    ecrire("index.html", accueil(arts))
    for s, l in RUBRIQUES:
        ecrire(f"rubrique-{s}.html", rubrique(s, l, arts))
    for fn, contenu in pages_simples():
        ecrire(fn, contenu)
    ecrire("404.html", page_404(arts))
    ecrire("sitemap.xml", sitemap(arts, trads))
    ecrire("assets/recherche.json", index_recherche(arts))
    print(f"{len(arts)} articles générés.")
    for s, l in RUBRIQUES:
        print(f"  {l}: {sum(1 for a in arts if a['section'] == s)}")


if __name__ == "__main__":
    main()
