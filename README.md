# LEARN It 💾 — Concepts informatiques

Recueil, en une seule page HTML, des fiches « Concept informatique du jour » envoyées par LEARN It 💾 à Barbara depuis le 2 novembre 2026.

## Ce qu'il y a dans la page

- `index.html` : fichier unique et autonome, à ouvrir dans n'importe quel navigateur (ordinateur ou téléphone).
- Un sommaire cliquable (date + sujet), avec un champ pour filtrer les fiches par titre ou par mot présent dans le texte (ex. « FHIR », « cron », « RGPD »).
- Une section par fiche, dans l'ordre chronologique, avec un identifiant stable de la forme `2026-11-02-dns` : on peut donc partager un lien direct, par exemple `index.html#2026-11-21-sauvegardes`.
- Les exemples de code avec coloration syntaxique (highlight.js chargé depuis un CDN ; sans connexion, le code reste lisible, simplement sans couleurs).
- Mode clair ou sombre selon le réglage de l'appareil, lien « Retour au sommaire » après chaque fiche et bouton « ↑ Haut ».
- Accessibilité : `lang="fr"`, HTML sémantique, contrastes suffisants, focus clavier visible, tableaux et blocs de code accessibles au clavier.

## Ajouter une nouvelle fiche

Deux repères sont prévus dans `index.html` :

1. `<!-- NOUVELLE-ENTREE-SOMMAIRE -->` : insérer juste au-dessus une ligne de sommaire, sur le modèle
   `<li><a href="#2026-11-23-nodejs"><time datetime="2026-11-23">23/11</time> <span>Node.js et npm</span></a></li>`
2. `<!-- NOUVELLE-FICHE -->` : insérer juste au-dessus la nouvelle `<section id="2026-11-23-nodejs" class="fiche" …>`, sur le modèle des sections existantes.

Il faut que l'`id` de la section et le lien du sommaire soient identiques.

## Fichiers annexes

- `src/` : le texte de chaque fiche tel qu'il a été envoyé.
- `tools/` : le script qui génère la page (`python3 tools/build.py`), le gabarit `template.html`, les repères de mise en forme (`spec_a.py`, `spec_b.py`, `spec_c.py`) et les liens (`links.py`).

Pour publier avec GitHub Pages, seuls `index.html` et ce `README.md` sont nécessaires.

## Note sur la fidélité des textes

Les textes sont ceux des messages envoyés. La mise en page (titres, listes, tableaux, retours à la ligne des exemples de code) a été reconstituée. Quelques caractères perdus dans les exemples (`|`, `*`, `#` en début de commentaire, `__`) ont été rétablis là où il n'y avait aucun doute. Les liens cliquables d'origine n'avaient presque pas été conservés. Ils ont été rétablis ainsi :

- 3 liens reprennent l'URL exacte du message d'origine (PageSpeed Insights, web.dev Core Web Vitals, article « Why language models hallucinate ») ;
- les autres liens des fiches du 2 au 21 novembre pointent vers la page officielle de la ressource citée, identifiée et vérifiée le 22/11/2026 (l'URL d'origine n'a pas pu être retrouvée : elle peut donc différer légèrement de celle du message) ;
- la liste des liens et leur provenance se trouve dans `tools/links.py` ;
- les ressources impossibles à identifier avec certitude, ou dont le site ne répondait pas, restent en texte simple.

