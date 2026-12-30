# GeoEnergy Insights

Analyse bimensuelle des marchés de l'énergie et de leur géopolitique, avec graphiques interactifs.

## Organisation

```
articles/        un fichier Markdown par numéro (le texte à écrire)
pages/           accueil, méthode, à propos
construire.py    transforme les textes en pages web
docs/            le site, tel qu'il est publié
  donnees/       les fichiers CSV
  assets/        style, graphiques, images, police
```

## Voir le site sur son ordinateur

Ouvrir `docs/index.html` d'un double-clic. Une connexion internet est nécessaire pour les graphiques (bibliothèque Plotly).

## Publier un nouveau numéro

1. Copier `articles/02-hiver-sans-qatar.md` sous un nouveau nom, par exemple `articles/03-titre.md`.
2. Modifier l'en-tête (numéro, adresse, titre, date) et le texte. L'image citée dans `apercu` va dans `docs/assets/images/`.
3. Mettre les données dans `docs/donnees/`.
4. Pour un graphique : écrire `[[graphique: nom]]` dans le texte, le décrire dans `GRAPHIQUES` (`construire.py`) et le dessiner dans `docs/assets/graphiques.js`.
5. Construire puis envoyer :

```
pip install markdown
python construire.py
git add .
git commit -m "Publie le numéro 3"
git push
```

L'accueil met à jour seul le titre à la une et la liste des numéros. Le résumé, les trois chiffres et la chaîne « Du détroit à la facture » se modifient dans `pages/accueil.html`.

## Mettre en ligne

GitHub Pages gratuit demande un dépôt public. Dans **Settings**, **Pages** : source « Deploy from a branch », branche `main`, dossier `/docs`.

## Sources et licences

Données : Bruegel, FRED, Yahoo Finance, Selectra, LSEG cité par Reuters. Chacune reste sous la licence de son producteur. Images : contient des données Copernicus Sentinel modifiées (2026). Police : Schibsted Grotesk (licence OFL).
