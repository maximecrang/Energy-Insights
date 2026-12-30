---
adresse: methode
titre: Méthode
chapo: Comment ces analyses sont produites, et ce qu'elles ne peuvent pas dire.
---

## Sources

Seules des sources ouvertes et citables sont utilisées. Pour chaque numéro, les données sont figées et versionnées dans le dépôt. Elles sont téléchargeables sur la page [Données](donnees.html).

| Source | Domaine | Accès |
|---|---|---|
| Bruegel | Importations de gaz de l'UE | Jeu de données libre |
| FRED (Réserve fédérale de Saint-Louis) | Prix du pétrole | CSV libre |
| Yahoo Finance | Prix du gaz TTF | Cotations consultables |
| Selectra, Kelwatt | Prix de l'électricité en France | Pages publiques |
| LSEG, cité par Reuters | Exportations de GNL américain | Presse |
| Copernicus Sentinel-2 | Images satellites | Données libres |
| Natural Earth | Fonds de carte | Domaine public |

## Chaîne de traitement

Les textes sont écrits en Markdown et les données conservées en CSV. Un script Python, `construire.py`, assemble les pages. Les graphiques sont dessinés dans le navigateur à partir de ces mêmes fichiers CSV, avec la bibliothèque Plotly.

## Ce que ces analyses ne font pas

Elles ne prédisent pas. Une reconstitution de flux décrit un état et identifie des contraintes ; elle n'établit pas de scénario probabilisé.

Elles ne remplacent pas l'accès terrain. Les données de flux agrégées masquent les arrangements bilatéraux, les réexportations et les stocks non déclarés.

Elles portent une position. Le choix des séries représentées est un choix éditorial.

## Corrections

Toute erreur factuelle signalée est corrigée, avec mention datée en bas de l'article concerné. L'historique Git conserve la version initiale.
