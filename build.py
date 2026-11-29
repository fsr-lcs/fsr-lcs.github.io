#!/usr/bin/env python3
"""Générateur du site du Laboratoire Conception & Systèmes (LCS).

Usage :  python3 build.py
Lit data/*.json et écrit les pages HTML statiques dans fr/ et en/ (+ index.html).
Pour mettre à jour les publications : python3 tools/fetch_publications.py puis python3 build.py
"""
import json, html, os, re, unicodedata, datetime
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
D = lambda f: json.load(open(os.path.join(ROOT, "data", f), encoding="utf-8"))
MEMBERS = D("members.json")
PUBS = D("publications.json")
PHD = D("phd_students.json")
SITE = D("site.json")
BYSLUG = {m["slug"]: m for m in MEMBERS}
AXES = {a["id"]: a for a in SITE["axes"]}
TODAY = datetime.date.today()
e = lambda s: html.escape(str(s or ""), quote=True)

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)

def fullname(m): return f"{m['first']} {m['last']}"

T = {
 "fr": dict(lab="Laboratoire Conception & Systèmes", short="LCS", sub="Microélectronique et Informatique",
   fac="Faculté des Sciences de Rabat", uni="Université Mohammed V de Rabat",
   home="Accueil", about="Le laboratoire", research="Recherche", members="Membres", phd="Doctorants",
   pubs="Publications", coop="Coopération", contact="Contact", other="English", other_code="en",
   director="Directeur", webmaster="Webmaster", prof="Professeur", permanent="Membres permanents",
   interests="Thèmes de recherche", axes="Axes de recherche", cur_phd="Doctorants encadrés",
   supervisor="Directeur de thèse", cosup="Co-encadrant", started="Inscription", contactinfo="Coordonnées",
   email="Courriel", address="Adresse", profiles="Profils académiques", allpubs="Toutes les publications",
   nb_pubs="publications", nb_cit="citations", nb_mem="enseignants-chercheurs", nb_phd="doctorants",
   search="Rechercher (titre, auteur, revue)…", all_years="Toutes les années", all_members="Tous les membres",
   latest="Publications récentes", seeall="Voir toutes les publications", alumni="Anciens doctorants",
   cur="Doctorants inscrits", thesis="Sujet de thèse", journal="Revue", conf="Conférence", chapter="Chapitre",
   book="Ouvrage", preprint="Prépublication", dataset="Jeu de données", other_t="Autre", cited="citée",
   times="fois", members_of="Membres de l'axe", projects="Projets de recherche", training="Formation",
   updated="Dernière mise à jour", pubnote="Liste générée automatiquement à partir des index bibliographiques ouverts (OpenAlex, qui agrège notamment Crossref, ORCID et les archives ouvertes) ; elle peut être incomplète. Les membres sont invités à signaler les corrections au webmaster.",
   name="Nom", position="Fonction / Établissement", back="Tous les membres", year="Année",
   phd_intro="Doctorants retenus pour l'année universitaire 2026‑2027 au sein du LCS (CEDoc Sciences et Technologies, Faculté des Sciences de Rabat).",
   none_phd="Aucun doctorant inscrit pour le moment.", count="résultat(s)"),
 "en": dict(lab="Laboratory of Conception & Systems", short="LCS", sub="Microelectronics and Computer Science",
   fac="Faculty of Sciences, Rabat", uni="Mohammed V University in Rabat",
   home="Home", about="The Laboratory", research="Research", members="People", phd="PhD Students",
   pubs="Publications", coop="Cooperation", contact="Contact", other="Français", other_code="fr",
   director="Director", webmaster="Webmaster", prof="Professor", permanent="Permanent members",
   interests="Research interests", axes="Research areas", cur_phd="PhD students supervised",
   supervisor="Supervisor", cosup="Co-supervisor", started="Enrolled", contactinfo="Contact",
   email="Email", address="Address", profiles="Academic profiles", allpubs="All publications",
   nb_pubs="publications", nb_cit="citations", nb_mem="faculty members", nb_phd="PhD students",
   search="Search (title, author, venue)…", all_years="All years", all_members="All members",
   latest="Recent publications", seeall="See all publications", alumni="Former PhD students",
   cur="Current PhD students", thesis="Thesis topic", journal="Journal", conf="Conference", chapter="Chapter",
   book="Book", preprint="Preprint", dataset="Dataset", other_t="Other", cited="cited",
   times="times", members_of="Members in this area", projects="Research projects", training="Teaching",
   updated="Last updated", pubnote="This list is generated automatically from open bibliographic indexes (OpenAlex, which aggregates Crossref, ORCID and open repositories) and may be incomplete. Members are welcome to send corrections to the webmaster.",
   name="Name", position="Position / Institution", back="All people", year="Year",
   phd_intro="PhD candidates admitted for the 2026–2027 academic year at LCS (CEDoc Science & Technology, Faculty of Sciences, Rabat).",
   none_phd="No PhD students enrolled yet.", count="result(s)"),
}
PAGES = [("index", "home"), ("about", "about"), ("research", "research"), ("people", "members"),
         ("phd", "phd"), ("publications", "pubs"), ("cooperation", "coop"), ("contact", "contact")]

LOGO = ('<svg class="logo" viewBox="0 0 64 64" aria-hidden="true"><rect x="3" y="3" width="58" height="58" fill="none" '
        'stroke="currentColor" stroke-width="4"/><line x1="3" y1="3" x2="61" y2="61" stroke="currentColor" stroke-width="3"/>'
        '<text x="44" y="27" font-size="22" font-style="italic" text-anchor="middle" fill="currentColor" font-family="Georgia,serif">μ</text>'
        '<text x="18" y="55" font-size="24" text-anchor="middle" fill="currentColor" font-family="Georgia,serif">Φ</text></svg>')
ICONS = {
 "chip": '<path d="M7 7h10v10H7z"/><path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>',
 "eye": '<path d="M1 12s4-7 11-7 11 7 11 7-4 7-11 7S1 12 1 12z"/><circle cx="12" cy="12" r="3"/>',
 "brain": '<circle cx="6" cy="6" r="2"/><circle cx="18" cy="6" r="2"/><circle cx="12" cy="12" r="2"/><circle cx="6" cy="18" r="2"/><circle cx="18" cy="18" r="2"/><path d="M7.5 7.5l3 3M16.5 7.5l-3 3M7.5 16.5l3-3M16.5 16.5l-3-3"/>',
 "graph": '<path d="M3 20h18"/><path d="M4 16l5-6 4 3 7-9"/>',
 "lock": '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
 "atom": '<circle cx="12" cy="12" r="1.5"/><ellipse cx="12" cy="12" rx="10" ry="4"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="10" ry="4" transform="rotate(120 12 12)"/>',
}
icon = lambda k: f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">{ICONS[k]}</svg>'

def initials(m): return (m["first"][0] + m["last"].split()[-1][0]).upper()

def avatar(m, size=""):
    p = f"assets/photos/{m['slug']}.jpg"
    if os.path.exists(os.path.join(ROOT, p)):
        return f'<img class="avatar {size}" src="{{R}}{p}" alt="{e(fullname(m))}">'
    return f'<div class="avatar ph {size}" aria-hidden="true">{initials(m)}</div>'

def role(m, L):
    return m.get("role", {}).get(L) or T[L]["prof"]

# ---------- publications ----------
def ptype(p):
    t, v = p.get("type"), (p.get("venue") or "")
    if t == "book-chapter": return "chapter"
    if t == "book": return "book"
    if t == "preprint" or "arxiv" in v.lower(): return "preprint"
    if t == "dataset": return "dataset"
    if re.search(r"conf|proceed|symposium|workshop|lecture notes|congress|colloque", v, re.I): return "conf"
    if t == "article": return "journal"
    return "other_t"


def author_html(name, R, L):
    n = norm(name)
    for m in MEMBERS:
        ln, fn = norm(m["last"]), norm(m["first"])
        if ln in n and (n[0] == fn[0] or fn in n):
            return f'<a class="me" href="{R}{L}/people/{m["slug"]}.html">{e(name)}</a>'
    return e(name)

def pub_html(p, R, L, highlight=None):
    t = ptype(p)
    auth = p["authors"]
    if len(auth) > 12: auth = auth[:10] + ["…"] + auth[-1:]
    al = ", ".join(author_html(a, R, L) if a != "…" else "…" for a in auth)
    ven = e(p.get("venue") or "")
    extra = []
    if p.get("vol"): extra.append(f"vol. {e(p['vol'])}" + (f"({e(p['issue'])})" if p.get("issue") else ""))
    if p.get("pages") and p["pages"] != "-": extra.append(f"pp. {e(p['pages'])}")
    link = p.get("doi") or p.get("url")
    title = e(p["title"])
    if link: title = f'<a href="{e(link)}" target="_blank" rel="noopener">{title}</a>'
    doi = f' <a class="doi" href="{e(p["doi"])}" target="_blank" rel="noopener">DOI</a>' if p.get("doi") else ""
    cit = f' <span class="cit">{T[L]["cited"]} {p["cited"]} {T[L]["times"]}</span>' if p.get("cited") else ""
    return (f'<li class="pub" data-y="{p.get("year") or ""}" data-m="{" ".join(p.get("members", []))}">'
            f'<span class="tag t-{t}">{T[L][t]}</span>'
            f'<div><div class="ptitle">{title}</div><div class="pauth">{al}</div>'
            f'<div class="pven">{"<i>"+ven+"</i>" if ven else ""}{", " if ven and extra else ""}{", ".join(extra)}'
            f'{", " if (ven or extra) else ""}{p.get("year") or ""}.{doi}{cit}</div></div></li>')

def pubs_by_year(plist, R, L):
    out, cur = [], None
    for p in plist:
        y = p.get("year") or "—"
        if y != cur:
            if cur is not None: out.append("</ol>")
            out.append(f'<h3 class="yr" id="y{y}">{y}</h3><ol class="pubs">'); cur = y
        out.append(pub_html(p, R, L))
    if cur is not None: out.append("</ol>")
    return "\n".join(out)

# merged lab-wide publication list
ALL = {}
for slug, d in PUBS.items():
    for p in d["pubs"]:
        k = norm(p["title"])
        if k in ALL:
            ALL[k]["members"].append(slug)
        else:
            q = dict(p); q["members"] = [slug]; ALL[k] = q
for slug, d in PUBS.items():
    for p in d["pubs"]:
        p["members"] = ALL[norm(p["title"])]["members"]
ALLPUBS = sorted(ALL.values(), key=lambda p: (-(p.get("year") or 0), p["title"]))
TOTAL_CIT = sum(p.get("cited", 0) for p in ALLPUBS)

def students_of(slug):
    return [s for s in PHD if (s["supervisor"] or {}).get("slug") == slug or (s.get("cosupervisor") or {}).get("slug") == slug]

def person_ref(ref, R, L):
    if not ref: return "—"
    if "slug" in ref:
        m = BYSLUG[ref["slug"]]
        return f'<a href="{R}{L}/people/{m["slug"]}.html">{e(fullname(m))}</a>'
    return e(ref["name"])

# ---------- layout ----------
def page(L, key, title, body, R, path, desc=""):
    t = T[L]
    other = t["other_code"]
    nav = "".join(
        f'<a href="{R}{L}/{f}.html"{" aria-current=page" if k == key else ""}>{t[k]}</a>' for f, k in PAGES)
    return f"""<!doctype html>
<html lang="{L}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} — LCS · FSR</title>
<meta name="description" content="{e(desc or t['lab'] + ' — ' + t['fac'] + ', ' + t['uni'])}">
<link rel="alternate" hreflang="{other}" href="{R}{other}/{path}">
<link rel="icon" href="{R}assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="{R}assets/style.css">
</head>
<body>
<a class="skip" href="#main">{'Aller au contenu' if L=='fr' else 'Skip to content'}</a>
<div class="topbar"><div class="wrap"><span>{t['uni']} · {t['fac']}</span>
<a class="lang" href="{R}{other}/{path}" hreflang="{other}" lang="{other}">{t['other']}</a></div></div>
<header class="site"><div class="wrap head">
<a class="brand" href="{R}{L}/index.html">{LOGO}<span><b>{t['lab']}</b><small>{t['sub']}</small></span></a>
<button class="menu" aria-label="Menu" onclick="document.body.classList.toggle('nav-open')"><span></span><span></span><span></span></button>
</div><nav class="main"><div class="wrap">{nav}</div></nav></header>
<main id="main" class="wrap">
{body}
</main>
<footer class="site"><div class="wrap foot">
<div>{LOGO}<p><b>{t['lab']} (LCS)</b><br>{t['fac']}<br>Avenue Ibn Battouta, B.P. 1014 RP, Rabat 10000, {'Maroc' if L=='fr' else 'Morocco'}</p></div>
<div><p><b>{t['director']}</b> : <a href="{R}{L}/people/aziz-ettouhami.html">Pr. Aziz ETTOUHAMI</a><br>
<b>{t['webmaster']}</b> : <a href="{R}{L}/people/younes-raoui.html">Pr. Younès RAOUI</a></p></div>
<div><p><a href="https://www.fsr.um5.ac.ma/" target="_blank" rel="noopener">{t['fac']}</a><br>
<a href="https://www.um5.ac.ma/" target="_blank" rel="noopener">{t['uni']}</a><br>
<small>{t['updated']} : {TODAY.isoformat()}</small></p></div>
</div></footer>
<script src="{R}assets/site.js"></script>
</body></html>
""".replace("{R}", R)

def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w", encoding="utf-8").write(content)

# ---------- pages ----------
def member_card(m, R, L):
    np = len(PUBS.get(m["slug"], {}).get("pubs", []))
    badge = ""
    if m.get("director"): badge = f'<span class="badge">{T[L]["director"]}</span>'
    return (f'<a class="card person" href="{R}{L}/people/{m["slug"]}.html">{avatar(m)}'
            f'<div><b>{e(fullname(m))}</b>{badge}<span>{e(role(m, L))}</span>'
            f'<small>{" · ".join(AXES[a][L]["t"] for a in m.get("axes", []))}</small>'
            f'<small class="muted">{np} {T[L]["nb_pubs"]}</small></div></a>')

def stats(L):
    t = T[L]
    return (f'<div class="stats"><div><b>{len(MEMBERS)}</b>{t["nb_mem"]}</div><div><b>{len(PHD)}</b>{t["nb_phd"]} 2026‑27</div>'
            f'<div><b>{len(ALLPUBS)}</b>{t["nb_pubs"]}</div><div><b>{TOTAL_CIT:,}</b>{t["nb_cit"]}</div></div>').replace(",", "&#8239;")

def build(L):
    t = T[L]; R = "../"
    # HOME
    intro = {
     "fr": "Le <b>Laboratoire Conception &amp; Systèmes (LCS)</b> a été officiellement créé le 12 janvier 1982 par le Professeur Abderrahmane ESSAID. Rattaché au Département de Physique de la Faculté des Sciences de Rabat (Université Mohammed V de Rabat), il développe des activités de recherche et de formation de haut niveau à l'interface de la <b>microélectronique</b> et de l'<b>informatique</b> : systèmes embarqués et Edge AI, vision par ordinateur et robotique, intelligence artificielle, optimisation et sécurité.",
     "en": "The <b>Laboratory of Conception &amp; Systems (LCS)</b> was officially founded on 12 January 1982 by Professor Abderrahmane ESSAID. Part of the Physics Department of the Faculty of Sciences of Rabat (Mohammed V University in Rabat), it carries out high-level research and training at the interface of <b>microelectronics</b> and <b>computer science</b>: embedded systems and edge AI, computer vision and robotics, artificial intelligence, optimization and security."}[L]
    axes_html = "".join(f'<a class="card axis" href="{R}{L}/research.html#{a["id"]}">{icon(a["icon"])}<b>{a[L]["t"]}</b><span>{a[L]["d"]}</span></a>' for a in SITE["axes"])
    latest = "".join(pub_html(p, R, L) for p in ALLPUBS[:8])
    body = f"""<section class="hero"><div><p class="eyebrow">{t['fac']} · {t['uni']}</p>
<h1>{t['lab']}</h1><p class="lead">{intro}</p>
<p class="cta"><a class="btn" href="{R}{L}/research.html">{t['research']}</a><a class="btn ghost" href="{R}{L}/people.html">{t['members']}</a></p></div>
<div class="hero-logo">{LOGO}</div></section>
{stats(L)}
<h2>{t['axes']}</h2><div class="grid3">{axes_html}</div>
<h2>{t['latest']}</h2><ol class="pubs">{latest}</ol>
<p><a class="btn ghost" href="{R}{L}/publications.html">{t['seeall']} →</a></p>"""
    write(f"{L}/index.html", page(L, "home", t["home"], body, R, "index.html"))

    # ABOUT
    if L == "fr":
        about = f"""<h1>{t['about']}</h1>
<p class="lead">Depuis sa création en 1982, le LCS s'est fixé comme vocation essentielle le développement d'activités de recherche et de formation de haut niveau dans deux domaines technologiques de pointe : la microélectronique et l'informatique.</p>
<p>Le choix de ces domaines répond à un besoin réel du Maroc dans des secteurs intimement liés au développement socio-économique : industrie, télécommunications, environnement, agriculture, santé, enseignement. Les nombreux projets de recherche réalisés avec des partenaires socio-économiques, nationaux et internationaux, ainsi que le nombre important de docteurs formés au laboratoire — aujourd'hui enseignants-chercheurs, ingénieurs et cadres dans les universités, les administrations et l'industrie — témoignent de la pertinence de ces choix.</p>
<h2>Historique</h2>
<ul class="timeline"><li><b>1982</b> Création officielle du laboratoire par le Pr Abderrahmane ESSAID.</li>
<li><b>1987–1998</b> Travaux pionniers sur les capteurs de pression capacitifs microélectroniques et les dispositifs MISS, en coopération avec le LAAS‑CNRS (Toulouse).</li>
<li><b>1990–2010</b> Développement de l'axe informatique : classification floue, réseaux de neurones, algorithmes évolutionnaires, reconnaissance de formes, sécurité informatique. Structuration en trois équipes : <i>Analyse et conception de systèmes</i>, <i>Soft computing et outils de décision</i>, <i>Sécurité informatique</i>.</li>
<li><b>Aujourd'hui</b> Recherche orientée vers les systèmes embarqués intelligents, l'Edge AI, la vision par ordinateur, la robotique, la science des données, l'optimisation et la sécurité.</li></ul>
<h2>Direction</h2>
<div class="grid2">{member_card(BYSLUG['aziz-ettouhami'], R, L)}</div>
<h2>Rattachement</h2>
<p>Département de Physique — Faculté des Sciences de Rabat — Université Mohammed V de Rabat.<br>Formation doctorale : Centre d'Études Doctorales (CEDoc) « Sciences et Technologies ».</p>"""
    else:
        about = f"""<h1>{t['about']}</h1>
<p class="lead">Since its foundation in 1982, LCS has been dedicated to high-level research and training in two cutting-edge technological fields: microelectronics and computer science.</p>
<p>These fields respond to Morocco's real needs in sectors closely tied to socio-economic development: industry, telecommunications, environment, agriculture, health and education. The many research projects carried out with national and international partners, and the large number of doctors trained in the laboratory — now academics, engineers and executives in universities, public administration and industry — reflect the relevance of these choices.</p>
<h2>History</h2>
<ul class="timeline"><li><b>1982</b> Laboratory officially founded by Prof. Abderrahmane ESSAID.</li>
<li><b>1987–1998</b> Pioneering work on microelectronic capacitive pressure sensors and MISS devices, in cooperation with LAAS‑CNRS (Toulouse, France).</li>
<li><b>1990–2010</b> Growth of the computer-science activities: fuzzy clustering, neural networks, evolutionary algorithms, pattern recognition, computer security. Organization into three teams: <i>Systems analysis and design</i>, <i>Soft computing and decision tools</i>, <i>Computer security</i>.</li>
<li><b>Today</b> Research focused on intelligent embedded systems, edge AI, computer vision, robotics, data science, optimization and security.</li></ul>
<h2>Leadership</h2>
<div class="grid2">{member_card(BYSLUG['aziz-ettouhami'], R, L)}</div>
<h2>Affiliation</h2>
<p>Physics Department — Faculty of Sciences of Rabat — Mohammed V University in Rabat.<br>Doctoral training: Doctoral Studies Centre (CEDoc) “Science and Technology”.</p>"""
    write(f"{L}/about.html", page(L, "about", t["about"], about, R, "about.html"))

    # RESEARCH
    secs = []
    for a in SITE["axes"]:
        ms = [m for m in MEMBERS if a["id"] in m.get("axes", [])]
        chips = "".join(f'<a class="chip" href="{R}{L}/people/{m["slug"]}.html">{e(fullname(m))}</a>' for m in ms)
        secs.append(f'<section class="axis-sec" id="{a["id"]}"><h2>{icon(a["icon"])} {a[L]["t"]}</h2><p>{a[L]["d"]}</p>'
                    f'<p class="small"><b>{t["members_of"]} :</b></p><div class="chips">{chips}</div></section>')
    write(f"{L}/research.html", page(L, "research", t["research"], f"<h1>{t['axes']}</h1>" + "".join(secs), R, "research.html"))

    # PEOPLE
    ms = sorted(MEMBERS, key=lambda m: (not m.get("director"), norm(m["last"])))
    body = f"<h1>{t['members']}</h1><h2>{t['permanent']}</h2><div class='grid3'>" + "".join(member_card(m, R, L) for m in ms) + "</div>"
    body += f"<h2>{t['phd']}</h2><p><a class='btn ghost' href='{R}{L}/phd.html'>{t['cur']} ({len(PHD)}) →</a></p>"
    write(f"{L}/people.html", page(L, "members", t["members"], body, R, "people.html"))

    # PROFILES
    for m in MEMBERS:
        build_profile(m, L)

    # PHD
    rows = []
    for s in sorted(PHD, key=lambda s: norm(s["last"])):
        rows.append(f'<tr><td><b>{e(s["last"])}</b> {e(s["first"])}</td><td>{e(s["title"])}</td>'
                    f'<td>{person_ref(s["supervisor"], R, L)}</td><td>{person_ref(s.get("cosupervisor"), R, L)}</td></tr>')
    alumni = "".join(f"<tr><td>{e(n)}</td><td>{e(p)}</td></tr>" for n, p in SITE["alumni"])
    body = f"""<h1>{t['phd']}</h1><h2>{t['cur']} — 2026‑2027</h2><p>{t['phd_intro']}</p>
<div class="tablewrap"><table class="tbl"><thead><tr><th>{t['name']}</th><th>{t['thesis']}</th><th>{t['supervisor']}</th><th>{t['cosup']}</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div>
<h2>{t['alumni']}</h2><p class="small">{'Sélection de docteurs formés au LCS.' if L=='fr' else 'A selection of doctors trained at LCS.'}</p>
<div class="tablewrap"><table class="tbl"><thead><tr><th>{t['name']}</th><th>{t['position']}</th></tr></thead><tbody>{alumni}</tbody></table></div>"""
    write(f"{L}/phd.html", page(L, "phd", t["phd"], body, R, "phd.html"))

    # PUBLICATIONS
    years = sorted({p["year"] for p in ALLPUBS if p.get("year")}, reverse=True)
    opts_y = "".join(f'<option value="{y}">{y}</option>' for y in years)
    opts_m = "".join(f'<option value="{m["slug"]}">{e(fullname(m))}</option>' for m in sorted(MEMBERS, key=lambda m: norm(m["last"])))
    body = f"""<h1>{t['pubs']}</h1>{stats(L)}
<div class="filters" role="search"><input id="q" type="search" placeholder="{t['search']}" aria-label="{t['search']}">
<select id="fy" aria-label="{t['year']}"><option value="">{t['all_years']}</option>{opts_y}</select>
<select id="fm" aria-label="{t['members']}"><option value="">{t['all_members']}</option>{opts_m}</select>
<span id="cnt" class="muted"></span><span hidden id="cntlbl">{t['count']}</span></div>
<p class="note">{t['pubnote']}</p>
<div id="publist">{pubs_by_year(ALLPUBS, R, L)}</div>"""
    write(f"{L}/publications.html", page(L, "pubs", t["pubs"], body, R, "publications.html"))

    # COOPERATION
    pr = "".join(f'<li><span class="yr-badge">{e(p["y"])}</span><div><b>{e(p[L])}</b><br><span class="muted">{e(p["p"])}</span></div></li>' for p in SITE["projects"])
    if L == "fr":
        tr = """<h2>Formation</h2><p>Les membres du LCS sont impliqués dans plusieurs formations de la Faculté des Sciences de Rabat, notamment le Master <i>Informatique et Électronique des Systèmes Embarqués</i>, les Masters en sciences des données et intelligence artificielle, ainsi que les licences du département de Physique. Historiquement, le laboratoire a porté le Master <i>Informatique, Télécommunications et Imagerie (ITI)</i>, les licences professionnelles <i>Mécatronique</i> et <i>Conception Microélectronique</i>, et plusieurs DESA (ITM, IT, IVA).</p>"""
    else:
        tr = """<h2>Teaching</h2><p>LCS members teach in several programmes of the Faculty of Sciences of Rabat, notably the Master's in <i>Computer Science and Electronics for Embedded Systems</i>, Master's programmes in data science and artificial intelligence, and the Physics Department bachelor's programmes. Historically, the laboratory led the Master's in <i>Computer Science, Telecommunications and Imaging (ITI)</i>, the professional bachelor's degrees in <i>Mechatronics</i> and <i>Microelectronic Design</i>, and several DESA programmes (ITM, IT, IVA).</p>"""
    body = f"<h1>{t['coop']}</h1><h2>{t['projects']}</h2><ul class='projects'>{pr}</ul>" + tr
    write(f"{L}/cooperation.html", page(L, "coop", t["coop"], body, R, "cooperation.html"))

    # CONTACT
    body = f"""<h1>{t['contact']}</h1><div class="grid2"><div class="card static">
<h3>{t['lab']} (LCS)</h3><p>{t['fac']}<br>Avenue Ibn Battouta, B.P. 1014 RP<br>Rabat 10000, {'Maroc' if L=='fr' else 'Morocco'}</p>
<p><b>{t['director']}</b> : <a href="{R}{L}/people/aziz-ettouhami.html">Pr. Aziz ETTOUHAMI</a><br>
<b>{t['webmaster']}</b> : <a href="{R}{L}/people/younes-raoui.html">Pr. Younès RAOUI</a> — <a href="mailto:y.raoui@um5r.ac.ma">y.raoui@um5r.ac.ma</a></p></div>
<div class="map"><iframe title="Map" loading="lazy" src="https://www.openstreetmap.org/export/embed.html?bbox=-6.8640%2C33.9940%2C-6.8480%2C34.0040&amp;layer=mapnik&amp;marker=33.9990%2C-6.8560"></iframe></div></div>"""
    write(f"{L}/contact.html", page(L, "contact", t["contact"], body, R, "contact.html"))

def build_profile(m, L):
    t = T[L]; R = "../../"
    d = PUBS.get(m["slug"], {"pubs": [], "topics": [], "cited": 0})
    plist = d["pubs"]
    links = []
    q = (m["first"] + " " + m["last"]).replace(" ", "+")
    links.append(f'<a href="{e(m["scholar"]) if m.get("scholar") else "https://scholar.google.com/citations?view_op=search_authors&amp;mauthors=" + e(q)}" target="_blank" rel="noopener">Google Scholar</a>')
    if d.get("orcid"): links.append(f'<a href="{e(d["orcid"])}" target="_blank" rel="noopener">ORCID</a>')
    for oid in d.get("openalex", [])[:1]: links.append(f'<a href="https://openalex.org/{oid}" target="_blank" rel="noopener">OpenAlex</a>')
    studs = students_of(m["slug"])
    srows = "".join(f'<li><b>{e(s["first"])} {e(s["last"])}</b> — <i>{e(s["title"])}</i><br><span class="muted">'
                    f'{t["supervisor"]} : {person_ref(s["supervisor"], R, L)}'
                    f'{" · " + t["cosup"] + " : " + person_ref(s.get("cosupervisor"), R, L) if s.get("cosupervisor") else ""}'
                    f' · {t["started"]} {s["start"]}</span></li>' for s in studs)
    axes = "".join(f'<a class="chip" href="{R}{L}/research.html#{a}">{AXES[a][L]["t"]}</a>' for a in m.get("axes", []))
    topics = "".join(f"<li>{e(x)}</li>" for x in d.get("topics", [])[:8])
    years = sorted({p["year"] for p in plist if p.get("year")}, reverse=True)
    jump = " ".join(f'<a href="#y{y}">{y}</a>' for y in years)
    extras = []
    if m.get("director"): extras.append(t["director"] + " — LCS")
    if m.get("webmaster"): extras.append(t["webmaster"] + " — LCS")
    body = f"""<nav class="crumbs"><a href="{R}{L}/index.html">{t['home']}</a> › <a href="{R}{L}/people.html">{t['members']}</a> › {e(fullname(m))}</nav>
<div class="profile"><aside class="pcard">{avatar(m, 'lg')}
<h3>{t['contactinfo']}</h3><dl>
{'<dt>'+t['email']+'</dt><dd><a href="mailto:'+e(m['email'])+'">'+e(m['email'])+'</a></dd>' if m.get('email') else ''}
<dt>{t['address']}</dt><dd>{t['lab']} (LCS)<br>{t['fac']}<br>Av. Ibn Battouta, B.P. 1014 RP<br>Rabat 10000, {'Maroc' if L=='fr' else 'Morocco'}</dd></dl>
<h3>{t['profiles']}</h3><p class="links">{' · '.join(links)}</p>
<div class="minis"><div><b>{len(plist)}</b>{t['nb_pubs']}</div><div><b>{d.get('cited',0)}</b>{t['nb_cit']}</div><div><b>{len(studs)}</b>{t['nb_phd']}</div></div>
</aside>
<div class="pmain"><h1>{'Pr. ' if True else ''}{e(fullname(m))}</h1>
<p class="role">{e(role(m, L))}{'<br>' + '<br>'.join(extras) if extras else ''}<br>{t['lab']} — {t['fac']}, {t['uni']}</p>
<h2>{t['interests']}</h2><div class="chips">{axes}</div>
{'<ul class="topics">'+topics+'</ul>' if topics else ''}
{f'<h2>{t["cur_phd"]}</h2><ul class="students">{srows}</ul>' if studs else ''}
<h2 id="pubs">{t['pubs']} <span class="muted">({len(plist)})</span></h2>
<p class="jump">{jump}</p>
<p class="note">{t['pubnote']}</p>
{pubs_by_year(plist, R, L)}
</div></div>"""
    write(f"{L}/people/{m['slug']}.html", page(L, "members", fullname(m), body, R, f"people/{m['slug']}.html",
                                               desc=f"{fullname(m)} — {role(m, L)}, LCS, {t['fac']}"))

def build_root():
    write("CNAME", "lcs.fsr.um5.ac.ma\n")
    write("index.html", """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Laboratoire Conception & Systèmes — LCS · FSR</title>
<link rel="icon" href="assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css">
<script>try{var l=(navigator.language||'fr').slice(0,2);location.replace(l==='en'?'en/index.html':'fr/index.html')}catch(e){}</script>
</head><body><main class="wrap" style="padding:4rem 1rem;text-align:center">
<h1>Laboratoire Conception &amp; Systèmes (LCS)</h1><p>Faculté des Sciences de Rabat — Université Mohammed V de Rabat</p>
<p><a class="btn" href="fr/index.html">Français</a> <a class="btn ghost" href="en/index.html">English</a></p></main></body></html>""")
    write("assets/logo.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" color="#1f5fa8">' + LOGO.split(">", 1)[1].replace("</svg>", "") + "</svg>")
    write("404.html", """<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Page introuvable — LCS</title><link rel="stylesheet" href="/assets/style.css"></head><body><main class="wrap" style="padding:4rem 1rem;text-align:center"><h1>404</h1><p>Page introuvable / Page not found</p><p><a class="btn" href="/fr/index.html">Accueil</a> <a class="btn ghost" href="/en/index.html">Home</a></p></main></body></html>""")
    write(".nojekyll", "")

if __name__ == "__main__":
    build_root()
    for L in ("fr", "en"):
        build(L)
    print(f"OK — {len(MEMBERS)} membres, {len(ALLPUBS)} publications, {len(PHD)} doctorants")
