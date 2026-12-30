"""Construit le site : lit articles/ et pages/ (Markdown), écrit les pages HTML dans docs/.

Installation (une fois) : pip install markdown
Utilisation             : python construire.py
"""
import csv
import html
import json
import re
from pathlib import Path

import markdown

RACINE = Path(__file__).parent
DOCS = RACINE / "docs"
DEPOT = "https://github.com/maximecrang/energy-insights"
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
PLOTLY = ('<script defer src="https://cdn.jsdelivr.net/npm/plotly.js-basic-dist-min@4.4.0/plotly-basic.min.js" '
          'integrity="sha384-NsjWoGUjeD8u7vUi64XRbTEcZOsKkhPVZaveQXAejKz6/ZdTWSq982f+A0icC3kr" crossorigin="anonymous"></script>')

# Chaque graphique : titre (le constat), mesure (ce qu'on voit), source, boutons éventuels.
GRAPHIQUES = {
    "flux": ("Le gaz russe s'efface, le GNL américain monte par marches",
             "Approvisionnement gazier européen par fournisseur, T1 2019 à T2 2026",
             "Bruegel, <em>European natural gas imports</em>, version du 2 juillet 2026 (DOI 10.64153/WVKK8731). "
             "Les flux russes agrègent Nord Stream, Yamal, transit ukrainien, TurkStream et GNL russe.",
             ["Volumes", "Parts"]),
    "parts": ("Qui fournit l'Europe, avant et après",
              "Part de l'approvisionnement, en %, 2021 et premier semestre 2026",
              "Bruegel, <em>European natural gas imports</em>, version du 2 juillet 2026. S1 2026 annualisé sur six mois.", []),
    "mix": ("La Russie remplacée par la Norvège et le GNL américain",
            "Part de l'approvisionnement, en %, 2021 et premier semestre 2026",
            "Bruegel, <em>European natural gas imports</em>, version du 2 juillet 2026.", []),
    "prix": ("Depuis janvier, le gaz a monté bien plus que le pétrole",
             "Gaz TTF et Brent daté depuis janvier 2026",
             "FRED (Brent daté, jusqu'au 24 novembre), Yahoo Finance (TTF, contrat du mois suivant, jusqu'au 2 décembre).",
             ["Base 100", "Gaz, €/MWh", "Pétrole, $"]),
    "forward": ("Le marché paie l'hiver deux fois plus cher que le printemps",
                "Prix à terme de l'électricité française en base, €/MWh, cotations du 12 novembre 2026",
                "Selectra (contrats à terme), Kelwatt (moyennes spot).", []),
    "gnl-us": ("L'Europe aspire le GNL américain, l'Asie recule",
               "Exportations américaines de GNL, en millions de tonnes",
               "LSEG (données préliminaires), cité par Reuters le 1er décembre 2026.", []),
}
JEUX = [
    ("approvisionnement.csv", 1, "Volumes trimestriels de gaz par fournisseur, en milliards de m³, 2019-2026", "Bruegel"),
    ("parts-marche.csv", 1, "Parts de marché des fournisseurs, en %, 2021 et S1 2026", "Bruegel"),
    ("ttf.csv", 2, "Prix du gaz TTF, contrat du mois suivant, en €/MWh", "Yahoo Finance"),
    ("brent.csv", 2, "Prix du Brent daté, en dollars par baril", "FRED"),
    ("courbe_forward.csv", 2, "Prix à terme de l'électricité française, en €/MWh", "Selectra"),
    ("gnl_us_destinations.csv", 2, "Destinations du GNL américain, en millions de tonnes", "LSEG, cité par Reuters"),
]


def lire(chemin):
    """Sépare l'en-tête (entre ---) du texte."""
    _, entete, corps = chemin.read_text(encoding="utf-8").split("---\n", 2)
    infos = dict(l.split(": ", 1) for l in entete.strip().splitlines())
    return infos, corps


def date_fr(iso):
    a, m, j = iso.split("-")
    return f"{'1er' if j == '01' else int(j)} {MOIS[int(m) - 1]} {a}"


def typo(texte):
    """Espaces insécables de la typographie française (hors balises)."""
    def sur_texte(t):
        t = re.sub(r" ([;:!?»%€$])", "\u00a0\\1", t).replace("« ", "«\u00a0")
        t = t.replace("'", "’")
        return re.sub(r"\b1er\b", "1<sup>er</sup>", t)
    return "".join(m if m.startswith("<") else sur_texte(m) for m in re.split(r"(<[^>]+>)", texte))


def source(texte):
    return f'<p class="source"><strong>Source :</strong> {texte}</p>'


def bloc(m, r):
    genre, nom = m.group(1), m.group(2)
    if genre == "graphique":
        titre, mesure, src, boutons = GRAPHIQUES[nom]
        b = "".join(f'<button type="button" data-vue="{i}" aria-pressed="{"true" if i == 0 else "false"}">{t}</button>'
                    for i, t in enumerate(boutons))
        b = f'<div class="bascule" role="group" aria-label="Affichage">{b}</div>' if b else ""
        return (f'<figure class="graphique"><div class="graphique-tete"><figcaption><p class="graphique-titre">{titre}</p>'
                f'<p class="mesure">{mesure}</p></figcaption>{b}</div>'
                f'<div class="trace" data-graphique="{nom}" role="img" aria-label="{html.escape(titre)}. {html.escape(mesure)}"></div>'
                f'{source(src)}</figure>')
    if genre == "carte":
        return (f'<figure class="large"><a href="{r}assets/images/carte-ormuz.png"><img src="{r}assets/images/carte-ormuz.png" '
                'width="1736" height="1055" loading="lazy" alt="Carte du Golfe : route maritime par le détroit d\'Ormuz, oléoducs '
                'vers Yanbu et Fujaïrah, sites de Ras Laffan, Ras Tanura et Kharg"></a>'
                + source("Natural Earth (fond de carte), EIA et AIE (ordres de grandeur). Tracés schématiques.") + "</figure>")
    return (f'<figure class="graphique"><figcaption><p class="graphique-titre">Ras Laffan vu de l\'espace</p>'
            '<p class="mesure">Glisser le curseur pour comparer le 3 janvier et le 21 novembre 2026</p></figcaption>'
            f'<div class="comparateur"><img src="{r}assets/images/ras-laffan-2026-11-21.jpg" loading="lazy" alt="Ras Laffan le 21 novembre 2026">'
            f'<img class="avant" src="{r}assets/images/ras-laffan-2026-01-03.jpg" loading="lazy" alt="Ras Laffan le 3 janvier 2026, avant la guerre">'
            '<span class="puce g">3 janv.</span><span class="puce d">21 nov.</span><span class="poignee"></span>'
            '<input type="range" min="0" max="100" value="50" aria-label="Position de la comparaison"></div>'
            + source("Copernicus Sentinel-2. Contient des données Copernicus Sentinel modifiées (2026).") + "</figure>")


def convertir(corps, r=""):
    md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"])
    h = md.convert(corps)
    h = h.replace("<table>", '<div class="tableau"><table>').replace("</table>", "</table></div>")
    h = typo(h)
    h = re.sub(r"<p>\[\[(\w+)\s*: ([\w-]+)\]\]</p>", lambda m: typo(bloc(m, r)), h.replace("[[graphique\u00a0:", "[[graphique:").replace("[[carte\u00a0:", "[[carte:"))
    return h, [t["name"] for t in md.toc_tokens], md.toc_tokens


def page(titre, description, contenu, r="", scripts="", classe=""):
    return f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titre)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="icon" href="{r}assets/images/icone.svg" type="image/svg+xml">
<link rel="stylesheet" href="{r}assets/style.css">
{scripts}
</head>
<body class="{classe}">
<a class="evitement" href="#contenu">Aller au contenu</a>
<header class="entete"><nav aria-label="Navigation principale">
<a class="marque" href="{r}index.html"><img src="{r}assets/images/icone.svg" width="26" height="26" alt="">GeoEnergy Insights</a>
<div class="menu"><a href="{r}index.html#numeros">Numéros</a><a href="{r}donnees.html">Données</a><a href="{r}methode.html">Méthode</a><a href="{r}a-propos.html">À propos</a></div>
</nav></header>
<main id="contenu">
{contenu}
</main>
<footer class="pied"><div><p><strong>GeoEnergy Insights</strong> · bimensuel des marchés de l’énergie</p>
<p>Code et données sur <a href="{DEPOT}">GitHub</a></p></div></footer>
</body>
</html>
"""


def ecrire(chemin, texte):
    (DOCS / chemin).parent.mkdir(parents=True, exist_ok=True)
    (DOCS / chemin).write_text(texte, encoding="utf-8")
    print("écrit :", chemin)


def article(a, corps, precedent, suivant):
    r = "../../"
    h, _, sommaire = convertir(corps, r)
    liens = "".join(f'<a href="#{s["id"]}">{typo(s["name"])}</a>' for s in sommaire)
    puces = "".join(f"<li>{typo(p.strip())}</li>" for p in a["essentiel"].split("|"))
    nav = ""
    if precedent:
        nav += f'<a href="../{precedent["adresse"]}/index.html"><span>Numéro précédent</span>{typo(precedent["titre"])}</a>'
    if suivant:
        nav += f'<a href="../{suivant["adresse"]}/index.html"><span>Numéro suivant</span>{typo(suivant["titre"])}</a>'
    contenu = f"""<article class="article">
<header class="article-tete"><p class="surtitre">Numéro {a['numero']} · {a['dossier']}</p>
<h1>{typo(a['titre'])}</h1><p class="chapo">{typo(a['chapo'])}</p>
<p class="meta">{date_fr(a['date'])} · {a['minutes']} min de lecture</p></header>
<div class="colonnes"><div class="texte">
<aside class="essentiel" aria-labelledby="essentiel"><h2 id="essentiel">L’essentiel</h2><ul>{puces}</ul></aside>
{h}
</div><nav class="sommaire" aria-label="Sommaire de l’article"><p>Dans cet article</p>{liens}</nav></div>
<nav class="autres" aria-label="Autres numéros">{nav}</nav>
</article>"""
    scripts = PLOTLY + "".join(f'\n<script defer src="{r}assets/{f}.js"></script>' for f in ("donnees", "graphiques", "site"))
    ecrire(f"numeros/{a['adresse']}/index.html",
           page(f"{a['titre']} | GeoEnergy Insights", a["chapo"], contenu, r, scripts))


def accueil(articles):
    une = articles[-1]
    cartes = "".join(f"""<a class="carte" href="numeros/{a['adresse']}/index.html"><img src="assets/images/{a['apercu']}" alt="" loading="lazy">
<div><p class="surtitre">Numéro {a['numero']} · {date_fr(a['date'])}</p><h3>{typo(a['titre'])}</h3><p>{typo(a['resume'])}</p></div></a>"""
                     for a in reversed(articles))
    modele = (RACINE / "pages" / "accueil.html").read_text(encoding="utf-8")
    for cle, v in {"une_adresse": une["adresse"], "une_titre": typo(une["titre"]), "une_numero": une["numero"],
                   "une_date": date_fr(une["date"]), "une_minutes": une["minutes"], "cartes": cartes}.items():
        modele = modele.replace("{{" + cle + "}}", str(v))
    ecrire("index.html", page("GeoEnergy Insights : les marchés de l'énergie, choc par choc",
                              "Analyse bimensuelle des marchés de l'énergie et de leur géopolitique, avec graphiques interactifs.",
                              typo(modele)))


def main():
    # Les CSV deviennent un petit fichier JavaScript : les pages s'ouvrent ainsi même sans serveur.
    donnees = {f.stem: list(csv.DictReader(f.open(encoding="utf-8"))) for f in sorted((DOCS / "donnees").glob("*.csv"))}
    ecrire("assets/donnees.js", "window.DONNEES = " + json.dumps(donnees, ensure_ascii=False) + ";\n")

    lus = sorted((lire(f) for f in (RACINE / "articles").glob("*.md")), key=lambda x: int(x[0]["numero"]))
    for a, corps in lus:
        a["minutes"] = max(1, round(len(re.sub(r"\]\(\S+\)", "", corps.split("## Sources")[0]).split()) / 220))
    infos = [a for a, _ in lus]
    for i, (a, corps) in enumerate(lus):
        article(a, corps, infos[i - 1] if i else None, infos[i + 1] if i + 1 < len(lus) else None)
    accueil(infos)

    for f in ("methode", "a-propos"):
        p, corps = lire(RACINE / "pages" / f"{f}.md")
        h, _, _ = convertir(corps)
        ecrire(f"{f}.html", page(f"{p['titre']} | GeoEnergy Insights", p["chapo"],
               f'<div class="simple"><h1>{p["titre"]}</h1><p class="chapo">{typo(p["chapo"])}</p><div class="texte">{h}</div></div>'))

    lignes = "".join(f'<tr><td><a href="donnees/{n}" download>{n}</a></td><td>{d}</td><td>{s}</td>'
                     f'<td><a href="numeros/{infos[k - 1]["adresse"]}/index.html">N° {k}</a></td></tr>' for n, k, d, s in JEUX)
    ecrire("donnees.html", page("Données | GeoEnergy Insights", "Les jeux de données de chaque numéro, au format CSV.", typo(
        '<div class="simple"><h1>Données</h1><p class="chapo">Les séries utilisées dans chaque numéro, au format CSV. '
        'Elles restent sous la licence de leurs producteurs.</p><div class="tableau"><table><thead><tr><th>Fichier</th>'
        f'<th>Contenu</th><th>Source</th><th>Utilisé dans</th></tr></thead><tbody>{lignes}</tbody></table></div></div>')))


if __name__ == "__main__":
    main()
