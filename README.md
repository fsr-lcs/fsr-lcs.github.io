# Site web du Laboratoire Conception & Systèmes (LCS)

Faculté des Sciences de Rabat — Université Mohammed V de Rabat.
Site statique bilingue (français `fr/`, anglais `en/`) publié par GitHub Pages.

Directeur : Pr. Aziz ETTOUHAMI · Webmaster : Pr. Younès RAOUI

## Mettre à jour le site

Toutes les pages HTML sont générées à partir des fichiers de `data/` :

| Fichier | Contenu |
|---|---|
| `data/members.json` | membres permanents (nom, courriel, fonction, axes, identifiants OpenAlex, lien Google Scholar) |
| `data/phd_students.json` | doctorants (nom, sujet, directeur, co-encadrant) |
| `data/site.json` | axes de recherche, anciens doctorants, projets |
| `data/publications.json` | publications (générées automatiquement) |

```bash
python3 tools/fetch_publications.py   # actualise les publications depuis OpenAlex
python3 build.py                      # régénère fr/ et en/
```

Puis valider (commit) et pousser : GitHub Pages publie automatiquement.

- **Photo d'un membre** : déposer `assets/photos/<slug>.jpg` (ex. `assets/photos/younes-raoui.jpg`), puis `python3 build.py`.
- **Lien Google Scholar** : renseigner `"scholar": "https://scholar.google.com/citations?user=XXXX"` dans `data/members.json`.
- **Nouveau membre** : ajouter une entrée dans `data/members.json` avec son identifiant OpenAlex (rechercher sur https://openalex.org).
