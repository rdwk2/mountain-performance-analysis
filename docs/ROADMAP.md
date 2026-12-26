# ROADMAP

> **La carte, volontairement grossière.** Le détail d'un jalon s'écrit juste avant
> de l'attaquer — écrire le détail du jalon 7 aujourd'hui, c'est du travail jeté.
> Les idées qui arrivent en cours de route vont dans `BACKLOG.md`, pas ici.

Deux pistes partagent ce dépôt et sa méthode : le **moteur de prédiction** (jalons
`M<n>`, ci-dessous) et la **piste analyse** (jalons `AN<n>`, en fin de fichier), qui
analyse les données d'entraînement, de récupération et de sommeil de l'athlète.

---

## Où en est le projet

- **Moteur de prédiction** : M0 à M4 livrés ; M5 (l'interface, chantier ouvert) a livré ses deux pages
  (`just ui`) ; M5-3 livrée, les profils de démo (`0022`) ; le « Fini quand » de la ROADMAP se constate à l'usage. M6b (la courbe, chantier ouvert) a livré
  l'estimation de la courbe personnelle (`just curve`), et sa mesure par le backtest
  contre la v0 (`docs/JOURNAL.md`). Livrés en M4 :
  l'appariement d'une trace à un tracé, les métriques d'erreur, la référence de
  répétabilité, le registre des expériences, `just backtest` à cinq modèles, son
  diagnostic de longue course et ses fourchettes (`0010` D12 et D11, au rapport complet ;
  les fourchettes aussi au registre), et l'admission exploratoire d'un effet (`0010` D10,
  hors le figement pour confirmation de D10.7), calculée par la bibliothèque — sa commande
  viendra avec le premier effet, au M6a ; enfin la sensibilité (`0010` D13,
  `just backtest courbe.csv --sensitivity`). L'origine glissante, rattachée à M6b, est livrée : OG-1, la
  règle à l'origine et `just curve --at` (`0020`) ; OG-2, le backtest glissant
  (`just backtest-rolling`, `0010`) ; OG-UI, les pages à l'origine et
  `mperf project --at` (`0016`, `0020`) ; OG-3, les trois exécutions réelles côte à
  côte (`docs/JOURNAL.md`).
- **Piste analyse** : cadrage livré (AN0 : charte, questions, décisions 0011 à 0013) ;
  AN1 (activités et montées) livré : son codec commun, l'ingestion des activités
  (`just ingest`), les horloges du moteur rendues communes (le temps de mouvement),
  les tables de `processed/` et la commande qui régénère `interim/` et `processed/`
  (`just process`), la figure de Q1 (`just q1`) ; l'ingestion d'une archive Strava
  (AN1-3, écrite par le moteur). AN2 (données journalières et tableau
  de bord) : l'ingestion lit plusieurs exports (AN2-0) et les données
  journalières, avec leurs vues (AN2-1) ; `mperf tables` en tire la table `jours`, avec
  les normales de six mesures, et lit le journal de l'athlète (AN2-2) ; l'interface la
  montre (la page « récupération »), avec la dernière figure de Q1 (AN2-3). AN2 est
  livrée. AN3 (Q2, l'efficience en montée) est livrée : la FC décalée de chaque
  montée (AN3-1a), les outils d'inférence (AN3-1), les positions des bornes de
  chaque montée et la demi-heure de FC la plus basse du jour (AN3-3a), le code de
  Q2, sa puissance et ses essais (AN3-3b), sa page (AN3-5). AN4 (les tableaux de
  bord) est commencée : la Fenêtre commune des pages de la piste (AN4-1), la
  bibliothèque du modèle de la montée (AN4-2a) et sa page (AN4-2b).

---

## Les trois principes qui gouvernent l'ordre

**1. Tranches verticales, pas couches horizontales.**
On ne fait pas « toute l'ingestion », puis « tout le modèle », puis « toute la viz ».
On fait un chemin fin de bout en bout, puis on l'épaissit. À chaque palier, quelque
chose marche et s'utilise.

**2. Les contrats avant les briques.**
Les schémas qui circulent entre les briques sont définis avant d'implémenter les
briques. C'est ce qui permet de remplacer une brique sans tout casser, et de
travailler sur deux briques en parallèle.

**3. La mesure avant les paramètres.**
Le harnais de backtest existe **avant** qu'on ajoute des effets au modèle. Un
paramètre qui ne fait pas baisser l'erreur mesurée ne rentre pas — ou rentre avec
une justification écrite.

---

## Jalons

M0 à M4 sont des étapes de construction, closes. M5 (interface), M6a (effets
géométriques), M6b (la courbe), M7 (effets physiologiques), M8 (incertitude) et M9
(vitrine) sont des **chantiers ouverts** : tant que le modèle s'améliore, ils ne se
ferment pas. Chaque PR d'un chantier se titre `M<n>-<k>`, numérotée à la suite
(`CLAUDE.md`, règle 8). Un chantier n'a pas de « Fini quand » à lui : celui écrit
ci-dessous sous un chantier vaut pour sa première PR (`M<n>-1`), ou pour la prochaine
dont la structure est connue. L'origine glissante (OG) est rattachée à M6b.

### M0 — Fondations
Le socle technique. Aucune logique métier.

- `pyproject.toml`, gestion d'environnement, structure `src/` + `tests/`
- `ruff` + `mypy` (strict sur `src/`) + `pytest`
- un `justfile` avec la commande unique `just check`
- CI GitHub Actions qui lance `just check` sur une machine vierge
- `.env.example` avec `MPA_DATA_DIR`, `.gitignore` qui exclut toute donnée

**Fini quand** : `just check` est vert sur un clone frais, la CI est verte, et le
repo ne contient aucune donnée personnelle.

---

### M1 — Contrats de données
Les schémas typés, sans aucune entrée/sortie.

- `Activity`, `TrackPointStream`, `PaceCurve`, `Route`, `Projection`, `Split`,
  `ReferencePerformance`
- validation (unités, plages, monotonie des cumuls)
- un dictionnaire de données dans `docs/`

**Fini quand** : les schémas sont typés, validés, testés sur des données
synthétiques, et documentés. Rien ne lit encore de fichier.

*Note : le contenu de `ReferencePerformance` dépend un peu de la métrique choisie
en M4. Le prévoir extensible plutôt que chercher à le figer maintenant.*

---

### M2 — GPX → profil
La moitié « tracé » de la tranche verticale.

- lecture GPX, nettoyage et lissage de l'altitude
- rééchantillonnage sur une grille à pas fixe (~50 m)
- pente par pas, cumuls D+/D−, détection des descentes (pour la « profondeur »)

**Fini quand** : une commande donne distance, D+, D−, profil, sur un GPX ; tests
d'invariants (D+ de la grille ≈ D+ du GPX, monotonie de la distance cumulée,
stabilité au changement de densité d'échantillonnage).

**Piège connu** : le lissage de l'altitude change le D+ total de plusieurs
centaines de mètres. Le paramètre de lissage doit être explicite et documenté,
pas enfoui.

---

### M3 — Moteur de projection v0
Le modèle le plus simple qui marche de bout en bout.

- courbe allure↔pente **figée** (reprise de l'ancien projet, cf. `MODELE_V1.md`)
- `durée_i = Δd_i × p(pente_i) / effort` : une allure `p` par pente, soit une vitesse
  `effort / p(pente)`. **Zéro fatigue, zéro altitude, zéro chaleur.**
- sortie : tableau de temps de passage (CSV/JSON)

**Fini quand** : `mperf project route.gpx --curve courbe.csv --effort 0.92` sort un tableau de passages.
C'est déjà un outil utilisable.

---

### M4 — Backtest ⭐
Le jalon qui transforme le projet. À partir d'ici, tout changement est mesurable.

- **Première tâche du jalon : choisir la métrique d'erreur**, avec les données
  sous les yeux. Candidats à départager :
  - erreur absolue moyenne sur le temps cumulé à chaque point de passage
  - erreur en % sur le temps total
  - erreur par type de segment (montée / descente raide / descente roulante / plat)
  - erreur en fonction de l'avancement dans la course (est-ce qu'on dérive ?)

  Le choix se justifie par l'usage : c'est pour planifier une course, donc
  l'erreur tardive coûte plus cher que l'erreur précoce.

- **baselines à battre** (sinon on ne sait pas si le modèle sert à quelque chose) :
  vitesse constante, règle de Naismith, fonction de Tobler
- **découpage entraînement / test explicite** — voir `CLAUDE.md`, section fuite de données
- `just backtest` → tableau d'erreurs par scénario

**Fini quand** : `just backtest` tourne, la métrique est documentée dans un
decision record, et on connaît l'erreur du moteur v0 contre les baselines.

---

### M5 — Interface v0 (moche, utile)
Volontairement laide. Le but est d'avoir l'outil sous la main tous les jours, et
de vérifier que l'API du moteur est utilisable.

- charger un GPX, choisir une courbe, régler les paramètres, voir profil + tableau
- export CSV
- **M5-3 — Profils de démo** : cinq personnages inventés, construits à la demande (`just demo`, `0022`)

**Point de conception qui rend la suite gratuite** : l'interface **génère ses
contrôles à partir du schéma de paramètres du moteur**. Chaque effet ajouté plus
tard apparaît tout seul, sans toucher au code de l'UI.

**Fini quand** : tu l'utilises pour une vraie sortie sans passer par la ligne de
commande.

---

### M6a — Effets géométriques ∥
Ne dépendent que du GPX et du jeu de backtest. Parallélisable avec M6b.

Un effet = une branche = une comparaison de backtest avant/après :

1. fade en montée (fatigue qui monte en 2ᵉ moitié)
2. fatigue en descente par **profondeur** de la descente en cours
3. facteur d'arrêts (temps écoulé vs temps de mouvement)
4. pénalité d'altitude

**Fini quand** : chaque effet a son avant/après chiffré dans le JOURNAL, et ceux
qui n'améliorent rien sont soit retirés, soit conservés avec une raison écrite.

---

### M6b — Ingestion Garmin + courbe personnelle ∥
L'autre moitié de la tranche verticale. Parallélisable avec M6a. **Partagé avec la
piste analyse** : elle écrit l'ingestion, le moteur estime la courbe.

- **À la piste analyse** (AN1, puis à la demande) :
  - acquisition : reprendre le script d'export de l'ancien projet (placé dans
    `legacy/`, ne pas le réécrire depuis zéro) → `raw/`, immuable, reprise après
    coupure ; reportée : en attendant, l'humain fait ses exports avec ce script,
    hors du dépôt, et l'ingestion les lit tous (AN2-0) ;
  - ingestion : `raw/` → contrats → `interim/`, dans `src/mountain_perf/ingest/`, aux
    conventions du moteur (m/s, distance de `gpx/geo.py`, profil de
    `gpx/profile.py`) ; les séries d'activité viennent des FIT, à pleine résolution
    (`docs/decisions/0013`) ;
  - les détecteurs de qualité (`QualityFlag`, écrêtage des pics).
- **Au moteur** :
  - **estimation robuste de la courbe**, sur les positions à pleine résolution et avec
    la chaîne du profil : binning par pente, filtrage par bande de FC, traitement des
    valeurs aberrantes, et surtout **une mesure de dispersion** (elle servira aux
    intervalles en M8) ;
  - la courbe personnelle remplace la courbe figée ; le backtest dit de combien on
    gagne.
- Le moteur lit `interim/` par ses contrats, jamais `processed/`, qui appartient à la
  piste analyse.

**Fini quand** : `mperf curve --hr-center <bpm>` régénère une courbe depuis les
données brutes, et le backtest mesure l'effet du changement de courbe.

**Test de non-régression offert** : la nouvelle implémentation doit retrouver
approximativement les courbes de l'ancien projet sur les mêmes entrées.

**Fait** avec M6b-1 (PR #37) et M6b-2 (le « Fini quand » ci-dessus ; M6b reste un chantier
ouvert) : `mperf curve` estime une courbe depuis `interim/`
(avec ou sans filtre de FC), à la grille, à la pente et à l'horloge du moteur
(`docs/decisions/0017`), et deux exécutions du backtest, l'une avec la courbe v0, l'autre
avec la neuve, estimée sans filtre, en ont mesuré l'effet (`docs/JOURNAL.md`, entrée
M6b-2 du 2026-10-29) ; la courbe neuve remplace la v0 comme base des expériences de M6a.
La non-régression ne retrouve pas les courbes de l'ancien projet : l'écart se sépare en
trois causes mesurées hors du dépôt (la source des points, l'opérateur de pente, la
définition du mouvement), et aucune n'est un défaut. Restent à la piste analyse
l'acquisition, reportée (ci-dessus), et les détecteurs de qualité (une ligne « (M6b) » du
`BACKLOG.md`) ; et, au `BACKLOG.md`, les autres lignes « (M6b) » encore ouvertes.

**Fait** avec M6b-3 : la courbe en couches, couche 1 — une règle de plus à l'origine,
`layered`, la forme sur 365 jours et le niveau tiré à mi-chemin vers les 56 derniers jours
(`docs/decisions/0025`) ; le défaut reste 56 jours. La prochaine : M6a-1 (la couche 2).

---

### OG — L'origine glissante, l'athlète comme dimension
Nécessite M6b, auquel elle est rattachée : OG-1 à OG-3 gardent leurs noms, la suite
du travail sur la courbe se titre `M6b-…` (`M6b-3`, la courbe en couches, est faite ; la
prochaine : M6a-1, la couche 2).

Le backtest projette aujourd'hui toutes les performances avec une seule courbe, déclarée
une fois, et la courbe neuve de M6b est estimée sur des performances qui la mesurent.
L'origine glissante remplace la courbe déclarée par une règle : pour chaque performance,
la courbe estimée sur les seules activités de l'athlète finies avant l'origine, chaque
score devenant une prévision hors échantillon. La même règle sert l'usage.

- passe experte 1 (la règle) ;
- **OG-1** : la règle à l'origine (`mperf curve --at`) ;
- **OG-1b** : les coutures de la règle (le fournisseur des intervalles, le compagnon en
  fonctions pures, la lecture depuis les octets), avant OG-UI et OG-2 ;
- **OG-UI** : les pages à l'origine et `mperf project course.gpx --at D`, en parallèle de
  la passe experte 2 (le backtest glissant) ;
- **OG-2** : le backtest glissant (`mperf backtest --rolling`), le registre au format
  6, les rapports (structurante : `0010`) ;
- les trois exécutions réelles, par rdw (28 jours, 56 jours, tout le passé) ;
- **OG-3** : le `JOURNAL`.

**Fini quand** : les trois exécutions réelles sont publiées côte à côte au `JOURNAL`, sur
les mêmes performances, sans qu'aucune fenêtre soit choisie après coup, et les pages de
l'interface donnent la courbe à l'origine d'une date.

**État** : OG-1 livrée (PR #41) : la règle à l'origine et `mperf curve --at` (`0020`) ;
OG-1b livrée : les coutures (`0020`, précision OG-1b) ; OG-2 livrée : le backtest
glissant (`0010`, précision OG-2) ; OG-UI livrée : les pages à l'origine et
`mperf project --at` (`0016`, `0020`, précisions OG-UI) ; les trois exécutions réelles
faites le 2026-11-15 (28 jours, 56 jours, tout le passé) et publiées au `JOURNAL`
(OG-3). **OG est fini.**

---

### M7 — Effets physiologiques et environnementaux
Nécessite M6b.

- chaleur basée sur la **température réelle** de chaque activité, pas sur un
  forfait horaire
- acclimatation à la chaleur comme modulateur
- dette de sommeil réelle (Body Battery / heures de sommeil) au lieu du forfait nuit
- éventuellement : état de forme au moment de la course

Même discipline qu'en M6a : un effet, une mesure, une décision.

---

### M8 — Incertitude et spécialisation du modèle
Le jalon « maths ».

- **fourchettes P50 / P80** dérivées des données : la dispersion de la courbe
  allure↔pente et l'erreur résiduelle mesurée au backtest donnent des quantiles.
  On remplace « j'ai bidouillé trois scénarios » par un intervalle calibré.
- **deux courbes de descente** : roulant / faux-plat descendant vs raide.
  (L'écart entre roulant et raide est à mesurer : sous-classes de descente du rapport
  D15, et question Q4 de la piste analyse.)
- vérifier la **calibration** de l'intervalle : sur N courses, ~80 % des temps
  réels doivent tomber dans l'intervalle P80. Sinon l'intervalle ment.

---

### M9 — Interface v1 et vitrine
- refonte de l'UI maintenant que le moteur est stable
- README avec captures, schéma d'architecture, résultats du backtest
- une page « comment marche le modèle » lisible par quelqu'un qui n'est pas du domaine

---

## Dépendances

```
M0 → M1 → M2 → M3 → M4 → M5
                         ├── M6a ──┐
                         └── M6b ──┴── M7 → M8 → M9
```

OG attend M6b, dont il réemploie l'estimateur.

M6a et M6b sont indépendants l'un de l'autre : rien de l'un ne bloque l'autre.
L'estimation de la courbe (M6b) attend l'ingestion des activités, écrite par la piste
analyse en AN1.

```
AN0 → AN1 → AN2 → AN3 → AN4 …
       └── interim/ ──→ M6b (courbe)
```

M7 attend aussi AN2, qui ingère les nuits et les jours (sommeil, Body Battery) ; M7
les lira par les vues des jours (AN2-1, `docs/decisions/0018`).

---

## Hors périmètre pour l'instant

Noté ici pour que ce soit clair que ce n'est pas oublié, mais volontairement écarté :

- VTT et ski de randonnée **pour le moteur** (le modèle allure↔pente ne se transpose
  pas tel quel) ; la piste analyse les étudie
- déploiement en ligne et gestion des données d'autres utilisateurs (la piste analyse
  vise un usage local par un autre athlète, sur ses propres données : un athlète, un
  `MPA_DATA_DIR`)
- planification d'entraînement

Ces sujets vivent dans `BACKLOG.md`.

---

## La piste analyse (AN)

Décidée le 2026-10-06. Même dépôt, même méthode (brief relu, mode plan, PR relue),
jalons `AN<n>`. Sa méthode est dans `docs/analyse/CHARTE.md`, ses questions dans
`docs/analyse/QUESTIONS.md`. Deux principes la gouvernent en plus des trois du
moteur :

- **Pour tout athlète.** Rien de propre à un athlète ni à sa montre dans le code : les
  seuils personnels se calculent depuis ses données ou se déclarent dans sa
  configuration.
- **Permanent.** Une question livre une commande ou une page qui se recalcule à
  chaque mise à jour des données, pas un rapport unique.

Elle partage avec le moteur l'ingestion et `interim/` (M6b). Elle a en propre
`processed/` (les tables d'analyse), ses résultats, et ses dépendances, déclarées à
part du cœur (`docs/decisions/0011`).

### AN0 — Cadrage
Examen des données (hors du dépôt), questions, charte, bibliothèques, et cette
documentation.

**Fini quand** : la PR de documentation est fusionnée et le brief d'AN1 est écrit.

---

### AN1 — Activités et montées
- avant le code : le codec rendu commun, dans une PR à part, avec l'accord du moteur
  (`docs/decisions/0013`, point 4)
- en deux temps : AN1-1, l'ingestion (jusqu'à `interim/` et aux vues du moteur) ; AN1-2,
  en trois PR : les horloges du moteur rendues communes, avec son accord (AN1-2a) ; les
  montées et les tables de `processed/`, avec la commande qui régénère `interim/` et
  `processed/` depuis `raw/` (AN1-2b) ; la figure de Q1 (AN1-2c)
- ingestion des activités : index de l'export et séries des FIT, contrats et lecteur
  d'`interim/` sans dépendance (`docs/decisions/0013`)
- vues `Activity` et `TrackPointStream` pour M6b, et table des types de la source vers
  `Sport`, relue par le moteur
- tables `activites` et `montees` de `processed/`, avec une définition de la montée
  dont on contrôle la stabilité (`docs/decisions/0014`), et `variantes`, les montées
  de ses variantes (`docs/decisions/0015`)
- figure descriptive de Q1 : la vitesse ascensionnelle à pente, gain et altitude
  comparables (la durée comparable se lit en gain, `docs/decisions/0014`)
- AN1-3 : l'ingestion d'une archive Strava (écrite par le moteur, avec l'accord de la
  piste)

**Fini quand** : une commande régénère `interim/` et `processed/` depuis `raw/`, les
vues du moteur se calculent depuis `interim/`, et la figure de Q1 se recalcule.

**Fini** avec la PR AN1-2c : `just process` régénère `interim/` et `processed/` depuis
`raw/`, les vues du moteur se calculent depuis `interim/`, `just q1` recalcule la figure
de Q1 (`docs/decisions/0015`).

---

### AN2 — Données journalières et tableau de bord
- plusieurs exports pour les activités (AN2-0) : chaque export dans
  `raw/garmin/<export>/`, aucun retiré, celui qui fait foi décidé activité par
  activité (`docs/decisions/0013`, précisions d'AN2-0)
- ingestion des nuits et des jours (sommeil, HRV, FC de repos, indicateurs de Garmin)
  (AN2-1) : un document par jour dans `interim/days/`, Training Status à part, l'export
  de référence décidé jour par jour, et des vues qui, prises à un instant, ne rendent que
  ce qui y est connu, sans seuil dans les fichiers (`docs/decisions/0018`)
- la table `jours` et les normales (AN2-2) : une ligne par jour du calendrier dans
  `processed/jours.parquet`, les normales de six mesures et leurs avertissements de
  rupture, le journal de l'athlète, l'activité du jour (`docs/decisions/0019`)
- tableau de bord du suivi de la récupération (AN2-3)

**AN2-2 faite** avec la PR AN2-2 : `mperf tables` (`just process`) écrit
`processed/jours.parquet` avec les trois tables d'AN1, dont les lignes ne changent pas ;
il lit `journal.csv`, et la provenance des tables porte les empreintes d'`interim/days/`
et du journal (`docs/decisions/0019` ; `0014`, précisions d'AN2-2). Reste le tableau de
bord (AN2-3).

**Fini** avec la PR AN2-3 : `just ui` montre la table `jours` (la page « récupération » :
les six mesures contre leur normale, le journal, l'activité du jour, la HRV selon
Garmin ; `docs/decisions/0019`, section AN2-3) et la dernière figure de Q1 (la page
« Q1 » ; `0015`, section AN2-3), sans rien calculer.

---

### AN3 — Une question par jalon (Q2)
Une question, ou deux très proches, par jalon, numéroté à son ouverture. Ordre prévu :
Q2, Q3, Q4 (Q3 et Q4 après AN4, note du 2026-11-21) ; les suivantes se choisissent à
l'ouverture de chaque jalon. Chaque
question a son plan d'analyse, relu avant le code (charte).

**AN3 — Q2** (l'efficience en montée). Premier sous-jalon, AN3-1a : la FC de chaque
montée, décalée de 60 s, mesurée par l'outil de FC du moteur rendu commun (`0014`,
précisions d'AN3-1a) ; puis les outils d'inférence (AN3-1, `0021`). AN3-3a : deux
données de plus pour Q2, les positions des bornes de chaque montée et l'instant de la
demi-heure de FC la plus basse du jour (`0014`, précisions d'AN3-3a ; `0019`). AN3-3b :
le code de Q2, `mperf q2 puissance` puis `mperf q2`, les vingt-quatre essais et leur
journal (`0023`). Le contrôle réel, le plan v2 et l'estimation se font hors du dépôt.
AN3-5 : la page de Q2 (`ui/q2.py`, `0016`, `0023`) ; sur la page récupération, les
nuits sans SpO2 rendues visibles.

**Fini** avec la PR AN3-5 : Q2 a son code, sa puissance et ses vingt-quatre essais
(`0023`), son estimation faite hors du dépôt telle que pré-enregistrée, et sa page,
qui montre le dernier résultat de `just q2` sans rien recalculer.

### AN4 — Les tableaux de bord
Après Q2, la piste se tourne vers les tableaux de bord (décision de rdw, 2026-11-21) :
des pages qui se recalculent à l'affichage depuis `processed/`, sans verdict (charte
§ 8), sur une même fenêtre de temps. AN4-1 : la Fenêtre (28, 56 ou 90 jours, tout
l'historique, ou une plage de dates ; 56 jours par défaut), ancrée au dernier jour
des données et gardée d'une page de la piste à l'autre ; la page « récupération » y
passe (`0019`, section AN4-1). AN4-2a : la bibliothèque du modèle de la montée
(`analyse/ascent/`, `0024`), sans page : la sélection des montées, la structure lue
dans la sortie sur toute l'histoire (l'effet de la FC, le déclin selon le D+,
l'altitude, le régime) et un niveau qui suit le temps, la Fenêtre mêlée à l'histoire
par un poids, le niveau de chaque jour, la tendance et son échelle, les états.
AN4-2b : la page « Montée » (`0024`, section AN4-2b) : la VAM à FC égale au fil des
jours, la VAM selon la FC, ce qui change avec l'altitude (la droite et des tranches
de 500 m lues dans la sortie). Suivront le déclin au fil d'une sortie (AN4-3) et une
sortie seule (AN4-4). Q3 et Q4 viennent ensuite.
