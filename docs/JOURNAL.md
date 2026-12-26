# JOURNAL

> Trace chronologique de ce qui a été fait, pour ne pas se re-raconter.
> **Une entrée par session de travail**, ajoutée en haut : date · ce qui a été fait ·
> la conclusion · où c'est rangé.
> Le détail vit dans le code et les livrables ; ici c'est l'index.
> Les décisions structurantes ont leur propre fichier dans `decisions/`.

Format :

```
### AAAA-MM-JJ · Titre court
Ce qui a été fait. Ce qu'on en conclut. Où c'est rangé.
Backtest (à partir de M4) : métrique avant → après.
```

---

### 2026-12-26 · AN4-2b, la page « Montée »
La septième page de l'appli : la VAM à FC égale au fil des jours (G1), la VAM selon la FC
(G2), ce qui change avec l'altitude (G6), sur la Fenêtre commune. Les tranches
d'altitude de 500 m (`analyse/ascent/altitude.py` : la règle répétée des trois sorties,
l'écart à la référence lu dans la sortie), la vue et ses phrases
(`analyse/ascent/view.py`, Python pur), la page (`ui/montee.py`) et ses réglages dans la
barre latérale (`ui/piste.py`), gardés d'une page à l'autre ; l'étage 1 et les tranches en
mémoire, une entrée par choix de régimes. La page récupération dit une Fenêtre sans jour,
et « la Fenêtre » au lieu de « la période ». Les textes (annexe D du brief). Précisions de
la conception au plan : la clé du contrôle de la FC porte la FC de référence (Streamlit
ignore un défaut qui change sous la même clé) ; `suite` coupe les courbes de G1 à chaque
trou ; le jour de la dernière sortie répété en pointillé. Les valeurs du monde F, toutes
dans leurs tolérances. Sur les versions réduites des cinq profils de démo, la page dit
qu'il manque des montées, sans graphique. Le rendu n'a pas été regardé dans un
navigateur : la session ne lance pas l'interface. Vérifié : ruff, mypy et les tests du
commit avant chaque commit ; les 38 contre-épreuves F1 à F38, en worktrees détachés :
toutes tuées ; avant le dernier commit, `just check` en une passe sous Windows (`just
lint`, `just types`, puis pytest avec tous les extras en six lots parallèles de
fichiers ; trois tests de temps ou de pool de processus rouges sous la charge, verts
rejoués seuls) : vert, N = 12 829 (réussis et sautés). Une première passe jetée : une
erreur du lanceur faisait jouer la suite entière à chaque lot.
Conclusion : le modèle de la montée se lit dans l'appli, chaque état dit par une phrase.
Rangé dans `src/mountain_perf/analyse/ascent/`, `src/mountain_perf/ui/`,
`tests/test_analyse_ascent_altitude.py`, `tests/test_analyse_ascent_view.py`,
`tests/test_ui_montee.py`, `docs/decisions/0024-modele-de-la-montee.md`, branche
`an4/page-montee`.

### 2026-11-26 · M6b-3, les correctifs de la relecture
`main` fusionné dans la branche (la #59, AN4-2a) : deux conflits, `docs/README.md` (`0024`
puis `0025`) et `docs/JOURNAL.md` (toutes les entrées gardées). Aucun changement sous
`src/`. Des tests : T1 (une activité écartée par la sélection, sans intervalle retenu ou
trop courte, hors de l'ajustement) ; T2 (l'accord : la condition R sur une forme de 300
jours, trois branches de 2 ter) ; T3 (la couche sans correction garde sa fenêtre, son κ et
sa borne) ; T4 (les tranches 0 et 37) ; T5 (une correction sans quantiles de niveau) ; T6
(R1 et R7 sous « médiane », le seuil de la médiane franchi) ; T7 (les invariants de
`LevelLayer`, `_check_level`, `RollingDeclaration` et du format 7) ; T8 (une cellule de
0,5 s de temps M dans `activity_bins`) ; trois noms de tests corrigés. `0025` dit la
confirmation E7 ; cinq lignes au `BACKLOG`. Vérifié : ruff, mypy et les tests touchés à
chaque commit ; les 20 contre-épreuves de la consigne, une à une dans un worktree détaché :
toutes rouges (par une assertion, un `pytest.raises` qui ne lève pas, ou l'exception
attendue : `ContractError` sous `b1_k0` et `b1_k37`, `AttributeError` sous
`b3_level_none`, `ValueError` de `zip` sous `a_length`), l'arbre propre après chacune ;
avant le dernier commit, `just check` en une passe sous Windows (`just lint`, `just
types`, puis pytest avec tous les extras en dix lots parallèles de fichiers ; six tests
de temps ou de pool de processus rouges sous la charge, verts rejoués seuls) : vert,
N = 12 741 (réussis et sautés). Une première passe coupée par Claude Code (« mémoire
basse », à tort), relancée hors de lui.
Conclusion : la règle en couches est tenue par ses tests aux points que la relecture a
nommés. Rangé dans `tests/test_m6b3_rule.py`, `tests/test_m6b3_rolling.py`,
`tests/test_og2_contracts.py`, `tests/test_estimation_levels.py`,
`tests/test_estimation_curve.py`, `docs/decisions/0025-courbe-en-couches.md`, branche
`m6b-3/courbe-en-couches`.

### 2026-11-24 · M6b-3 — La courbe en couches : la couche 1
Une règle de plus à l'origine, `layered` : la courbe de 365 jours dont les vitesses sont
multipliées par `exp(−½ Δ)`, `Δ` l'écart des 56 derniers jours tiré d'un ajustement joint
des niveaux par activité (`estimation/levels.py`, `docs/decisions/0025`), dans
`mperf curve --at`, `mperf project --at`, le backtest glissant (registre au format 7) et
les pages. Le défaut reste 56 jours. La suite : une exécution comparée des courses
passées sous 56 jours et sous `layered`, puis la décision du défaut par rdw.

### 2026-11-24 · AN4-2a, les correctifs de la relecture
Après la vérification de la PR par la conception, le balayage mutmut et la relecture
d'une C : aucun défaut de calcul, aucun changement sous `src/`. Des tests : S10 (un motif
compté deux fois), S11 (`session_count` absent), S12 (le jour local de la sortie, à
+02:00, +14:00 et −12:00) ; T7 (les degrés de `s²_e` à `q = 3`), T13 (λ sort du plan,
l'intervalle de `rho` au rang du plan réduit), T14 (`g` non estimé), T15 (`G = 10`),
T16 (une colonne de deux sorties), T18 (« non séparable » sur β ou sur `g` seul), T19
(seule `InferenceError` est rattrapée) ; W16 à W21 (une Fenêtre qui finit avant
l'histoire, `τ(w)` à la longueur de la Fenêtre et depuis le dernier jour des données, `g`
non emprunté, l'ordre des états, le premier oui de β et `g` de la Fenêtre, `τ(w)` nul),
W10 (l'intervalle à `Z`) ; J14 (les moyennes de `daily_level` sur la fenêtre du
lissage) ; K7 (le niveau de `cr2_interval`). Deux règles de l'étage 1 écrites dans
`0024` ; trois lignes au `BACKLOG`. Vérifié : ruff, mypy et les tests du commit avant
chaque commit ; avant le dernier, `just check` en une passe (`just lint`, `just types`,
puis pytest avec tous les extras, en douze lots parallèles de fichiers ; six tests de
temps ou de sous-processus rouges dans les lots, verts rejoués seuls), sous Windows :
vert, N = 12 659 (réussis et sautés). Les 28 contre-épreuves F46 à F72 et F57 bis, en
worktrees détachés : toutes tuées, par une assertion ; F57, F57 bis et F72 par l'échec de
`pytest.raises` (DID NOT RAISE) ; F51 par T14, par l'exception du code (`ValueError` de
`kept.index`), contraire au § 4.1 du brief. Le lanceur des lots coupé par Claude Code
(« mémoire basse », à tort), quatre lots emportés avec lui et relancés.
Conclusion : la bibliothèque est tenue par ses tests jusqu'aux bornes que la relecture a
nommées. Rangé dans `tests/test_analyse_ascent_*.py`,
`tests/test_analyse_inference_clusters.py`, `docs/decisions/0024-modele-de-la-montee.md`,
branche `an4/montee`.

### 2026-11-23 · AN4-2a, la bibliothèque du modèle de la montée
Le paquet `analyse/ascent/`, Python pur, sans numpy, sans page : la sélection des
montées (six motifs dans leur ordre, l'appareil et le journal marqués), les références
de l'année écoulée, l'étage 1 en deux temps (MCO centrés par sortie, covariance CR2 et
degrés de Bell-McCaffrey, puis le REML à trois composantes des résumés de sortie), la
vitesse habituelle `τ`, l'étage 3 (le niveau du jour, gelé à la dernière sortie),
l'étage 2 (la Fenêtre, sa tendance, son échelle, β et `g` mêlés à l'histoire, la courbe
de G2) et les états. Dans `inference/clusters.py`, deux fonctions ajoutées
(`bell_mccaffrey_df`, `cr2_interval`), rien de changé. La décision `0024` et les textes
(annexe D du brief, refaite contre `main` après la fusion de la #58, qui s'est faite sans
conflit). Précisions de la conception au plan : β ou `g` non estimé rend « données
insuffisantes » (T7 ter, F45) ; `Band` défini dans `daily.py`, réexporté par
`window_fit.py`. Les valeurs du monde E et les cas à la main du brief, toutes dans leurs
tolérances. Vérifié : ruff, mypy et les tests du commit avant chaque commit ; avant le
dernier, `just check` en une passe (`just lint`, `just types`, puis pytest avec tous les
extras, en douze lots parallèles de fichiers ; cinq tests de temps rouges sous la charge,
verts rejoués seuls), sous Windows : vert, N = 12 640 (réussis et sautés). Les 45
contre-épreuves, en worktrees détachés : toutes tuées ; F33 a demandé un test de plus
(W15 bis, une histoire de plus d'un an). Trois passes complètes perdues : une coupée par
Claude Code, deux ratées (un défaut du script de lots, puis le disque C: plein). Deux
lignes au `BACKLOG`.
Conclusion : la bibliothèque du modèle de la montée est prête pour la page d'AN4-2b.
Rangé dans `src/mountain_perf/analyse/ascent/`,
`src/mountain_perf/analyse/inference/clusters.py`,
`docs/decisions/0024-modele-de-la-montee.md`, branche `an4/montee`.

### 2026-11-23 · docs — Les noms des jalons, et quatre lignes du BACKLOG
Les titres des PR : `M<n>-<k>` dans des chantiers ouverts (M5 à M9), l'origine glissante
rattachée à M6b, `docs — …` hors chantier (`CLAUDE.md`, règle 8 ; `docs/ROADMAP.md`,
« Jalons », l'état et OG). La formule du moteur v0 écrite comme il la calcule
(`durée_i = Δd_i × p(pente_i) / effort`) dans la ROADMAP (M3) et `docs/MODELE_V1.md` ;
la règle 1 dit ce que le hook ne protège plus dans une copie sans dossier de données
connu ; « Python 3.12 » dans `CLAUDE.md`, comme `README.md` et `CONTRIBUTING.md`. Au
`BACKLOG`, quatre lignes barrées (deux déjà faites, relevées) et une réécrite : le test
qui rougit sous Python 3.13 reste ouvert. Après une relecture bornée : la règle 1 dit ce
que le hook refuse encore sans dossier connu (les commandes de l'humain, et celles qui
nomment `MPA_DATA_DIR`) ; M5 et M6b dits chantiers ouverts dans la ROADMAP et le
`README.md` ; le « Fini quand » d'un chantier borné à sa première PR ; les notations de
`MODELE_V1.md` ; deux lignes neuves au `BACKLOG` (la docstring du hook, le « Fini quand »
de M6a).
Vérifié : ruff, mypy et les tests des documents ; pas de `just check` complet
(documents seuls, allègement de la consigne).
Rangé dans `CLAUDE.md`, `docs/ROADMAP.md`, `docs/MODELE_V1.md`, `BACKLOG.md`, branche
`docs/noms-des-jalons`.

### 2026-11-23 · AN4-1, les correctifs de la relecture
Après la relecture de la PR (une C) et le balayage de mutation : aucun défaut de code,
aucun changement sous `src/`. Des tests : P13, la Fenêtre gardée par un vrai changement
de page (une appli jetable par `st.navigation`, sans l'avertissement « default value »
de Streamlit) ; P13 bis, six clés distinctes ; P5, le format des dates ; P7, P8 bis et
`test_an_empty_table_is_said`, la seule légende des données ; P14, des tables sans jour
et une montée, la radio lue par une assertion (un commit à part, après que la
contre-épreuve F27 l'a tuée par une exception) ; V7, la vue par défaut d'une table
courte. Les textes : `QUESTIONS.md` en version 2 (Q14) ; deux lignes au `BACKLOG`.
Vérifié : ruff, mypy et les tests du commit avant chaque commit ; avant le dernier,
`just check` en une passe (`just lint`, `just types`, puis pytest avec tous les extras),
sous Windows : vert, N = 12 553 (réussis et sautés). Contre-épreuves F24 à F30, en
worktrees détachés : toutes tuées par une assertion (F27 rejouée contre le commit de
P14).
Conclusion : la Fenêtre est tenue par ses tests jusqu'au changement de page. Rangé dans
`tests/test_ui_piste.py`, `tests/test_analyse_recovery.py`,
`tests/test_ui_recuperation.py`, `docs/analyse/QUESTIONS.md`, branche `an4/fenetre`.

### 2026-11-23 · AN4-1, la Fenêtre commune et la clôture d'AN3
La Fenêtre des pages de la piste : 28, 56 ou 90 jours, tout l'historique ou une plage
de dates, 56 jours par défaut, ancrée au dernier jour des données (jours de `jours` et
jours locaux du départ des montées). Ses bornes dans `analyse/window.py` (Python pur) ;
le contrôle, dans la barre latérale, et la lecture des tables, déplacée sans changer,
dans `ui/piste.py`, qui entre dans `PISTE_PAGES` ; le choix gardé d'une page à l'autre
par des clés de session à part. La page « récupération » y passe (`recovery_view(…,
window=…)`), le bouton « Période » disparaît ; `recovery_view.json` perd ses deux clés
`everything`. Les textes de la clôture d'AN3 (annexe D, refaite contre `3573f38` après
la fusion de la #56, qui s'est faite sans conflit). Vérifié : ruff, mypy et les tests
ciblés avant chaque commit ; avant le dernier, `just check` en une passe (`just lint`,
`just types`, puis pytest avec tous les extras), sous Windows : vert, N = 12 544
(réussis et sautés). Les 23 contre-épreuves du brief, en worktrees détachés : toutes
tuées, aucun test ajouté. Le hook a refusé une commande Bash qui portait un script avec
le texte du code (faux positif : « just process », dans un message recopié de la page,
la commande n'écrivant que sous `src/`) ; arrêt, puis, avec l'accord de rdw, le code et
les tests écrits par les outils d'écriture et d'édition de fichiers ; une ligne au
`BACKLOG`.
Conclusion : la Fenêtre est en place, sur la page « récupération » seule. Rangé dans
`src/mountain_perf/analyse/window.py`, `src/mountain_perf/ui/piste.py`,
`docs/decisions/0019` (section AN4-1), branche `an4/fenetre`.

### 2026-11-23 · docs — Règles 2 et 8 de `CLAUDE.md`, suites d'AN1-3
`CLAUDE.md` : la règle 2 dit les vérifications tenues depuis OG-1b (ruff, mypy et la
suite ciblée du brief avant chaque commit, un `just check` complet avant la relecture
et avant le dernier commit de chaque série de correctifs, une tête verte) ; la règle 8
nomme les jalons `OG` (l'origine glissante, du moteur) et les PR et branches `docs` ;
la phrase « si un diff dépasse ~300 lignes » cède la place à la
taille du brief. `BACKLOG.md` : quatre lignes laissées par la #55. Vérifié depuis la
fusion d'AN1-3, hors du dépôt : sur les exports Garmin réels, `ingest` puis `tables`
écrivent `interim/` et `processed/` à l'octet comme avant la PR (`7bbeddb` ; la #54 ne
touche ni l'ingestion ni les tables), sans `sources.json` ; le paragraphe d'AN1-3 ne
disait que le monde synthétique.
Conclusion : les règles disent ce qui se fait. Rangé dans `CLAUDE.md`, `BACKLOG.md`,
branche `docs/regles-an1-3`.

### 2026-11-21 · AN1-3, l'ingestion d'une archive Strava
Une seconde source d'exports, écrite par le moteur avec l'accord de la piste : l'archive
que Strava envoie, rangée telle quelle sous `raw/strava/<export>/` avec son
`acquisition.json` (clé `timezone` facultative). `ingest/strava.py` lit le zip sans le
décompresser, n'y ouvre qu'`activities.csv` et les fichiers qu'il nomme, vérifie
l'en-tête en entier, lit les dates sans la locale. La fusion dans `ingest_export` :
existence par source, appariement un pour un avec Garmin (empreinte du FIT, identité et
départ, départ seul pour une montre Garmin), Garmin d'abord, retrait d'un FIT d'une
montre Garmin absent de Garmin, sinon une entrée `strava-<id>`. Le lecteur FIT gagne
une lecture tolérante bornée, pour les seuls FIT Strava (`0011`, `0013`, précision
30). Pas de numéro de format neuf : `sources.json` (écrit seulement avec Strava) et
`NOT_A_GZIP_FIT` (`0013`, précisions 24 à 30). Garmin seul s'écrit à l'octet comme sur
`7bbeddb`, sur un monde synthétique (empreintes relevées dans un arbre détaché) ; Strava
seul passe `ingest`, `tables`, `q1` et la page récupération. Les contre-épreuves du
brief jouées, une à une.
Conclusion : Strava entre sans rien changer pour Garmin seul. Rangé dans
`src/mountain_perf/ingest/{strava,export,fit}.py`, `schemas/interim.py`,
`docs/commandes/ingest.md`, branche `an1/strava`.

### 2026-11-20 · AN3-5 — La page de Q2
La page « Q2 » de l'interface (`ui/q2.py`, une ligne de `PAGES` après « Q1 ») montre le
dernier résultat de `mperf q2` sans rien recalculer : l'en-tête (date, période des
montées, avertissement si le résultat ne vient pas des tables actuelles), la lecture
principale (la phrase de `P`, le message de la puissance, les régressions directe et
inverse avec leurs intervalles, les bornes d'exclusion), les mises en garde (lues dans
la puissance que le résultat nomme, sauf la dépendance à la covariance estimée, lue
dans l'essai principal), la figure écrite, le tableau des 23 autres essais, et, repliés,
le flux et l'autocorrélation. Sans verdict ; les nombres sont mis en forme seulement
(une décimale, signe explicite, virgule décimale). La relecture vit dans
`analyse/q2/results.py` : `stored_estimations` et `latest_estimation` (la règle de Q1,
seuls les dossiers au nom de `RESULT_NAME`, un dossier sans `essais.csv` illisible),
`read_estimation` (essais typés, flux sommé sur les mois, puissance nommée vérifiée à
son empreinte, toute erreur rendue `Q2ResultsError`). Sur la page récupération, la SpO2
de la nuit marque chaque nuit sans valeur d'un trait gris sur toute la hauteur et en
donne le compte dans son titre ; `tests/fixtures/recovery_charts.json` change pour son
seul graphique SpO2 de la clé `toute`, modifié par un script hors du dépôt qui applique
la règle du brief. Les profils de démo n'ont pas de résultat de Q2 : la page y dit
comment en faire un. Les tests : R1 à R16, U1 à U17, S1 à S5, toutes les valeurs
inventées ; les contre-épreuves F1 à F27, chacune seule en worktree détaché, sans
bytecode, sur ses seuls tests nommés : toutes tuées. Vérifications allégées, décision
de rdw et écart à la règle 2 : avant les commits 1 à 3, ruff, mypy et les seuls
fichiers de tests touchés ou qui importent les modules changés ; le `just check`
complet une fois, avant le commit 4, vert : N = 12 319 (12 314 réussis, 5
sautés), 46 min. Rangé : `src/mountain_perf/analyse/q2/results.py`,
`src/mountain_perf/ui/` (`q2.py`, `app.py`, `recuperation.py`), leurs tests, les textes
de l'annexe D (README, `CLAUDE.md`, `ROADMAP`, `docs/commandes/`, `0016`, `0023`).
Après la relecture (une C) et un balayage mutmut : `csv.Error` rendu `Q2ResultsError` ;
la garde du nom de puissance testée et dite ; l'ordre de la page, le tableau des
essais, les mises en garde et les messages de la relecture tenus par des tests de plus.
Puis la relecture bornée de ces correctifs : l'aide d'ordre de la page et U10 bis
renforcés, et la phrase des mises en garde de cette entrée corrigée.

### 2026-11-20 · AN3-4, la borne haute infinie de la fraction par an
Le défaut : `just q2 puissance` s'arrêtait sur `OverflowError` (`math.expm1` dans
`fraction_per_year`) : un tirage du bootstrap de `b_inv` vaut `−d*/k*`, un `k*` proche
de 0 le rend énorme, les plus petits seuils de la grille prennent des percentiles
proches du tirage extrême, et `expm1(365,25 · b)` déborde au-delà d'environ 1,943 log par
jour ; `estimate_draw` ne rattrapait pas l'exception, le pool tombait. Le chemin du réel
(`q2/trials.py`) avait la même exposition. La décision de la conception, acceptée par
rdw : `exp(365,25 · b) − 1` vaut +∞ à la limite ; une borne haute qui déborde est une
borne haute infinie, ni une erreur ni un tirage en échec (le compter raté retirerait des
comptes les tirages qui se lisent « non tranché »). Le code : `fraction_per_year` rend
`math.inf` au débordement (une pente `nan` ou infinie reste refusée) ; un type à part,
`FractionInterval` (`inference/base.py`), pour l'échelle de la fraction par an : borne
haute, ou les deux, à +∞ admises, `nan`, borne basse −∞ et `low > high` refusés ;
`Interval` ne change pas. `fraction_interval` et `fraction_per_year_interval` le
rendent ; les lectures (`readings.py`, `bounded_reading`) l'acceptent sans changer de
règle. « Établi » à borne haute infinie : « la tendance est d'au moins … %/an … ».
Sorties : `essais.csv` écrit `inf`, `essais.jsonl` `null` (règle inchangée),
`provenance.json` `null` (`json_text` écrit `null` pour tout flottant non fini, au lieu
de `Infinity` ; ce sont les fractions des bornes, § 9.6), `puissance.csv` `inf` pour un
biais infini. Les tests : `fraction_per_year` à 2,0, 1,9 et −5 ; l'intervalle de
fraction ; la puissance, cas A (« non tranché », sens 0, estimation finie) et cas B
(« établi », sens +1) sous un espion du bootstrap ; la phrase « d'au moins » écrite en
dur ; le chemin du réel de bout en bout (`inf`, `null`, aucun `Infinity` relu par un
décodeur strict) ; et un test de plus, `null` dans `provenance.json` pour une borne
+∞. Sept tests neufs, environ 11 s. Les contre-épreuves B1 à B7 (B4 en deux), chacune
seule en worktree détaché, sans bytecode, sur le seul fichier nommé : toutes rouges par
l'assertion du test neuf visé (B2 jouée avec le débordement de `main` rattrapé dans
`estimate_draw` : seule, sans débordement, elle n'aurait rien à rattraper).
`just check` complet, vert : N = 11 741 (11 712 réussis, 29 sautés), 40 min. Rangé : `src/mountain_perf/analyse/inference/`
(`base.py`, `linear.py`, `readings.py`), `src/mountain_perf/analyse/q2/` (`model.py`,
`trials.py`, `results.py`), les tests de ces modules.

### 2026-11-17 · AN3-3b — Le code de Q2 : données, modèle, puissance, essais
Le paquet `analyse/q2/` (`0023`), Python pur, sans numpy : les données (journées,
appareil principal, exclusions au premier motif, normale de repos de Q2, `e_s`, `r`),
les groupes de parcours, le budget et ses cinq retraits, les deux étages (étage 1 centré
par journée, étage 2 en GLS à covariance REML), la régression inverse et la lecture
bornée, `κ`, la simulation de puissance (bootstrap de `b_inv` à `V` fixée, Q-45), les 24
essais (Holm, sensibilités vérifiées, bornes, autocorrélation), la figure, les deux
dossiers de résultats et le journal chaîné `essais.jsonl`. `whiten` et `student_pvalue`
dans `analyse/inference/linear.py` ; `q2_figure_html` dans `analyse/plot.py` ; la table
`[periodes]` d'`athlete.toml` (`read_periods`). `mperf q2 puissance` et `mperf q2` (refusée
sans résultat de puissance des mêmes tables), un fil BLAS posé avant tout import ; la
recette `q2`, refusée par le hook. Cinq commits (données ; modèle et inférence ;
puissance, flux et commande de puissance ; essais, journal, figure et estimation ;
textes de l'annexe D). Tests des cas C1 à C24 ; 166 tests neufs dans les fichiers de Q2,
3 min 13 s (13 s de plus que la borne de trois minutes accordée). Les 46 contre-épreuves
du § 13.3, toutes rouges, jouées en worktrees détachés ; contre C20, les n° 24 (graine),
25 et 43 rougissent seules ; « variables BLAS posées seulement pour N > 1 » ne rougit pas
C20 (son processus neuf pose les variables avant numpy) mais rougit le test des valeurs
à `--processus 1`. Écarts au brief, acceptés par la conception : C20 en deux exécutions
neuves (processus, ordre des lignes et `PYTHONHASHSEED` changés ensemble) ; les grilles
de puissance réduites par les seuls tests de bout en bout ; les champs de `TrialRow` aux
noms français des colonnes. Vérifications allégées, décision de rdw, écart à la règle 2 :
lint, types et suite ciblée avant les commits 1 à 4 ; un `just check` complet, tous les
extras, avant le commit 5 (N = 12 112 tests réussis ou sautés ; un délai de Hypothesis
sous charge, rejoué seul, vert) ; l'étape sans extra de la CI, verte. Aucun chiffre tiré
des données : rien n'a été lancé sur le réel. Rangé : `src/mountain_perf/analyse/q2/`,
`tests/test_analyse_q2_*.py`, `tests/test_cli_q2.py`, `tests/fixtures/q2_world.py`,
`tests/fixtures/q2_run.py`. Après la fusion, chez rdw : `just process`, puis
`just q2 puissance --processus <N>` ; l'estimation après le plan v2.

**Correctifs (2026-11-19)**, décidés par la conception après la relecture C et un
balayage par mutations. Le défaut : aux bornes, une journée exclue à l'étape 5 recevait
la moyenne de sa période pour ses indicatrices de parcours dès que son groupe était
« autre » ; elle garde désormais le groupe que `route_groups` lui rend (0 partout pour
« autre » ou un groupe sans colonne, 1 dans sa colonne), et seule une journée sans
groupe prend la moyenne de sa période. Les tests : les bornes de bout en bout (un espion
sur leur GLS) ; un monde riche, `rich_world` (45 journées de trois montées, aucun
retrait aux seuils par défaut, l'étape 5 qui exclut deux journées, l'inverse bien
identifiée) ; les défauts des paramètres, les exclusions, la première sortie après
minuit, les colonnes après chaque retrait, les égalités aux bornes, l'estimation simulée
contre l'estimateur du réel, la liaison des tirages, les comptes de la puissance, les
sensibilités, les lignes non estimées, la provenance, la figure, la commande. 83 tests
neufs, 31 s de plus sur les fichiers touchés. Retouches : `plot.py` importe la figure de
Q2 sous `TYPE_CHECKING`, deux docstrings, `folder_name` retirée. Les 52 contre-épreuves
(P2a à P5o, les « puis » jouées séparément), en worktrees détachés : 51 rougissent par
leur assertion ; P5a-1 (la lecture bornée de l'estimation simulée sans l'intervalle
inverse) survit : aux seuils du test, la lecture sur le seul direct est la même. Un test
retiré, rouge sur le code : une puissance à δ d'exactement 0,5 donne `non_tranche_attendu`
faux (comparaison stricte), le correctif l'attend vrai ; à trancher par la conception.
`just check` complet, tous les extras : N = 12 195 (12 190 réussis, 5 sautés).

**Correctifs, lot 2 (2026-11-20)**, décidés par la conception après la vérification du
lot 1, une relecture bornée et un second balayage par mutations ; des tests seuls,
`src/` inchangé. Point 1 : « non tranché attendu » se lit au sens strict (le test retiré
au lot 1 remis : à δ, 2 « établi » sur 4 donnent faux, 1 sur 4 vrai). Point 2 :
l'estimation simulée lit l'intervalle inverse (le bootstrap de `b_inv` remplacé par des
tirages de part et d'autre de 0, l'intervalle direct seul suffirait à « établi »).
Point 3 : aux bornes, la journée de `rich_world(2)` exclue à l'étape 5 dans le groupe de
référence, sans colonne, vaut 0 dans chaque colonne de parcours ; `d_s = s²_ε / n_s`,
`n_s` compté avec les montées exclues ; un D+ avant et un D− avant absents prennent la
moyenne de leur période (posés à la main dans les données : une table valide ne laisse
manquer ni eux, ni la pente, ni l'heure ; le log du gain ne manque qu'à un gain nul, que
le régime par le gain exclut des longues et du ski et que l'étape 2 retire des côtes :
seules l'altitude et la FC peuvent manquer) ; la `h̄` absente sous la FC linéaire ; les
covariables d'une journée exclue à l'étape 5 prises sur toutes ses montées de M-P, dont
une hors de la réserve de M-S. Point 4 : les prémisses de `rich_run`, vérifiées par un
test. Point 5 : la ligne de régime du résumé de la puissance, écrite en dur, sur un
résultat posé à la main. Point 6 : la première sortie après minuit, aussi à +09:00.
8 tests neufs (cas paramétrés comptés), environ 3 s de plus sur les fichiers touchés.
Les 12 contre-épreuves (P6a à P6j, les « puis » à part), en worktrees détachés :
toutes rougissent par leur assertion ; P6h rougit aussi deux tests qui lisent
`rich_run`, P6i les deux tests du lot 1 qui lisent la ligne du résumé ; P6j, jouée au
fuseau de la machine (Europe/Paris), rougit le seul cas à +09:00. Correction du lot 1 :
il avait 53 contre-épreuves (chaque « puis » à part), 52 rouges et P5a-1 verte, et non 52
et 51. `just check` complet, tous les extras : N = 12 203 (12 198 réussis, 5 sautés).

### 2026-11-15 · M5-3 — Profils de démo

- Cinq personnages inventés (`mountain_perf/demo/`, `0022`) : un export Garmin, des GPX et des
  jours synthétiques, puis la chaîne réelle (`ingest`, `tables`, `q1`, `curve`) ; `mperf demo`,
  `just demo` (refusée par le hook), port 8511 + rang.
- Tests : une version réduite de chaque personnage passe la chaîne et les pages ; gardes ;
  déterminisme.
- Conclusion : l'interface s'essaie sans données ; les nombres de la démo ne mesurent rien.

### 2026-11-15 · OG-3 — L'origine glissante : les trois exécutions réelles
Les trois exécutions réelles du backtest glissant, côte à côte, comme le demande le « Fini
quand » d'OG (ROADMAP). Une seule commande, `just backtest-rolling 28,56,all
--covered-threshold 0.1 --coverage-tolerance 5` (rdw, sous Windows, sur `main` =
`6ce15a9`, arbre propre), sur le manifeste réel élargi (30 sorties, chacune avec ses
`activity_refs`) : 28 jours, DÉCLARATION 15 et RÉSULTAT
16, rapport `rapports/backtest-0016.txt` ; 56 jours, DÉCLARATION 17 et RÉSULTAT 18,
`rapports/backtest-0018.txt` ; tout le passé, DÉCLARATION 19 et RÉSULTAT 20,
`rapports/backtest-0020.txt` ; la comparaison des fenêtres, `rapports/comparaison-0020.txt`
(pas un événement du registre) ; sceau (empreinte de la dernière ligne)
`ca182513d7bf94de7371845adc93b99e0d2af7a04334391030da3c545d6b38a0`. `s` (10 %) et la
tolérance (5 s) ont été fixés par rdw avant l'exécution, sur un compte des performances
couvertes qui ne lit aucun score. Relecture de la conception, en lecture seule :
`verify_registry` accepte les vingt événements ; les trois DÉCLARATIONS portent le même
commit, le même manifeste et le même index d'`interim/` ; leurs courbes et leurs parts hors
support sont celles de la même préparation refaite sous Linux sur le même `main` (mêmes
statuts ; parts égales à 3,5e−8 près, sans effet sur aucun ensemble : une ligne de
`BACKLOG.md`).
Ensembles : 28 performances ; 24 ont une courbe sous les trois fenêtres (les quatre plus
anciennes, « historique à pied : 0 » au rapport) ; 19 sont couvertes sous les trois
(part hors support au plus `s`), dont 18 lues en usage ; au-delà du repère de 50 % : 3 sous
28 jours, 2 sous 56 jours, aucune sous tout le passé. Aucune performance n'est en
confirmation : tout ce qui suit est exploratoire.
`|L|` et `L` de v0 brut, usage, écoulé, sur les mêmes performances (moyenne à poids égal par
performance, effectif ; commun : courbe sous les trois fenêtres), les performances neuves du
manifeste élargi à part — la synthèse par sortie reste dans les rapports, hors du dépôt
(règle 1 de `CLAUDE.md`) :
```text
                              28 jours       56 jours       tout le passé
couvertes        |L|          0.0852 (18)    0.0785 (18)    0.0909 (18)
                 L            +0.0266        +0.0133        −0.0469
  anciennes      |L|          0.0973 (9)     0.0849 (9)     0.1010 (9)
  neuves         |L|          0.0730 (9)     0.0722 (9)     0.0809 (9)
commun           |L|          0.0817 (23)    0.0754 (23)    0.0947 (23)
                 L            +0.0348        +0.0013        −0.0603
  anciennes      |L|          0.0892 (11)    0.0707 (11)    0.0981 (11)
  neuves         |L|          0.0749 (12)    0.0797 (12)    0.0917 (12)
```
Différences appariées de `|L|` sur les couvertes (IC95 de Student, trois paires, sans
correction de multiplicité) : 56 − 28 jours −0,0066 [−0,0179 ; +0,0047] ; tout le passé −
28 jours +0,0058 [−0,0272 ; +0,0388] ; tout le passé − 56 jours +0,0124 [−0,0167 ;
+0,0415]. Les trois intervalles contiennent 0, de même sur le commun ; le rapport conclut :
« Les fenêtres ne se départagent pas sur les couvertes. » L'écart détectable à 80 % est de
0,018 (n 18 ; écart-type des différences 0,0253, mesuré chez rdw avant cette exécution,
56 − 28 jours, n 11) ; le banc multi-athlète mesure, à support égal,
des écarts de 0,013 au plus : cette exécution ne pouvait pas les voir. Sur les cibles, 7
intervalles sur 27 excluent 0 (environ 1,4 attendu au hasard) : tout le passé se trompe
moins en descente (`|E_R|` : −0,037 contre 28 jours, −0,036 contre 56 jours) et plus en
montée contre 56 jours (+0,027) ; son `q_usage` est plus bas, sur trois performances
seulement. Le biais change de signe avec la fenêtre : un peu trop lent sous 28 et 56 jours,
trop rapide sous tout le passé, qui mêle des périodes d'entraînement différentes
(hypothèse, non mesurée ; celle du rapport, E15, porte sur le calage (a)).
Le contrôle réel des pages d'OG-UI (rdw, `just ui` et `just project … --at`) : la première
ouverture prend 20 à 22 s, une date ou une fenêtre neuve de 2 à 20 s (plus long, sur
trois essais, quand la fenêtre compte plus de sorties), une déjà vue est instantanée (P7) ; la
sortie de `just project --at` est complète. Le refus d'une courbe trop pauvre autour du plat
écrit sa durée brute : une ligne de `BACKLOG.md`.
Conclusion : OG est fini (« Fini quand » de la ROADMAP) : les trois fenêtres sont publiées
côte à côte, sur les mêmes performances, sans qu'aucune soit choisie après coup, et les
pages donnent la courbe à l'origine d'une date. 56 jours reste le défaut d'usage, un choix
de rdw et non un résultat de ce backtest. Le registre, les rapports et le manifeste restent
sous `MPA_DATA_DIR`.

### 2026-11-13 · AN3-3a — Les positions des montées et la demi-heure de FC la plus basse
Deux données de `processed/` pour Q2. `montees` gagne, à la fin, la latitude et la
longitude de chaque montée à ses deux bornes (`start_latitude_deg`, `start_longitude_deg`,
`end_latitude_deg`, `end_longitude_deg`) : la vue positions et altitude interpolée en temps
aux bornes, par les mêmes appels que `net_displacement_m`, jamais absentes, dans leurs
plages. `jours` gagne, à la fin, `lowest_heart_rate_window_midpoint` : le milieu de la
fenêtre de FC la plus basse du jour, reconstruite depuis la série de FC du document du
jour par `lowest_heart_rate_window` (`analyse/days.py`, la règle de M10), au décalage de
`window_start`, sur tout jour qui a une fenêtre ; deux paramètres déclarés neufs,
`days.lowest_heart_rate_window_s` et `days.lowest_heart_rate_min_point_fraction`. Les
tables d'avant ne se relisent plus : `just process` après la fusion. Tests T1 à T16 (cas à
la main, une propriété, le contrat, la relecture) ; les 22 contre-épreuves du brief,
toutes tuées. Vérifications allégées, décision de rdw, écart à la règle 2 : pas de
`just check` avant les commits 1 et 2, mais lint, types et la suite ciblée avec l'extra
`analyse` ; un `just check` complet, avec tous les extras, une fois avant le dernier
commit (11 470 tests réussis ou sautés). Textes : l'annexe D de la conception (`0014`,
`0019`, `CLAUDE.md`, README, `ROADMAP`, `process.md`, `CHARTE`). Rangé :
`src/mountain_perf/analyse/days.py`, `src/mountain_perf/analyse/tables.py`,
`src/mountain_perf/schemas/processed.py`, `tests/test_analyse_days_lowest_window.py`.
La relecture (une C) n'a trouvé aucun défaut du code ; deux tests ajoutés (une durée
impaire, une fenêtre à un décalage que Paris n'a jamais) ; `main` fusionnée (OG-UI).

### 2026-11-13 · OG-UI — L'origine glissante : les pages à l'origine
Les pages projection et sortie prennent leur courbe à l'origine (par défaut), sur une plage de
dates, ou dans un fichier de `reference/` ; `mperf project course.gpx --at D` rend la même
courbe en commande. 7 commits. La règle garde le cache des intervalles, écrit une fois
(`estimation/origin.py`), et l'empreinte de son index. Les sources de courbe dans `runs.py` (la
courbe à l'origine, la plage — celle de `mperf curve --from --to`, mise en commun —, la courbe en
mémoire), les lignes de l'origine et les avertissements dans `reports.py`. La commande, sa recette
et le hook. Les contrôles de la source, le corpus gardé par le processus, les deux pages, la page
« La fenêtre ». Aucune courbe n'est écrite par les pages. Les pages des commandes et le README
disent les pages et la commande.
Le rapport du mode glissant : l'issue probable compte les performances des paires ; la ligne de
calage, D3, D6 et le tableau des performances disent « sans courbe » ; le registre refuse un
instant hors du domaine des dates. 152 tests neufs ; les contre-épreuves et leur table sont dans la
description de la PR. Les relectures ont ajouté 18 de ces tests (R1 à R12, deux commits) ; leurs
contre-épreuves sont dans un commentaire de la PR. Branche `ogui/pages-a-l-origine`.

### 2026-11-13 · AN3-1 — L'inférence de la piste
Le paquet `analyse/inference/` (`0021`), seul importeur de numpy et de scipy dans `src/`,
générique (des tableaux et des fonctions, rien sur les montées ni les journées) : MCO et
GLS, REML d'une covariance à trois composantes (profil sur 12 valeurs de `φ`, puis un
affinement), Student, Holm et Bonferroni, les trois lectures de la charte,
l'autocorrélation des résidus par classe d'écart, CR2 et le bootstrap sauvage par
grappes, les bootstraps paramétrique et sauvage des résidus, la bande max-t, Huber, la
spline cubique naturelle, la simulation de puissance et le seuil calibré. L'extra
`analyse` gagne numpy 2.5.4 et scipy 1.18.1 ; le groupe `analyse-dev` s'ouvre avec
scipy-stubs 1.18.1.1 (et optype, numpy-typing-compat) ; `uv.lock` ne gagne que ces
paquets ; la CI installe le groupe à son étape 2 ; `scipy` entre dans
`FORBIDDEN_LIBRARIES` du moteur. Tests T1 à T41 sur des cas calculés à la main, des
propriétés et des simulations de couverture ; les 61 contre-épreuves du brief, toutes
tuées. Vérifications allégées, décisions de rdw et de la conception, écart à la règle 2 :
pas de `just check` avant chaque commit, mais lint, types aux deux étapes et tests
ciblés ; pas de passe complète locale, une vérification ciblée avant le dernier commit,
la CI et la conception refont les passes complètes. Correctifs, après une relecture de
la PR et un balayage par mutation : `cr2_cov` applique le contrôle de rang commun, les
scalaires non finis sont refusés, des tests neufs tiennent les garde-fous du quantile,
une `V` non finie, un point où Cholesky échoue, l'immuabilité des sorties, les seuils de
rang et de symétrie, la formule des tirages, les drapeaux du REML à leurs bords et les
refus aux bornes ; la phrase de `0021` sur la couverture de CR2 est corrigée, cinq
lignes vont au `BACKLOG`. Rangé : `src/mountain_perf/analyse/inference/`,
`tests/test_analyse_inference_*.py`, `docs/decisions/0021-inference-de-la-piste.md`.

### 2026-11-13 · docs — Refonte du README et référence des commandes
Le README de 58 Ko devient une vitrine (≈ 10,6 Ko) : présentation, figure, Pourquoi,
interface, installation, premiers pas (un exemple de `mperf project`, rejoué), table des
commandes, état, liens, « Comment le projet est mené ». Sa référence des commandes est
déplacée telle quelle dans `docs/commandes/`, une page par commande (`profile`,
`project`, `match`, `backtest` avec `just backtest-rolling`, `curve`, `ingest`,
`process`, `q1`, `ui`) et un `README.md` « avant de commencer » ; seules quinze lignes
du README de départ ne se retrouvent pas à l'identique (dix retouches de renvois et la
section « État et plan », réécrite), ce que prouve le contrôle du déplacement, rejoué
avant les commits 1 et 3. Neufs : `CONTRIBUTING.md` (vérifier, la version de Python, les
tests qui lisent la documentation, le hook) et l'index `docs/README.md`, avec la liste
des décisions ; l'état détaillé passe en tête de la ROADMAP (« Où en est le projet »).
Les tests du README suivent leurs pages (`test_readme_examples.py` lit le README et
`profile.md`, `project.md`, `match.md`, avec un test de garde : aucun exemple
`uv run mperf` ailleurs ; `test_readme_backtest.py` et `test_readme_sensitivity.py`
lisent `backtest.md`) ; `test_docs_links.py` (neuf) vérifie que chaque lien relatif de
la documentation mène quelque part (137 liens). `CLAUDE.md` nomme les nouvelles pages
dans la règle « décrivent `main` » et dans « Structure » ; la ligne (M9) « Méthode » du
`BACKLOG` est cochée. Vérifications allégées, décision de rdw, écart à la règle 2 : un
seul `just check` complet, avant le dernier commit. Rangé : `README.md`,
`CONTRIBUTING.md`, `docs/README.md`, `docs/commandes/`, `tests/test_docs_links.py`.

### 2026-11-12 · AN3-1a — La FC décalée des montées
Premier sous-jalon d'AN3 (Q2, l'efficience en montée). L'outil de FC du moteur devient
commun : `HeartRateSeries.integral` rend l'intégrale exacte de la FC interpolée et la
durée couverte d'une fenêtre rognée à la série, par les opérations de `mean`, dans le
même ordre (`0017`, note d'AN3-1a sous P5.1) ; `mean`, `heart_rate_series` et
`activity_intervals` ne changent pas. `analyse/heart_rate.py` (neuf, Python pur) en tire
la FC d'une montée sur un support : les intervalles M (θc) de la montée, chacun décalé
de `HR_LAG_S` = 60 s ; leur seconde moitié, coupée exactement ; la fenêtre écoulée. La
moyenne divise l'intégrale sommée par la durée couverte sommée ; la couverture est
bornée à 1, et la moyenne n'a de valeur que si la couverture ne vaut pas 0. `montees`
gagne huit colonnes à la fin (quatre FC et leurs couvertures), sans seuil de couverture
(`0014`, précisions d'AN3-1a) ; un `montees.parquet` plus ancien, avec une montée, ne se
relit pas. Les trois colonnes de FC d'AN1-2 restent. README, ROADMAP, `CLAUDE.md`
suivent (annexe D) ; trois lignes au `BACKLOG` (la dérive cardiaque ; une FC infinie
ou indéfinie sur des instants sous-normaux ; le docstring du module `intervals.py`).
Contre-épreuves : seize fautes jouées, toutes tuées (worktrees parallèles sur le `.venv`
du dépôt). Vérifications allégées, décision de rdw, écart à la règle 2 : avant chacun
des commits 1 à 3, `ruff`, `mypy` et la suite ciblée du brief (§ 11) ; avant le commit
4, une passe complète avec tous les extras, verte. Après la relecture et un balayage
mutmut de la conception, des tests de plus (`moving_pieces` seule, les deux FC
décalées distinguées, un témoin fixe pour l'intégrale, une fenêtre au bout de la
série, le gel de `ClimbHeartRate`) et `second_half` qui ne rend plus de morceau nul ;
`main` (OG-2) reçu par une fusion ; sans passe locale, décision de rdw : N = 11321
tests (collectés ; passe complète par la CI).
Branche `an3/fc-decalee`.

---

### 2026-11-12 · OG-2 — L'origine glissante : le backtest glissant
`mperf backtest --rolling` juge chaque performance `j` avec `κ_j`, la courbe que la règle
à l'origine (`0020`) rend à son origine sur une fenêtre déclarée (`0010`, précision OG-2).
Douze commits, puis cinq de correctifs. La décision de F et la borne basse écrites une fois
(`estimation/decision.py`), que la règle, le corpus et l'accord appellent. La part hors
support sur la portion déclarée (`model/engine.py`). Les `activity_refs` du manifeste et
leurs trois contrôles (`backtest/correspondence.py`). Le document de règle, la courbe
figée et la courbe absente. La DÉCLARATION et le RÉSULTAT au format 6, les formats 1 à 5
relus et réécrits à l'octet. L'accord du format 6, sans réestimer aucune courbe. La
commande, en un processus, avec un corpus et un cache des intervalles
(`backtest/rolling.py`). Le calage (a), le réservoir (a), D7.4 et `q_usage` avec `κ_j`,
le statut « sans courbe ». Le rapport D15 de chaque fenêtre et le rapport de comparaison
(IC95 de Student, `backtest/student_t.py`). Les documents, la recette
`just backtest-rolling` et le hook. Le mode glissant existe ; aucune exécution réelle
encore : elles sont à rdw, puis OG-3. 205 tests neufs (`tests/test_og2_*.py`, cinq cas
du hook) ; les contre-épreuves et leur table sont dans la description de la PR. Branche
`og2/backtest-glissant`.
Relectures : le brief et le plan de Code, avant le code ; la PR, par deux relectures
profondes (une par bloc), un balayage `mutmut` de sa portée et le tri de ses survivants.
Correctifs : la condition 7 lit les termes du comparateur seul (le contrat des termes
refuse un autre modèle) et, sur un jour à plusieurs sorties, chaque scénario présent sur
l'une d'elles, chaque calage contre ses termes ; la commande glissante annonce chaque
RÉSULTAT et écrit son rapport avant la fenêtre suivante (un ÉCHEC au `W` k garde les
rapports des précédents), et le rapport D15 glissant porte les lignes du registre et du
rapport ; l'accord refuse un instant sans fuseau, un document de courbe mal formé et une
DÉCLARATION glissante sans v0 brut, chacun par une `RegistryError` ; puis les tests des
garanties que la suite ne tenait pas. Le cas B2 du § 6.8 (« à 10⁻¹⁵ près ») est tenu à
10⁻¹⁴ : l'écart mesuré vaut 1,5·10⁻¹⁵ sur une valeur proche de 0,035, du bruit d'arrondi
(accordé par la conception).

---

### 2026-11-11 · AN2-3 — Les pages « récupération » et « Q1 »
`just ui` montre deux pages de plus, celles de la piste analyse. « Récupération » lit la
table `jours` sans rien calculer (`0019`, section AN2-3) : les six mesures, chacune
contre sa normale et sa plage, leurs marques selon l'admission (plein, creux, trait en
pied), les valeurs écartées hors de l'échelle posées au bord, les ruptures, les jours
incertains, la normale à cheval en pointillé ; le journal en rubans ; l'activité du jour
(durées par famille, charge selon Garmin, absente ou minorée) ; à part, la HRV selon
Garmin. Par défaut les 8 dernières semaines, au choix toute la table. La vue est en
Python pur (`analyse/recovery.py`) ; la page n'écrit que les spécifications Vega-Lite,
un graphique par panneau. Les tables restent en mémoire tant que leur provenance, lue
dans les métadonnées Parquet (`tables_key`), ne change pas. « Q1 » montre la dernière
figure écrite par `just q1` et avertit si elle ne vient pas des tables actuelles
(`0015`, section AN2-3 ; la relecture des résultats dans `analyse/results.py`). Les
pages de la piste importent `analyse` dans leurs fonctions seulement, et les clôtures
d'`ui/` les listent (`0016`, section AN2-3) ; `just ui` demande l'extra `analyse`. Le
README, `CLAUDE.md`, la charte (§ 13 : la relecture bornée si les correctifs changent
`src/`), la ROADMAP (AN2 finie) suivent ; deux lignes neuves au `BACKLOG`.
`just check` avec tous les extras : 10950 tests ; branche `an2/pages`.
Relectures : le brief et le plan de Code, avant le code ; la PR, par une relecture
profonde, un balayage `mutmut` de sa portée et le tri de ses survivants. Correctifs :
deux lots de tests (la vue et les graphiques en formes écrites, les règles qu'aucun test
ne tenait) et ces lignes, sans changement de `src/`.

---

### 2026-11-11 · OG-1b — L'origine glissante : les coutures de la règle
Trois coutures publiques, pour qu'OG-UI et OG-2 appellent la règle d'OG-1 sans la recoder
(`0020`, précision OG-1b). Le fournisseur des intervalles : `estimate_at_origin(…,
intervals_of=None)` appelle, une fois par candidate et avec les paramètres de la règle, la
fonction qu'on lui donne, ou `activity_intervals` ; un cache s'y posera. Le compagnon en
fonctions pures : `origin_companion` rend la provenance et le document d'estimation d'une
courbe à l'origine, `curve_provenance` la provenance des deux modes de la commande,
`curve_documents` les octets du CSV et du compagnon, que `write_curve` écrit. La lecture
depuis les octets : `read_curve_documents`, que `read_curve` appelle, l'instant de
l'estimation venant du compagnon ou de l'appelant, jamais des deux. Aucun comportement ne
change, à une exception près : une erreur d'ouverture du compagnon autre que son absence
remonte désormais avant une erreur du CSV. 34 tests neufs, dans
`tests/test_og1b_coutures.py` ; les contre-épreuves et leur table sont dans la description
de la PR. Le code dans `src/mountain_perf/estimation/origin.py`, `estimation/curve.py`,
`model/curve_io.py`, `cli.py` ; la décision dans `docs/decisions/0020` (précision OG-1b).

---

### 2026-11-10 · OG-1 — L'origine glissante : la règle à l'origine
PR #41. La règle d'estimation à l'origine (`0020`, `estimation/origin.py`) : la courbe à
l'origine ne lit que ce qui a fini avant l'origine, 00:00 à Paris de D − 7 ; une activité
entre en entier ou pas du tout, sa fin sûre étant la plus tardive de celle de l'index et de
celle de la montre, et la fenêtre (56 jours par défaut, ou tout le passé) se lit sur la fin
de l'index. Une seule fonction, `estimate_at_origin`, sans horloge ni fichier ; la commande
`mperf curve --at D [--window JOURS|all]` charge le corpus de l'athlète et l'atteste par
les empreintes des octets lus. L'estimation calcule ses diagnostics au seuil qu'on lui donne
(`--min-support-min`) et l'écrit au compagnon ; les lecteurs d'une courbe gardent le leur.
Le sort de chaque activité, l'absence de tranche sans exception (`NoCurve`), trois issues
(absence, courbe non projetable, courbe projetable). Aucune sortie existante ne change au
seuil de 10 min. Ce qui n'est pas fait : le backtest glissant (OG-2), les pages à l'origine
et `mperf project --at` (OG-UI) ; la vérification sur les données réelles reste à faire,
par rdw. 167 tests neufs en quatre fichiers ; les contre-épreuves et leur table sont dans la
description de la PR. Le code dans `src/mountain_perf/estimation/origin.py`, `runs.py`,
`cli.py` ; la décision dans `docs/decisions/0020`.

---

### 2026-11-09 · AN2-2 — La table `jours` et les normales
`mperf tables` écrit une quatrième table, `processed/jours.parquet` (`0019`), avec les
trois autres, dont les lignes ne changent pas : une ligne par jour du calendrier, du
premier au dernier document d'`interim/days/`, un jour sans document compris
(`absent`) ; la nuit rattachée au jour du réveil, les siestes, les valeurs du jour selon Garmin,
Training Readiness du réveil, Training Status à sa date propre, le journal et
l'activité du jour (la charge selon Garmin, sommée, et les temps écoulés par famille).
Les états, les drapeaux et les statuts viennent des vues des jours, appelées sur une
tranche bornée des documents (le coût devient linéaire, `day_views.py` ne change pas)
avec des seuils déclarés (`days.*`). Pour six mesures, l'admission de la valeur du jour
et son motif, puis la normale des jours qui précèdent, sa plage, sa dispersion, ses
segments, et les avertissements d'une rupture de rang ou de version : la normale
continue à travers une rupture et la marque (un écart à la rupture d'office de la
charte), et une nuit courte entre dans la normale du sommeil mesuré, exclue des autres ;
paramètres déclarés (`normal.*`). Le lecteur
de `journal.csv` (`analyse/journal.py`), au format qu'Excel en français enregistre ; un
fichier malformé arrête `mperf tables`, sans qu'aucun message recopie une valeur du
fichier. La provenance des tables gagne les empreintes d'`interim/days/` et du journal,
le nombre de jours et l'instant d'acquisition ; `read_tables` refuse des tables d'avant
AN2-2 ; le résumé de `mperf tables` dit les jours et ce qui reste hors d'eux, les nuits
sous la couverture du Body Battery et les nuits sans point, et ses deux empreintes
d'`interim/`. `0019` (neuve) ; précisions d'AN2-2 dans `0014` ;
docstrings de contrats des jours (`NightFlag`, `DaysReport`, et ce qu'en lit `jours`),
dictionnaire régénéré ; le README, `CLAUDE.md`, la charte (§§ 2, 3 et 11), la ROADMAP
(AN2-2 faite) suivent ; deux lignes du `BACKLOG` faites, une fermée, une laissée
ouverte avec une note, cinq neuves. Après la fusion :
`just process` une fois (un `interim/` sans `days/` et des tables d'avant AN2-2 sont
refusés) ; l'empreinte des résultats de Q1 change avec la provenance des tables.
Relectures : le brief, par deux sous-agents, puis par une relecture d'artefact en
trois passes, dont une sur le plan, et par l'A du moteur ; la PR, par deux relectures
profondes et un balayage par mutation, les tests du prototype de la conception rejoués
contre elle et son code passé sur le réel, en comptes. Correctifs : des tests, pour les
lacunes qu'elles ont trouvées, deux précisions de texte (les blancs autour d'un champ
du journal, les types que Parquet écrit) et trois lignes du `BACKLOG`.
Conclusion : `just check` vert, 10 506 tests avec tous les extras. Rangé dans
`src/mountain_perf/analyse/` (`days.py`, `normals.py`, `journal.py`, `tables.py`,
`parquet.py`), `src/mountain_perf/schemas/processed.py`, `src/mountain_perf/cli.py`,
`tests/`, `docs/decisions/0019-table-jours-et-normales.md`, branche `an2/table-jours`.

---

### 2026-10-31 · AN2-1 — Les données journalières
Les onze familles journalières de tous les exports Garmin s'ingèrent dans
`interim/days/` (`0018`) : un document par jour (fenêtre et état, nuit principale et
siestes, une valeur par grandeur, séries de la journée et de la nuit, entrées de
Training Readiness, provenance de chaque objet), Training Status à part, chaque bloc
à sa date propre, et le rapport des jours. La lecture d'un fichier
(`ingest/families.py`) refuse un fichier mal formé, lit les codes par leur valeur et
contrôle les descripteurs de colonnes ; plusieurs exports (`ingest/days.py`) : l'export
de référence décidé jour par jour, les emprunts sous accord, les écarts entre exports
classés (emprunt, dégradation, révision, à part). Onze vues (`ingest/day_views.py`),
seuils en arguments ; celles qui se prennent à un instant ne rendent que ce dont
l'instant propre est au plus tard cet instant (ou strictement avant). `mperf ingest`
écrit les activités, à l'octet comme avant, puis les jours ; `INTERIM_FORMAT_VERSION` reste à 2 (`0013`, précisions
d'AN2-1). README, `CLAUDE.md`, ROADMAP, charte § 2, `PIEGES_DATA.md`, `BACKLOG.md`.
Le brief relu, avant la session, par l'A du moteur (`0013`, condition (c)) et par la B
de la piste. La PR relue par deux relectures profondes et un balayage par mutation,
puis corrigée : cinq lectures tranchées (une nuit aux deux bornes nulles, un point de
Body Battery sans version, le sommeil mesuré d'un appareil qui ne dit pas s'il détecte
le paradoxal, une série d'une famille empruntée entière, la durée de
`body_battery_at`), deux refus de fichier de plus (une clé d'appareil trop longue, un
texte qui ne s'encode pas en UTF-8), deux docstrings de `schemas/days.py`, et les tests
qui manquaient. Conclusion : `just check` vert, 9 294 tests avec tous les extras. Rangé dans
`src/mountain_perf/schemas/days.py`, `src/mountain_perf/ingest/{families,days,day_views,interim,export}.py`,
`src/mountain_perf/cli.py`, `tests/`, `docs/decisions/0018-donnees-journalieres.md`,
branche `an2/jours`.

---

### 2026-10-29 · M6b-2 — la courbe neuve contre la v0
La courbe réelle, puis la mesure que demande le « Fini quand » de M6b (ROADMAP).
`just curve` sur l'`interim/` réel (rdw, sous Windows, sur la tête des correctifs de la
PR #37, arbre propre), sur la fenêtre de la courbe v0, options par défaut (valeur (a),
sans filtre de FC) : le CSV est celui, à l'octet, de l'essai fait sur la tête relue, et
son compagnon n'en diffère que par le commit et l'heure. Puis deux `just backtest` sur le
manifeste réel (rdw, sur `main` = `abab4d28`, arbre propre), qui ne diffèrent que par la
courbe : la v0, DÉCLARATION 11 et RÉSULTAT 12, rapport `rapports/backtest-0012.txt` ; la
neuve, DÉCLARATION 13 et RÉSULTAT 14, rapport `rapports/backtest-0014.txt` ; sceau
(empreinte de la dernière ligne)
`7c24bfbb616dd3198121937e14d1e4ee18b12db9f985dfa5856c0d72b768d964`. Relecture de la
conception, en lecture seule : les dix lignes anciennes identiques à l'octet, la chaîne
intacte, les 1 510 documents anciens inchangés, 241 documents neufs (117 pour la v0, 124
pour la neuve), chacun à son empreinte. La v0 redonne au caractère près les agrégats de
l'entrée « M4c-2 — contrôle réel » du 2026-10-12. Les trois baselines (vitesse constante,
Naismith, Tobler ; `0010` D9.1) ne lisent pas la courbe : mêmes facteurs de calage, mêmes
`L`, `|L|` et `max |C_k|` d'une exécution à l'autre ; seul leur `q_usage` change, son
dénominateur étant la projection de v0 brut (`0010` D7.4). Les `F` de la référence de
répétabilité (`0010` D8), calculés sans courbe, ne changent pas non plus.
Agrégats d'usage sous l'écoulé, par jeu (moyenne à poids égal par performance, effectif ;
`|L|` commun : performances où les cinq modèles ont une valeur ; en développement, il égale
`|L|`), v0 → neuve — la synthèse par sortie reste dans les rapports, hors du dépôt (règle 1
de `CLAUDE.md`) :
```text
                          v0 brut                          v0 + effort recalé
répétabilité  L           −0.062994 (8) → +0.022572 (8)    +0.084572 (4) → +0.079191 (4)
              |L|         0.090563 (8) → 0.070397 (8)      0.110488 (4) → 0.103853 (4)
              max |C_k|   430.6 (8) → 386.2 (8)            664.9 (4) → 660.9 (4)
              q_usage     0.048133 (2) → 0.112041 (2)      0.126769 (2) → 0.122204 (2)
              |L| commun  0.066520 (4) → 0.092832 (4)      0.110488 (4) → 0.103853 (4)
développement L           −0.127489 (3) → −0.041268 (3)    −0.064495 (3) → −0.063840 (3)
              |L|         0.127489 (3) → 0.077257 (3)      0.086416 (3) → 0.081799 (3)
              max |C_k|   193.8 (3) → 276.5 (3)            191.5 (3) → 220.8 (3)
              q_usage     0.044795 (1) → 0.049004 (1)      0.020672 (1) → 0.026685 (1)
confirmation  aucune performance (0)
```
Lecture, sans valeur de validation. Le biais « trop rapide » de la v0 (`L < 0` : une
prévision plus courte que le temps observé) est nettement réduit, légèrement inversé en
répétabilité, ramené au tiers en développement : la neuve est mesurée comme le moteur
l'applique, et l'effort de v0 + effort recalé s'approche de 1. Les autres métriques ne
suivent pas toutes. Sur les quatre dernières performances de la répétabilité, les seules
qui ont un calage (`|L|` commun ; `q_usage` n'existe que sur deux d'entre elles), la neuve
fait moins bien que la v0 en v0 brut : son gain d'ensemble vient des quatre premières, où
la v0 était la plus en avance (`L` le plus négatif), et le niveau moyen de la fenêtre
qu'elle porte est trop lent pour les dernières. En développement, `max |C_k|` et `q_usage`
(une performance) se dégradent. Une fois le niveau recalé (v0 + effort recalé), le gain
est petit, et pas sur toutes les métriques. Rien de concluant : les deux courbes sont
estimées sur une fenêtre qui contient la répétabilité (scores « apprentissage », `0010`
D2.3), le développement n'a que trois performances, et `q_usage` deux performances en
répétabilité, une en développement ; une mesure hors échantillon sur chaque performance
(une courbe estimée avant son origine) demande l'origine glissante (ligne « (M6b) Origine
glissante » de `BACKLOG.md`).
Deux constats du contrôle réel. Une courbe n'est reproductible à l'octet que sur un même
système : la même estimation refaite sous Linux diffère de celle de Windows dans les
derniers chiffres d'une partie des flottants (environ un tiers des cellules du CSV, d'au
plus 3,8e−13 en valeur relative : arrondis des fonctions mathématiques, qui diffèrent d'une
plateforme à l'autre), et deux estimations sous Windows donnent le même CSV à l'octet. Une
courbe filtrée par la FC (`--hr-center`) garde, dans les tranches plus raides que −5 % en
descente, les vitesses de la courbe sans filtre (`0017`, P5.2) : ses descentes ne disent
pas une allure à cette FC.
La non-régression de la ROADMAP, faite hors du dépôt contre les courbes de l'ancien
projet : la courbe neuve ne les retrouve pas, et l'écart se sépare, une cause à la fois,
en trois causes : la source des points (les positions du FIT au lieu des points espacés de
l'export de Garmin), l'opérateur de pente (la grille et la pente du moteur au lieu du
point à point) et la définition du mouvement (θc au lieu de l'ancienne règle, qui comptait
les paires de points d'au moins 0,3 m), la plus forte en montée raide ; pour les variantes
de FC s'y ajoutent la portée du filtre et le retard. Aucune n'est un défaut : les trois
premières viennent de ce que `0017` mesure la courbe comme le moteur l'applique, la portée
du filtre et le retard de ses règles P5.1 et P5.2.
Le rapport du backtest écrit encore de toute courbe « mouvement historique non
harmonisé ; biais d'opérateur de pente » : vrai pour la v0, faux pour une courbe de
`mperf curve` ; une ligne de `BACKLOG.md`.
Conclusion : M6b est fini (« Fini quand » de la ROADMAP) : `mperf curve` estime une
courbe depuis `interim/`, et le backtest en a mesuré l'effet. La courbe neuve remplace la
v0 comme base des expériences de M6a (choix de rdw) ; la courbe, les rapports et le
registre restent sous `MPA_DATA_DIR`.

---

### 2026-10-29 · M6b-1 — Courbe personnelle : estimation
L'estimation de la courbe allure ↔ pente au moteur, mesurée comme le moteur l'applique
(brief M6b-1, révision 1 bis, et cinq précisions de la relecture du plan). La trace
commune : `trace_view` (`ingest/views.py`), que `motion_track` appelle désormais, sans
qu'aucun de ses résultats ne change. Le fichier de courbe étendu : trois colonnes
facultatives que `read_curve` lit comme l'ancien en-tête (`sample_count` y est le nombre
d'activités), quatre champs de provenance (l'athlète, la durée maximale, le plafond, le
décalage de la FC), l'écriture d'une courbe et de son compagnon, jamais réécrite, et
`check_curve_rows`, qui dit la tranche d'une ligne illisible. Les intervalles d'une
activité (`estimation/intervals.py`) : la grille du profil sur les positions brutes, les
temps M/S/U sous θc, les bornes (le dernier instant à abscisse égale, la première au
premier instant), le plafond qui coupe, la FC décalée par intégrale exacte. L'estimateur
(`estimation/curve.py`) : tranches variables, écarts au premier motif, valeurs (a) et
(b), vitesse écoulée, comptes par étage, filtre de FC, niveau et forme lus contre le
moteur. La commande `mperf curve`, sa recette `just`, et le hook qui les refuse à la
session. Le record `0017`, une note de `0009`, le README, `CLAUDE.md` et le `BACKLOG`.
Conclusion : `just check` vert sans extra (7 307 tests, 38 sautés) ; avec tous les
extras, `pytest` (7 627 tests, 5 sautés) et `mypy` verts ; 196 tests dans les sept
fichiers neufs. Les 90 contre-épreuves du § 8.3, jouées une à une dans l'arbre de
travail, sans cache de bytecode, chacune restaurée : 89 rougissent, chacune sur tous les
fichiers qu'elle nomme ; E1 ne fait rien rougir sur les sept fichiers neufs et est
déclarée équivalente (la dernière borne vaut déjà le dernier instant). Le témoin (les
fichiers nommés, sans mutation) est vert avant et après la campagne. La courbe réelle
n'existe pas encore : son estimation et le contrôle réel sont à rdw.
La relecture de la PR : deux relectures C, l'une complète, l'autre partielle, et le
balayage de mutations de la conception. Le code calcule juste, mais des garanties écrites
du brief n'avaient pas de test. Les correctifs, en trois commits : un document
d'`interim/` qui ne se relit pas (un index d'un autre format, un enregistrement abîmé ou
qu'un contrat refuse) dit « Erreur : … » et de relancer l'ingestion, au lieu d'une trace
Python — `ValueError` attrapée autour des deux lectures, `cli.py` n'important pas le codec
commun (choix de rdw, `tests/test_codec.py` inchangé) ; un type de `--types` à espace est
refusé, jamais normalisé ; trois phrases du README ; les tests des garanties, 61 dans trois
fichiers neufs (`tests/test_cli_curve_guarantees.py`, 9 ;
`tests/test_model_curve_io_guarantees.py`, 12 ; `tests/test_estimation_guarantees.py`,
40). Conclusion : `just check` vert après chaque commit de code, l'environnement portant
tous les extras (7 636 tests puis 7 688, 5 sautés), et `mypy` avec tous les extras vert.
Les contre-épreuves, chacune sur une copie de `src/` : les 10 de la commande rougissent ;
des 98 des deux autres fichiers, 97 rougissent, la dernière (`bisect_left` dans
`_interpolate`) est équivalente — l'interpolation linéaire vaut la même chose à un nœud.
Rangé dans `src/mountain_perf/estimation/`, `src/mountain_perf/model/curve_io.py`,
`src/mountain_perf/schemas/curve.py`, `src/mountain_perf/ingest/views.py`,
`src/mountain_perf/cli.py`, `scripts/hooks/proteger_donnees.py`, `justfile`,
`tests/test_estimation_*.py`, `tests/test_cli_curve*.py`, `tests/test_ingest_trace_view.py`,
`tests/test_model_curve_io_extended.py`, `tests/test_model_curve_io_guarantees.py`,
`tests/test_schemas_curve_m6b.py`, `docs/decisions/0017-estimation-de-la-courbe.md`,
`BACKLOG.md`, branche `m6b/courbe`.

---

### 2026-10-27 · AN2-0 — correctifs de relecture
La relecture C n'a trouvé aucun écart du code à `0013`, mais des cas qu'aucun test ne
jouait, une affirmation de test fausse et deux phrases. Les tests de la conception,
recopiés tels quels : le même instant d'acquisition écrit avec plusieurs décalages (le
test d'avant écrivait deux fois le même texte) ; la couverture d'une période comparée en
instants, pas à l'heure murale ; un export sans entrée gardé parmi les exports de
l'index ; deux activités retirées listées à rebours ; les exports chargés par nom, le
listage renversé ; chaque champ de l'index comparé entre exports, la charge comprise ; un
écart compté une fois par activité, et aucun pour une activité retirée ; des FIT
différents quand l'export décisif n'a pas d'archive ; les entrées sans archive comptées
sur tous les noms de fichiers ; un fichier nommé `activities` ignoré ; la ligne de chaque
export dans le résumé ; le second renommage de `write_activities` interrompu. Le README
dit que la charge selon Garmin reste dans `interim/` ; la docstring d'`ActivityIndex`
reprend la phrase de la précision 16, et le dictionnaire suit ; une ligne de
`BACKLOG.md`.
Conclusion : `just check` vert, 7 422 tests avec tous les extras ; aucune instruction de
`src/` ne change. Rangé dans `tests/test_ingest_export.py`,
`tests/test_ingest_interim.py`, `README.md` et `src/mountain_perf/schemas/interim.py`,
branche `an2/exports`.

---

### 2026-10-27 · AN2-0 — Plusieurs exports pour les activités
L'ingestion des activités lit plusieurs exports Garmin, chacun rangé dans
`raw/garmin/<export>/` avec son instant d'acquisition ; les autres dossiers de `raw/`
sont laissés aux autres sources, et aucun export ne se retire. L'existence d'une activité
se décide sur l'export le plus récent dont la période couvre son départ (une activité
qu'il ne porte plus est « retirée de la source ») ; son entrée en vient, son FIT aussi,
sinon celui du plus récent export où il se lit. L'index porte la provenance de chaque
export, chaque entrée la sienne et la charge de l'activité selon Garmin ; la vue
`Activity` reprend la provenance de l'entrée (`activity_view` ne prend plus l'index). Le
rapport compte en plus, par export, sa période et ses entrées, les activités retirées,
les écarts d'index et les FIT différents d'un export à l'autre ; le résumé de
l'ingestion en affiche une ligne par export et ces comptes. Format 2 d'`interim/`, à régénérer. `write_activities` remet l'ancien dossier
en place si le nouveau ne prend pas la sienne. Précisions d'AN2-0 dans `0013` ; le
README, `CLAUDE.md`, la charte (§ 2), `PIEGES_DATA.md`, la ROADMAP (AN2) et le
commentaire de la recette d'ingestion suivent ; une ligne du `BACKLOG` faite.
Conclusion : `just check` vert, 7 403 tests avec tous les extras ; le paquet a été relu
par le moteur avant la session (`0013`, condition (c)).
Rangé dans `src/mountain_perf/ingest/` (`export.py`, `index.py`, `views.py`,
`interim.py`), `src/mountain_perf/schemas/interim.py`, `tests/test_ingest_*.py`,
`tests/test_schemas_interim.py`, `docs/decisions/0013-ingestion-et-interim.md`, branche
`an2/exports`.

---

### 2026-10-22 · M5-2 — Interface v0 : sortie
La seconde page de l'interface, « sortie » : `mperf match --curve` en interface, le
contrôle d'une sortie par v0 brut à l'effort 1, sans réglage et sans rien écrire (brief
M5-2, révision 1 bis, et trois précisions de la relecture du plan). L'enchaînement de
`mperf match` est passé en bibliothèque (`runs.py` : `match_outing`, puis
`check_outing`, et `in_curve_window`, la règle de `0010` D2.2 au jour civil à Paris) ;
`runs.py` n'importe que les modules purs de `backtest/`, par une liste testée, et la
sortie de `mperf match` n'a pas changé d'un octet (quatre cas comparés avant et après).
Les libellés communs à la commande et à la page sont passés de `cli.py` à
`outing_views.py`, avec ce que la page affiche : le tracé suivi (la partie comparée et
le préfixe comparable, écrits séparément), prévu contre réalisé et l'effort effectif
`e* = exp(L)` sur le préparé et sur le chemin suivi, l'écart cumulé aux points et le plus
grand. Puis l'écart signé (`units.py`), la page (`ui/sortie.py`, calcul au clic seulement,
résultat gardé avec le trio de fichiers, six erreurs de lecture affichées sans trace
Python), et la liste « sans streamlit » dérivée du paquet (87 modules).
Conclusion : `just check` vert sans extra (7 046 tests, 36 sautés) ; avec tous les
extras, `pytest` (7 287 tests, 2 sautés) et `mypy` verts. Les 33 contre-épreuves du
§ 8.3 (34 mutations : celle de la seconde figure jouée sous ses deux formes) rougissent
chacune son test, sur des copies, le dépôt jamais muté ; les trois de la liste « sans
streamlit » sans extra. Un passage de `just check` a rougi une fois sur le garde-fou de
lenteur de Hypothesis (`test_central_invariant`, hors du périmètre), vert rejoué tel
quel. La page se teste par `AppTest`, sur les fixtures ; le contrôle réel est celui de
rdw.
Relecture de la PR (une C complète, le balayage `mutmut` et une seconde lecture de la
conception, le contrôle réel de rdw) : aucun défaut du code, la sortie de `mperf match`
identique à l'octet sur vingt-six chemins ; des garanties sans test, fermées par trois
fichiers de tests neufs (les lieux nommés et les écarts indisponibles dans les écarts et
dans la page, les horloges distinctes, le jour d'une trace qui passe minuit à Paris, le
changement d'heure d'octobre, le trio du résultat gardé, les légendes au texte du brief,
les deux figures, la ligne de `PAGES`, les six modules de `backtest/`, les objets gelés,
le signe d'un écart d'une seconde). Le contrôle réel a montré les lieux du profil de la
page « projection » en noir, illisibles sur le thème sombre : ils sont en gris. Le
README sépare ce qui est commun aux deux pages de ce qui est propre à la projection ;
deux lignes de `BACKLOG.md`.
Rangé dans `runs.py`, `outing_views.py`, `units.py`, `src/mountain_perf/ui/sortie.py`,
`docs/decisions/0016-interface-v0.md` (section M5-2), branche `m5/interface-sortie`.

---

### 2026-10-21 · M5-1 — Interface v0 : projection
L'interface v0, sa première page (brief M5-1, révision 2, et cinq précisions de la
relecture du plan). Ce que la page appelle et qui vivait dans `cli.py` est passé en
bibliothèque sans changer la sortie de `mperf` : l'enchaînement (`runs.py`), les textes
(`reports.py`), l'export CSV (`model/export.py`), trois formats (`units.py`). Puis les
plages d'affichage (`ParameterDisplay`, non stockées), les contrôles générés depuis les
specs (`controls.py`), l'ajout de fichiers dans `routes/` et `sorties/` (`data_files.py`,
vérifié dans un dossier temporaire du système, jamais d'écrasement), ce que la page
affiche (`model/views.py`, heures en temps universel puis à Paris). Enfin l'extra
`tableau` (Streamlit 1.66 ; `uv.lock` : 31 paquets ajoutés, aucune version changée),
l'appli sous `ui/` (une page par module, déclarée dans `PAGES`), sa configuration locale
sans télémétrie, la recette de lancement, le hook qui refuse à Claude Code de lancer
l'interface, l'étape de types de la CI avec tous les extras ; la décision `0016`.
Conclusion : `just check` vert sans extra (6 773 tests, 11 sautés), et avec tous les
extras `pytest` (6 908 tests) et `mypy` verts ; les 34 contre-épreuves du § 8.3 (et de
la précision 5) rougissent chacune son test, sur des copies, le dépôt jamais muté. La
page se teste par `AppTest`, sur les fixtures ; le contrôle réel est celui de rdw.
Rangé dans `src/mountain_perf/ui/`, `controls.py`, `data_files.py`, `runs.py`,
`reports.py`, `model/export.py`, `model/views.py`, `docs/decisions/0016-interface-v0.md`,
branche `m5/interface-projection`.
Relecture de la PR : une C et le balayage de la conception, sans défaut du code ; des
lacunes des tests, fermées par cinq fichiers de garanties (la page : les erreurs d'un
préparé posé à la main, le champ d'un paramètre sans plage, les cellules du tableau, les
messages de l'ajout, l'export ; l'ajout dans un dossier déjà peuplé ; l'ordre des
invariants des plages ; les clôtures d'import sous toutes leurs formes ; la synthèse de
`mperf project`). L'export de la page a le texte de `mperf project --csv` aux fins de
ligne près (sous Windows, la commande écrit des CRLF) : le README et `0016` le disent.
Quatre lignes de `BACKLOG.md`.

---

### 2026-10-21 · AN1-2c — correctifs de relecture
La relecture C (« fusionnable après correction de C1 ») n'a trouvé aucun défaut du
calcul, mais des phrases de `0015` que le code contredit et des garanties écrites
qu'aucun test ne tenait. `0015` dit maintenant que la part couverte d'un point se lit en
temps écoulé : le temps qui sépare les morceaux d'une montée qu'une variante coupe,
arrêts compris, est perdu, et un long arrêt à cet endroit peut faire que la variante
ne retrouve plus le point ; la règle reste (décision de rdw), et une lecture
qui ne compterait pas ce temps est à revisiter avec le plan de Q1. Les seuils de la
stabilité du point sont dits tels qu'ils sont : la part du gain retrouvée est propre au
point. Cinq tests de la conception, recopiés tels quels : les poids de la part qui reste
dans la convention centrale, un long arrêt à l'endroit d'une coupe, la réunion de deux
montées d'une variante qui se chevauchent, un point retrouvé sans temps en M, le mois
d'une montée partie après minuit. La description d'un paramètre et deux docstrings de
`q1.py` ; deux lignes de `BACKLOG.md`.
Conclusion : `just check` vert, 6 969 tests avec tous les extras ; ni le calcul ni la
figure ne changent. Rangé dans `tests/test_analyse_q1.py`,
`docs/decisions/0015-figure-de-q1.md` et `src/mountain_perf/analyse/q1.py`, branche
`an1/figure-q1`.

---

### 2026-10-21 · AN1-2c — Figure de Q1
La figure descriptive de Q1 et ce qu'il lui faut. `mperf tables` écrit une troisième
table, `processed/variantes.parquet` (les montées que la stabilité calcule sous chaque
variante, avec leur régime, leurs strates et leurs drapeaux sous ses paramètres), met
les trois tables en place par échange de dossier et écrit le commit du code dans leur
provenance (un clone modifié est refusé). `mperf q1` (`just q1`, extra `analyse`) lit
`processed/` et écrit `resultats/Q1/<date>_<empreinte>/`, jamais réécrit : une page
HTML autonome (plotly ; deux vues, les montées non marquées puis les seules stables ;
trois panneaux, une colonne par strate de pente ; un point par activité et par strate
d'altitude, résumé `Σ G_M / Σ M` ; la stabilité du point sous les variantes ; les
changements de montre), `points.csv`, `flux.csv` et `provenance.json`. L'état git
devient commun (`gitstate.py`), `backtest/execution.py` garde ses messages ; plotly entre
dans l'extra `analyse`, importé par `analyse/plot.py` seul ; le hook refuse `mperf q1`
et `just q1`. `0015` (neuve) ; précisions d'AN1-2c dans `0014` ; la charte (§ 2),
`CLAUDE.md`, le README, la ROADMAP (AN1 fini), le commentaire de la CI et `.env.example`
suivent ; deux lignes du `BACKLOG` faites, une neuve.
Conclusion : `just check` vert, 6 964 tests avec tous les extras ; AN1 est fini.
Rangé dans `src/mountain_perf/analyse/` (`q1.py`, `results.py`, `plot.py`),
`src/mountain_perf/gitstate.py`, `tests/test_analyse_*.py`, `tests/test_cli_q1.py`,
`tests/test_gitstate.py`, `docs/decisions/0015-figure-de-q1.md`, branche
`an1/figure-q1`.

---

### 2026-10-19 · M4d-3 — première sensibilité réelle
`just backtest courbe.csv --sensitivity` sur le manifeste et la courbe réels (rdw, sur
`main` = `be8affd`, arbre propre, après une sauvegarde du registre) : la centrale,
DÉCLARATION 7 et RÉSULTAT 8, rapport `rapports/backtest-0008.txt` ; puis la sensibilité
de D13 qui la qualifie, DÉCLARATION 9 et RÉSULTAT 10, au format 5, rapport
`rapports/sensibilite-0010.txt` ; sceau (empreinte de la dernière ligne)
`0f0b9a00f9ac045e284498a2aecd81582489b78da4191b3e7bf4398f1967d1fb`. Relecture de la
conception, en lecture seule, par le code de `be8affd` : les six lignes anciennes
identiques à l'octet, les 306 documents anciens inchangés, 1 204 documents neufs (140
pour la centrale, 1 064 pour la sensibilité, environ 35 Mo), chacun à son empreinte ;
l'accord du format 5 passe ; la vue composée de la centrale (D10.6) est « sensibilité
faite », sans réserve ; un oracle indépendant de D13, recalculé depuis les documents
stockés, ne trouve aucun écart ; la sensibilité ne compte pas comme essai (exception de
D14). Le rapport central est celui du RÉSULTAT 6 au caractère près, hors le commit, les
numéros, le sceau et le nom du rapport. Sur les 99 valeurs de v0 brut comparées par
configuration : sous les huit autres appariements, 0 à 4 perdues, 0 à 14 gagnées, 56 à
93 au support changé, 51 à 72 à la valeur changée ; sous les cinq `M_θ`, 28 perdues, 49
au support changé, 40 à la valeur changée ; sous les cinq `(M+U)_θ`, aucune perdue ni
gagnée, aucun support changé, 3 à 24 valeurs changées. Le rapport de sensibilité est
celui de l'exécution faite en conception sous Linux sur une copie du registre, hors le
sceau, à un compte près : sous `M θ3`, Naismith a 34 valeurs changées au lieu de 35.
« Valeur changée » compte tout écart non nul, et des écarts d'arrondi (de l'ordre de
`1e−17` sur une dispersion) diffèrent d'une plateforme à l'autre (ligne de
`BACKLOG.md`). Le registre réel est désormais au format 5 : le code de `main` d'avant
M4d-3 ne le relit plus.

---

### 2026-10-19 · M4d-3 — correctifs de relecture
La relecture C en deux passes (« fusionnable après correction des tests ») et le balayage
par mutation de la conception n'ont trouvé aucun défaut du code, mais des règles écrites
que la batterie jointe n'exerçait pas : l'appariement sous lequel chaque paire est tracée
(le monde n'exerce pas `ε`) ; la référence D8, le calage et les fourchettes d'une paire ;
pour une expérience, la géométrie des huit autres paires, les exclusions d'admission et le
`K` sous chaque configuration, une configuration sans décision ; une exception dans le
calcul d'une paire ; deux clauses de l'invariant 5 de `RegistryLog` ; les documents d'un
RÉSULTAT de sensibilité à la relecture ; deux contrats de la DÉCLARATION de sensibilité,
les fourchettes de chaque paire et trois cas de l'exception de D14 ; la vue composée à
deux centrales ; les valeurs du corps du rapport ; les garanties écrites de la
bibliothèque. Cinq fichiers de tests de garantie, fournis par la conception, recopiés tels
quels ; deux docstrings du code fourni corrigées (`PairEvaluation`, `ExperimentScores`) ;
deux lignes de `BACKLOG.md`.
Conclusion : `just check` vert, 6 313 tests ; le code de `src/` ne change pas, hors ces
deux docstrings. Rangé dans `tests/test_backtest_sensitivity_guarantees.py`,
`tests/test_backtest_sensitivity_run_guarantees.py`,
`tests/test_backtest_registry_format5_guarantees.py`,
`tests/test_cli_sensitivity_guarantees.py` et
`tests/test_schemas_sensitivity_guarantees.py`, branche `m4d/sensibilite`.

---

### 2026-10-18 · M4d-3 — Backtest : sensibilité
La sensibilité de `0010` D13 est exécutée et enregistrée : neuf exécutions géométriques,
une par paire `(Δ, ε)`, les dix configurations de mouvement lues dans `(250, 30)` ; chaque
configuration comparée à son comparateur sur trois axes (disponibilité, support effectif,
valeur) et, pour une expérience, l'admission refaite, les gains, l'ensemble commun et
quatre réserves ; le registre au format 5 (DÉCLARATION de sensibilité, RÉSULTAT, document
de sensibilité ; exception de D14 : une sensibilité ne compte pas comme essai) ; l'option
`--sensitivity` de `mperf backtest` et son rapport ; la vue composée de D10.6. La session a
écrit la bibliothèque de `backtest/sensitivity.py` ; les contrats, le reste de `src/`, les
tests joints et les correctifs du README, de `CLAUDE.md` et du `justfile` sont ceux du
paquet de la conception, appliqués tels quels — un test joint corrigé en cours de session
par la conception (le nom du rapport sous Windows). Quatre précisions de `0010` (D10.6,
D13, D14, D15) ; deux lignes de `BACKLOG.md` closes, huit ajoutées.
Conclusion : `just check` vert, 6 267 tests (deux sautés sous Windows) ; les 39
contre-épreuves de la bibliothèque rouges. M4 est complet ; la première sensibilité réelle
reste à lancer. Rangé dans `src/mountain_perf/backtest/sensitivity.py`,
`src/mountain_perf/backtest/sensitivity_run.py`, `src/mountain_perf/schemas/sensitivity.py`
et `docs/decisions/0010-protocole-de-backtest.md`, branche `m4d/sensibilite`.

---

### 2026-10-18 · M4d-2 — première exécution réelle au format 4
`just backtest` sur le manifeste et la courbe réels (rdw, sur `main` = `1d01625`, arbre
propre, après une sauvegarde du registre) : la DÉCLARATION 5 et le RÉSULTAT 6, au format 4,
à la suite des quatre lignes de M4b-5 et M4c-2 ; sceau (empreinte de la dernière ligne)
`2107f3f7ae86796d2a3605953e2569f326478a1048e3a1ac0ee26fc48c108236` ; rapport
`rapports/backtest-0006.txt`. Relecture de la conception, en lecture seule : les quatre
lignes anciennes identiques à l'octet, les 166 documents anciens inchangés, 140 documents
neufs, dont 11 de fourchettes (une par sortie scorée à référence), chacun à son empreinte.
Les agrégats d'usage sous l'écoulé, par jeu, sont ceux de l'entrée « M4c-2 — contrôle
réel » du 2026-10-12, au caractère près : les modèles n'ont pas changé, et D11 ne change
que le rapport complet et le registre. Le registre réel est désormais au format 4 : le code
de `main` d'avant M4d-2 ne le relit plus.

---

### 2026-10-18 · AN1-2b — correctifs de la seconde relecture
La relecture C des correctifs (« fusionnable après correction des constats 1 et 2 »).
Dans le dernier pas, le complément place la borne à `max(tolérance, flat_grade × pas)`
du minimum ou du maximum du pas : aux défauts, les deux valent 1 m et rien ne change ;
sous une tolérance plus fine que ce qu'un replat monte sur un pas, la borne ne reste
plus dans le replat. `0014` écrit les limites mesurées du resserrement et ce qu'en
disent les variantes de la stabilité : il se lit à un pas près (sans bruit, de 0,51 à
0,65 % environ, la côte de 30 m des tests garde un bout de replat) ; chaque pas se teste
seul contre `flat_grade`, et un pas qui monte assez par le bruit l'arrête (avec le bruit
des tests, la règle tient de 0,9 à 1,3 % environ et cède dès 1,4 %). Le README et le
domaine C le disent aussi. Tests : le complément à trois tolérances, un replat montant
parcouru à 2 m/s (le pas se lit en distance), les deux limites épinglées (à 1,9 % avec
bruit ; vers 0,6 % sans bruit, où la montée est instable) ; le test de la stabilité
passe son replat à 200 m (à 210 m, le replat atteint déjà son seuil sous `grid_25_m`) ;
la docstring d'`interpolate` dit le comportement à chaque bout ; trois lignes au
`BACKLOG`. Conclusion : `just check` vert, 6 027 tests avec tous les extras ; aux
défauts, les bornes et les mesures des montées ne changent pas, la stabilité peut
changer. Rangé dans `src/mountain_perf/analyse/climbs.py`, `tests/test_analyse_*.py`,
`docs/decisions/0014-montees-et-tables.md`, branche `an1/montees-tables`.

---

### 2026-10-18 · AN1-2b — correctifs de relecture
La relecture C (« fusionnable après correction du constat 1 ») et le contrôle réel de
la PR. Une montée bordée d'un replat qui monte doucement (de 1 à 2 %) l'absorbait : la
borne en temps se posait au bout de sa fenêtre, la VAM se diluait et la coupe des
replats ne lisait plus leur temps. Les bornes en temps se resserrent désormais tant que
l'altitude lissée monte de moins de `flat_grade` sur un pas de grille de distance
réalisée, puis se placent par la tolérance dans le premier pas qui monte d'au moins
autant (`0014`, point 3 ; un piège de plus). Le seuil de longueur d'un replat est atteint à
l'arrondi près, comme en `0010` D5.2 : aux défauts, il vaut trois pas de grille, et
l'arrondi des fonctions trigonométriques en décidait d'une plateforme à l'autre
(contrôle réel). Tests : replats montants (avec et sans bruit, échantillonnage espacé,
fusion, coupe), une montée à deux drapeaux, chaque compte par régime, les 33 défauts
de la définition, les noms publiés du format Parquet, des clôtures d'import qui voient
`from mountain_perf import backtest`, une entrée de plus pour `_profile_bounds` ; un
test de la stabilité passe son replat de 220 à 210 m (puis 200 m : correctifs de la
seconde relecture). Textes : `interpolate`, `athlete.toml` dans « les mêmes octets »,
la variante de lissage, les régimes du README ; dictionnaire régénéré ; deux lignes au
`BACKLOG` (une propriété de la chaîne ; les égalités du profil sur un palier).
Conclusion : `just check` vert, 6 008 tests avec tous les extras ; les montées
bordées d'un replat montant perdent ce replat, à un pas près (près de `flat_grade`, le
bruit en décide : correctifs de la seconde relecture). Rangé dans
`src/mountain_perf/analyse/climbs.py`, `tests/test_analyse_*.py`,
`docs/decisions/0014-montees-et-tables.md`, branche `an1/montees-tables`.

---

### 2026-10-18 · AN1-2b — Montées et tables
Les montées d'une activité et les tables de `processed/` (`docs/decisions/0014`,
acceptée). La montée se détecte sur le profil du moteur ; ses bornes et son gain se
lisent en temps, sur l'altitude lissée et les horloges communes (`0010` D4.4 et D5) ; sa
VAM principale est le gain pris en mouvement divisé par le temps en mouvement, avec une
variante et une enveloppe sur les cinq conventions. Régimes lus sur le gain, à une
vitesse de référence déclarée dans `athlete.toml` (exception à la charte, § 3) ;
strates de pente et d'altitude ; drapeaux qui marquent sans retirer ; stabilité sous
douze variantes déclarées. Deux tables Parquet, `activites` et `montees`, avec leur
provenance, écrites par `mperf tables` ; `just process` régénère `interim/` et
`processed/` depuis `raw/` ; le hook refuse les deux à Claude Code. L'extra `analyse`
(pyarrow seul, importé par `analyse/parquet.py` seul). Contrats dans
`schemas/processed.py`, dictionnaire régénéré ; charte, Q1, pièges, `CLAUDE.md`,
README, ROADMAP, CI ; quatre lignes au `BACKLOG`.
Conclusion : `just check` vert, 5 714 tests avec tous les extras ; la figure de Q1
lira ces tables (AN1-2c). Rangé dans `src/mountain_perf/analyse/`,
`src/mountain_perf/schemas/processed.py`, `docs/decisions/0014-montees-et-tables.md`,
branche `an1/montees-tables`.

---

### 2026-10-18 · M4d-2 — correctifs de relecture
La relecture C (verdict « fusionnable en l'état ») et le balayage par mutation de la
conception n'ont trouvé aucun défaut du code, mais des règles écrites que la batterie
jointe n'exerçait pas : le calage d'un membre lu sur sa première sortie qui a l'usage ;
les bornes d'un modèle calé sur son propre `P_k` ; le statut de la prévision du jour jugé
avant les poids et `P⁰_k` (fourchette calculée seule) ; des fonctions pures (entrées
intactes, rien de gardé d'un appel à l'autre, les résidus d'un jour partagés par ses
sorties) ; chaque performance avec les fourchettes de sa sortie ; la relation de
`BAND_ALPHA` à la pénalité et aux ordres extrêmes. Trois fichiers de tests de garantie,
fournis par la conception, recopiés tels quels ; une ligne de `BACKLOG.md`.
Conclusion : `just check` vert, 5 624 tests ; rien ne change dans `src/`. Rangé dans
`tests/test_backtest_bands_guarantees.py`,
`tests/test_backtest_report_bands_guarantees.py` et
`tests/test_schemas_bands_guarantees.py`, branche `m4d/fourchettes`.

---

### 2026-10-18 · M4d-2 — Backtest : fourchettes
Les fourchettes de `0010` D11 sont calculées pour chaque sortie scorée avec usage du
RÉSULTAT, pour les cinq modèles de D9.1, en usage et sous l'écoulé : réservoir `C_j` et
ses membres, résidus de jour `ln(T_c / P_c)` sur le support admis (un par jour, la
prévision calée par le calage du membre), quantiles aux rangs `⌈n q⌉`, bornes datées de
chaque élément de `K` (observé ou non), score d'intervalle, couverture et scores de la
prévision médiane. Code a écrit la bibliothèque (`backtest/bands.py`, d'après le § 6.2 du
brief) ; les contrats (`schemas/bands.py`), le correctif de `src/` (registre au format 4,
exécution, rapport complet, exports), les cinq fichiers de tests et le correctif des
tests existants sont ceux de la conception, appliqués tels quels, empreintes vérifiées.
Le registre passe au format 4 : un document de fourchettes par sortie scorée à
référence, les lignes des formats 1 à 3 relues et réécrites à l'octet. Le rapport
complet porte la table des agrégats et une rubrique par sortie, sous l'étiquette de D11,
jamais « 80 % » ; la synthèse ne change pas. Trois précisions de `0010` (D11, D14, D15),
README (paragraphe de `just backtest`, « État et plan »), `CLAUDE.md` (structure, accord
de la piste analyse relayé), `BACKLOG.md` (une ligne). Les 52 contre-épreuves du § 8.2,
écrites sur la bibliothèque, rougissent les tests joints.
Conclusion : `just check` vert, 5 616 tests (5 614 passés, 2 ignorés sous Windows) ; D11 est
calculé et conservé au registre, sans calibration de la plage. Rangé dans
`src/mountain_perf/{schemas,backtest}/bands.py`, `tests/test_*bands*.py`,
`tests/test_backtest_registry_format4.py`, branche `m4d/fourchettes`.

---

### 2026-10-17 · AN1-2a — Horloges communes
Le contenu de `backtest/series.py` (trous, blocs, lissage par bloc, `d_r` : `0010` D4.4)
et de `backtest/clocks.py` (fenêtres, qualification, confirmation, partition M/S/U,
horloges cumulées, totaux, épisodes d'arrêt : `0010` D5) passe dans deux modules communs
au moteur et à la piste analyse, `src/mountain_perf/series.py` et
`src/mountain_perf/clocks.py`, sans changement de comportement : le texte est recopié,
seules changent la docstring de chaque module, celles de `TraceSeries` et de
`WindowMeasures`, et la source de l'import de `TraceSeries`. `backtest/series.py` et
`backtest/clocks.py` réexportent les mêmes objets, deux aides privées comprises : les
imports et les tests du moteur ne changent pas, sauf les deux tests de
`test_backtest_passages_reuse.py` qui lisaient le texte de ces modules, repointés sur les
modules communs ; `test_ingest_imports.py` vérifie aussi que ceux-ci n'importent pas
l'ingestion. Un test neuf tient les imports des modules communs, la liste des noms
réexportés et leur identité. Docstrings de `schemas/clock.py` (le producteur) et de
`gpx/trace_reader.py`, dictionnaire régénéré ; `CLAUDE.md` (structure) ; le README
(« État et plan ») ; la ROADMAP (AN1-2 en trois PR) ; `BACKLOG.md` (une ligne du moteur
sur les trous de D4.4, une ligne mise à jour).
Conclusion : `just check` vert, 5 369 tests avec tous les extras ; une seule définition
du mouvement dans le projet, que la piste analyse lira pour ses montées (AN1-2b). Rangé
dans `src/mountain_perf/{series,clocks}.py`, `tests/test_series_clocks_imports.py`,
branche `an1/horloges-communes`.

---

### 2026-10-17 · M4d-1 — correctifs de relecture
La relecture C (verdict « fusionnable en l'état ») et le balayage par mutation de la
conception n'ont trouvé aucun défaut du code, mais des règles écrites que la batterie
jointe n'exerçait pas : fonctions pures et imports de la bibliothèque standard ; ordre des
motifs, égalités de `R_0` avec le plat, motif d'un calage indisponible, intervalle sans
temps projeté, bornes sous la seconde, horizon, valeurs singulières de Jacobi ; dans la
rubrique, l'étendue, les retraits identifiables, les motifs mêlés et « temps nul ». Trois
fichiers de tests de garantie, fournis par la conception, recopiés tels quels ; deux lignes
de `BACKLOG.md`.
Conclusion : `just check` vert, 5 360 tests ; rien ne change dans `src/`. Rangé dans
`tests/test_backtest_drift_guarantees.py`, `tests/test_cli_drift_guarantees.py` et
`tests/test_schemas_drift_guarantees.py`, branche `m4d/derive`.

### 2026-10-17 · M4d-1 — Backtest : diagnostic de longue course
Le diagnostic de longue course de `0010` D12, jamais calculé jusqu'ici, l'est pour chaque
sortie scorée avec usage, les cinq modèles et les trois horloges de son rapport, et
s'écrit au rapport complet seulement (aucun document du registre ne change, la synthèse
non plus). Contrats fournis (`schemas/drift.py`) recopiés tels quels ; bibliothèque
`backtest/drift.py` : SVD de Jacobi en Python pur, base des nuisances, ajustement stable
(`u` et `y` centrés, deux projections, `math.fsum`), retraits, séquence commune aux
horloges arrivée comprise, temps projeté par régime, diagnostic et dérive d'une sortie ;
`outing_drift_report` ; rubrique « dérive » et ligne de légende dans `cli.py`. Les trois
fichiers de tests joints et le correctif des tests existants appliqués tels quels.
Précision de D12 (arbitrages E1 et E2) ; `BACKLOG.md` (trois lignes cochées, une neuve),
`README.md`, `.env.example`, `CLAUDE.md`.
Conclusion : `just check` vert à chaque commit, 5 335 tests (dont ceux de l'extra
`ingest`) ; les 49 contre-épreuves du brief rouges, chacune sur son fichier nommé. Rangé
dans `src/mountain_perf/{schemas,backtest}/drift.py`, `backtest/report.py`, `cli.py`,
`docs/decisions/0010`, branche `m4d/derive`.

### 2026-10-16 · AN1-1 — correctifs de relecture
Après la relecture profonde de la PR, le balayage par mutation de la conception, la
relecture du moteur (le lecteur, les vues et la table : accord) et la relecture bornée
des correctifs. Le hook refuse aussi les commandes Windows qui écrivent dans les données
(`mperf.exe`, `just.exe`, sous-commande entre guillemets, toute casse) et reconnaît le
dossier écrit avec des séparateurs mêlés ou depuis `${env:USERPROFILE}`, `$USERPROFILE`
et `${USERPROFILE}`. `read_fit` refuse `UNREADABLE_FIT` toute exception du décodage par
fitdecode, et une archive au répertoire central incohérent, au nom de membre illisible
ou au membre bzip2 ou lzma corrompu est refusée `NOT_ONE_FIT` : un fichier malformé
n'arrête plus l'ingestion (`0013`, point 5). Des tests pour les garanties écrites qui
n'en avaient pas (premier `file_id`, premier créateur, tri stable des sessions,
empreintes du rapport et de l'index, ordre des contrôles, archives et membres
illisibles, suffixe `.fit`, pause du chronomètre, erreur du lecteur propagée, aide de
`mperf ingest`, forme de l'import sans l'extra) et pour quatre lacunes du balayage.
`main` fusionné (#27) : le README dit l'ingestion, l'extra `ingest`, la CI en deux
temps, `MPA_DATA_DIR` et le hook, garde-fou et non enceinte ; `CLAUDE.md` : « Le README
décrit `main` ». Docstrings (`read_fit`, `ingest_export`, `ActivityView`, hook), `0013`
(précision 6), message de la règle TID251, `BACKLOG.md`.
Conclusion : `just check` vert, 5 169 tests. Contrôle réel (rdw, `just ingest` sur
l'export) : `interim/activities/` identique, fichier par fichier, à celui de l'essai de
la conception sur une copie de l'export.

---

### 2026-10-16 · AN1-1 — Ingestion des activités
`mperf ingest` (`just ingest`, extra `ingest`) lit l'export rangé sous
`MPA_DATA_DIR/raw/` (index `activities/activities.json`, une archive par FIT dans
`activity_fit/`, instant d'acquisition dans `acquisition.json`) et écrit
`interim/activities/` : l'index de toutes les activités, un enregistrement par FIT
lisible (un canal par grandeur, chacun avec ses instants, température du capteur
comprise, sessions, événements du chronomètre et leur déclencheur, appareil et ses
capteurs, écarts comptés par motif) et le rapport de l'ingestion (fichiers
et entrées refusés, activités sans vue `Activity`, désaccords entre un FIT et son
entrée ; `docs/decisions/0013`, acceptée avec ses précisions). Contrats dans
`schemas/interim.py` ; documents relus par le codec commun, sans dépendance ; vues
`Activity` et `TrackPointStream` pour M6b (`ingest/views.py`, `GPS_GAP` au-delà de 10 s
entre deux instants de la vue), table des types de la source vers `Sport` (`ingest/types.py`).
fitdecode n'entre que par `ingest/fit.py`, en lecture stricte (TID251, test d'imports) ;
CI en deux temps, sans puis avec les extras. Un hook versionné refuse à Claude Code
l'accès à `MPA_DATA_DIR`. Tests sur des FIT synthétiques, écrits par un écrivain FIT de
test. La charte demande désormais une relecture profonde et un balayage par mutation.
Conclusion : `just check` vert, 5 122 tests ; le contrôle réel suit (rdw).

---

### 2026-10-16 · M4c-3 — correctifs de relecture
Un correctif de code et quatre fichiers de tests neufs, après les relectures C de la PR
#25 et le balayage de mutation de la conception. Le code : `prepare_experiment` fige une
copie en lecture seule des exclusions d'admission de la spécification et rend les
sorties observées en lecture seule ; le calcul applique ainsi les exclusions que la
DÉCLARATION enregistre, même si l'appelant modifie ensuite ce qu'il a passé (D14). Les
tests : `test_backtest_admission_guarantees.py` (les garde-fous de régime et des passages
sur des jours voisins, le `K` déclaré, une prévision invalide au passage, (0) en erreur
du modèle sous `q_usage`, le repli sur l'observation, la précondition de `metric_value`,
un gain égal à `ε`), `test_schemas_admission_guarantees.py` (un gain égal à `ε` n'est pas
un succès, la durée projetée sans D+/km, l'ordre des contrôles),
`test_backtest_experiment_guarantees.py` (l'ordre des refus, rien d'écrit sous
`MPA_DATA_DIR`, l'instant de lecture et celui de chaque réponse, une interruption au
clavier, une sortie non tracée en tête d'un jour de plusieurs sorties, la lecture seule,
les exclusions figées par la préparation) et `test_backtest_registry_format3_guarantees.py`
(l'ordre de l'accord, `reference_documents` même `null` sur une ligne ancienne, E6, un
registre de forme réelle suivi d'une exécution au format 3). La précision de D10.1 sur
les documents D8 figés dit désormais ce que la décision E6 a fixé : le RÉSULTAT les
publie, chacun à son empreinte figée. Conclusion : `just check` vert, 4 692 tests.

---

### 2026-10-16 · M4c-3 — Backtest : admission exploratoire
L'admission exploratoire de `0010` D10 calculée pour la première fois, par une API de
bibliothèque, sur des candidats synthétiques, d'après `43_BRIEF_M4C-3.md` (révision 1)
et trois précisions de la relecture du plan. Les contrats du document d'admission
(`schemas/admission.py`), dont les invariants recalculent agrégats, causes de « à
revoir », échecs, verdict et réserves ; le candidat calé par la règle de v0
(`CALIBRATED_KINDS`, `EFFORT_MODELS`) ; le registre au format 3, extension stricte du
format 2 (le RÉSULTAT d'une expérience cite son document d'admission, l'expérience fige
les empreintes de ses documents D8 ; les lignes des formats 1 et 2 se relisent et se
réécrivent à l'octet, sauf une expérience déclarée sous le scénario contrôle, que le
format 3 refuse : aucune n'a été écrite) ; la règle (`backtest/admission.py`,
fonctions pures) ;
l'expérience (`backtest/experiment.py`), qui refait la chaîne de `just backtest`,
observation partagée avec `backtest/execution.py`. Les sept fichiers de tests joints et
le correctif des tests existants recopiés tels quels, empreintes vérifiées ; tous verts
au premier passage, les dix documents d'admission du monde synthétique égaux à ceux de
l'oracle indépendant. Les 138 contre-épreuves du § 8.2 (colonne « contrats actifs »),
jouées une à une sans cache de bytecode sur des copies du dépôt : chacune rougit le
fichier nommé, aucune à la seule collecte. Sept précisions de `0010` (D10.1 à D10.6,
D14).
Conclusion : `just check` vert à chaque commit, 4 641 tests (4 111 + 530). Un seul commit
de code, +3 539 lignes dans `src/` (décision 18 du brief). Le contrôle réel reste à faire
par la conception (§ 11 du brief), rien dans le vrai registre. Rangé dans
`src/mountain_perf/{schemas/admission,schemas/calibration,schemas/registry,backtest/admission,backtest/experiment,backtest/execution,backtest/calibration,backtest/codec,backtest/registry,cli}.py`,
`tests/`, `docs/decisions/0010-protocole-de-backtest.md`, branche `m4c/admission`.

---

### 2026-10-14 · AN1-0 — correctifs de relecture
Des tests neufs dans `tests/test_codec.py`, sans rien changer à `src/`, après la
relecture de la PR #24 et un balayage de mutation : l'ordre des contrôles de
l'enveloppe, sur des documents qui violent deux contrôles voisins ; le texte exact de
ses refus, à l'écriture comme à la relecture ; le chemin de la valeur en tête des
messages d'erreur de la partie générique (élément d'un tuple, valeur d'une table, à
l'écriture comme à la relecture) ; les annotations non prises en charge, nommées.
L'entrée AN1-0 dit que deux tests d'imports du codec sont amendés. Conclusion :
`just check` vert, 4 111 tests.

---

### 2026-10-13 · AN1-0 — Codec commun
La partie générique de l'écriture canonique (`encode_value`, `decode_value`,
`encode_contract`, `decode_contract`, `canonical_bytes`, `content_hash`, `CodecError`,
`NON_FINITE_TEXTS` et leurs aides) passe sans modification de `backtest/codec.py` à
`src/mountain_perf/codec.py`, avec l'enveloppe des documents, paramétrée par les types
admis, le premier format de chacun et le numéro de format (`docs/decisions/0013`, point
4). `backtest/codec.py` garde les types et le premier format des documents du registre,
et `encode_document` et `decode_document` ; `mountain_perf.backtest` garde ses exports,
et ceux de la partie générique sont les objets du module commun. La docstring de
`schemas/registry.py` dit où vit désormais l'écriture canonique. Aucun changement de
comportement : les tests du registre sont inchangés, sauf deux tests d'imports du
codec, amendés ; tests neufs dans `tests/test_codec.py` (imports, identité des objets
réexportés, enveloppe sous une autre configuration que celle du registre).
Conclusion : `just check` vert, 4 096 tests.

---

### 2026-10-12 · M4c-2 — contrôle réel
Contrôle réel (rdw, sur `1087e34`, tête de la branche de la PR #23 après la fusion de
`main`, arbre propre) : `just backtest` sur le manifeste et la courbe réels, code 0 en
trois minutes environ. Au registre réel, la DÉCLARATION 3 et le RÉSULTAT 4, au format 2,
à la suite de la DÉCLARATION 1 et du RÉSULTAT 2 de M4b-5 ; `verify_registry` relit les
quatre lignes (formats 1, 1, 2, 2) ; sceau (empreinte de la dernière ligne)
`0df73a8364b1cc62521f9d0975ddb51c5cc469e840607291a7364bda0c348705` ; rapport
`rapports/backtest-0004.txt` (5 516 lignes). La DÉCLARATION 3 porte le commit de la
branche, `1087e343100d59d6a357e69d63bcd4ffe7fffcc7`, que `refs/pull/23/head` garde
joignable ; `main` reçoit la PR en un seul commit (« Squash and merge »), celui de la
PR #23. Relecture de la conception, en lecture seule : les 660 `β` du RÉSULTAT 4 égaux à
ceux de l'oracle de M4c-1 à 4,4e−16 près, mêmes statuts ; synthèse et rapport
identiques, hors du commit et du sceau, à ceux du prototype sur le même manifeste et la
même courbe ; les documents ne diffèrent de ceux de la même exécution sous Linux que par
les instants de lecture et de calcul et, sur quelques flottants, d'au plus 1,1e−13 en
valeur relative (arrondis des fonctions mathématiques, qui diffèrent d'une plateforme à
l'autre). Le registre réel est désormais au format 2 : le code de `main` d'avant cette PR
ne le relit plus. Agrégats d'usage sous l'écoulé, par jeu (moyenne à poids égal par
performance, effectif ; `|L|` commun : performances où les cinq modèles ont une valeur)
— la synthèse par sortie reste dans le rapport, hors du dépôt (règle 1 de `CLAUDE.md`) :
```text
             répétabilité    v0 brut             v0 + effort recalé  vitesse constante   Naismith            Tobler
             L               −0.062994 (8)       +0.084572 (4)       +0.114472 (4)       +0.082429 (4)       +0.082068 (4)
             |L|             0.090563 (8)        0.110488 (4)        0.114472 (4)        0.115668 (4)        0.121213 (4)
             max |C_k|       430.6 (8)           664.9 (4)           988.7 (4)           848.1 (4)           668.7 (4)
             q_usage         0.048133 (2)        0.126769 (2)        0.127930 (2)        0.176743 (2)        0.102106 (2)
             |L| commun      0.066520 (4)        0.110488 (4)        0.114472 (4)        0.115668 (4)        0.121213 (4)
             développement   v0 brut             v0 + effort recalé  vitesse constante   Naismith            Tobler
             L               −0.127489 (3)       −0.064495 (3)       −0.007878 (3)       −0.068026 (3)       −0.080463 (3)
             |L|             0.127489 (3)        0.086416 (3)        0.066512 (3)        0.091007 (3)        0.107031 (3)
             max |C_k|       193.8 (3)           191.5 (3)           855.5 (3)           346.7 (3)           196.7 (3)
             q_usage         0.044795 (1)        0.020672 (1)        0.089799 (1)        0.069847 (1)        0.035566 (1)
             |L| commun      0.127489 (3)        0.086416 (3)        0.066512 (3)        0.091007 (3)        0.107031 (3)
             confirmation    v0 brut             v0 + effort recalé  vitesse constante   Naismith            Tobler
             L               — (0)               — (0)               — (0)               — (0)               — (0)
             |L|             — (0)               — (0)               — (0)               — (0)               — (0)
             max |C_k|       — (0)               — (0)               — (0)               — (0)               — (0)
             q_usage         — (0)               — (0)               — (0)               — (0)               — (0)
             |L| commun      — (0)               — (0)               — (0)               — (0)               — (0)
```

---

### 2026-10-12 · AN0 — correctifs de relecture
Après la relecture C de la PR #22 : la charte (§ 8, une affirmation du README ne porte
aucun chiffre ; § 3, un type `demenagement` au journal des événements ; § 10, les plans
d'analyse vivent hors du dépôt) et `0013` (`retrieved_at` n'a pas le même sens chez tous
les producteurs ; `GPS_GAP` ne marque que les trous de positions). Un second correctif
du moteur, appliqué tel quel, retire du `BACKLOG.md` deux valeurs d'une seule sortie.
L'entrée AN0 cite aussi deux nettoyages de la règle 1 faits hors du correctif du moteur.
Conclusion : `just check` vert, 3 945 tests.

---

### 2026-10-10 · M4c-2 — correctifs de relecture
Trois fichiers de tests neufs, sans rien changer à `src/`, après la relecture C de la PR
#23 et le balayage de mutation de la conception : `test_backtest_registry_format2_guarantees.py`
(l'accord durci sur une ligne du format 1 — modèles déclarés, une référence D8 par
parcours ; une ligne du format 2 qui cite un document du format 1 ;
`DOCUMENT_FIRST_FORMAT` en lecture seule ; l'ordre des contrôles du codec, des jours
d'une référence et d'`OutingOutcome`), `test_schemas_calibrated_scores_guarantees.py` (la
même observation pour chaque modèle d'un groupe ; l'ordre des contrôles de
`CalibratedPerformance` et de `CalibratedScenarioScores`) et
`test_backtest_five_models_guarantees.py` (la première ligne vidée aussitôt ; une
interruption au clavier dans le calcul du rapport ; le statut `model_error` d'une horloge
calée ; les deux notes de la ligne de calage ; objets gelés et tuples). Conclusion :
`just check` vert, 4 083 tests.

---

### 2026-10-10 · M4c-2 — Backtest : just backtest à cinq modèles
`just backtest` déclare et score les cinq modèles de `0010` D9.1, d'après
`42_BRIEF_M4C-2.md` (révision 1) et le feu vert de sa relecture (sept précisions, dont
une phrase de la précision de D14). Le registre passe au format 2, extension stricte du
format 1 : un type de document de plus, `CalibratedScenarioScores` ; chaque document
relu au format de l'événement qui le cite ; une ligne du format 1 qui porterait un
modèle calé ne se vérifie pas ; l'accord, pour toute ligne, exige chaque modèle déclaré
sur chaque sortie scorée et une référence D8 par parcours de répétabilité, aux jours
exacts. Trois invariants des scores calés, recopiés de M4b-2. L'exécution calcule les
baselines non calées et le calage de M4c-1 avant le RÉSULTAT, avec deux rappels :
l'empreinte de la DÉCLARATION publiée dès son ajout (première ligne de la sortie
standard), la synthèse et le corps du rapport calculés avant le RÉSULTAT (une erreur y
est un ÉCHEC technique). Le rapport D15 à cinq modèles : ligne de calage, agrégats côte
à côte, `|L|` sur l'ensemble commun, référence D8 à cinq colonnes, 30 tables, détail
calé de chaque sortie sans enveloppe. Hygiène : `git --no-optional-locks status`,
longueur de la référence de `baseline_scores` sans chronologie, docstring de
`ProjectedTimeline`. Deux précisions de `0010` (D14, D15). Sur le monde synthétique
de M4b-5 : le rapport complet (5 157 lignes) et ses deux synthèses identiques octet
pour octet aux fixtures du paquet dès le premier essai, les valeurs calées de l'oracle
reproduites. Les 75 contre-épreuves du § 8.2 (l'équivalente déclarée exclue), jouées
une à une sans cache de bytecode sur des copies du dépôt : chacune rougit au moins un
test nommé par le brief, aucune à la seule collecte ; deux n'en rougissent qu'une
partie (une variante construisible de « baselines sans règle », le contrat de
`DeclaredModel` refusant la mutation directe à l'import ; « autre empreinte »
annoncée, sans le rapport complet).
Conclusion : `just check` vert à chaque commit, 4 063 tests (3 945 + 118). Le contrôle
réel reste à faire par rdw (§ 11 du brief). Rangé dans
`src/mountain_perf/{schemas/registry,schemas/calibration,backtest/codec,backtest/registry,backtest/execution,backtest/report,cli}.py`,
`tests/`, `docs/decisions/0010-protocole-de-backtest.md`, `README.md`, branche
`m4c/cinq-modeles`.

---

### 2026-10-10 · AN0 — Documentation de la piste analyse
Ouverture de la piste analyse (jalons `AN<n>`, décidée le 2026-10-06) : son cadrage,
sans code. Ajoutés : `docs/analyse/CHARTE.md` (méthode de la piste) et
`docs/analyse/QUESTIONS.md` (questions, version 1) ; les decision records `0011`
(bibliothèques, extras et clôtures d'import), `0012` (notebooks marimo et règle 7) et
`0013` (ingestion des activités et format d'`interim/`). Modifiés :
`docs/ROADMAP.md` (la piste et ses jalons, M6b partagé, hors-périmètre revu),
`CLAUDE.md` (en-tête, règles 1, 7 et 8, structure), `docs/PIEGES_DATA.md` (pièges d'un
export réel et des FIT) et `README.md` (liste des décisions et des documents). La règle
1 élargie s'applique aux textes existants : `JOURNAL`, `BACKLOG.md`,
`docs/MODELE_V1.md`, `0009`, `0010` et une docstring de
`tests/fixtures/backtest_world.py` sont nettoyés, par un correctif écrit pour le moteur ;
la ligne du M8 de la ROADMAP et un exemple de nom de fichier de `PIEGES_DATA` aussi.
Conclusion : `just check` vert, 3 945 tests, comme sur `main`.

---

### 2026-10-08 · M4c-1 — correctifs de relecture
Deux fichiers de tests neufs, sans rien changer à `src/`, après les deux relectures C de la
PR #21 et le balayage de mutation de la conception : `test_backtest_calibration_guarantees.py`
(provenance et forme d'une baseline sans chronologie, `generated_at` en UTC, membres
parcourus dans l'ordre de la population, sortie sans usage ou non scorée, paramètres de la
prévision calée, ordre reçu, ordre des préconditions, aucune lecture ni écriture de
fichier, base de `q_usage` de `clock_scores`) et `test_schemas_calibration_guarantees.py`
(ordre des contrôles de `ModelCalibration`, tolérance `τ` relative et de largeur `1e−12`,
saturation exactement à une borne, descriptions en lecture seule). Trois lignes de
`BACKLOG.md`. Conclusion : `just check` vert, 3 945 tests.

---

### 2026-10-07 · M4c-1 — Backtest : modèles de référence et calage
La bibliothèque de `0010` D9, sans commande, d'après `41_BRIEF_M4C-1.md` (révision 2) et
quatre précisions de la relecture du plan : les baselines vitesse constante, Naismith et
Tobler, une allure par intervalle de la grille fine et une `ProjectedTimeline`, `None`
si une allure n'est pas finie (`model/baselines.py`) ; les contrats du calage, où
`ModelKind` est déplacé depuis le registre, qui le réimporte (forme stockée inchangée),
et `ModelCalibration` qui vérifie la relation à `β` à `τ = 1e−12` près et refuse un `β`
hors du domaine d'`exp` (`schemas/calibration.py`) ; `clock_scores` et
`realized_profile` extraits de `backtest/scoring.py` sans changer un bit ; le calage
(`backtest/calibration.py`) — scores non calés d'une baseline, `C_j` (fin la plus tardive
des sorties strictement avant `o_j`), totaux d'un membre (support vide, puis `T_c` nul,
puis projection invalide), `β`, effort borné et saturation, prévision calée
(`p / effort` pour v0, `p · facteur` pour une baseline), scores calés de base v0 brut,
assemblage par performance ; `tests/conftest.py` pose `MPA_DATA_DIR` sur un dossier
temporaire de la session puis neuf pour chaque test. Trois précisions de `0010` (D2.4,
D9.1, D9.2). Les valeurs du § 7 reproduites du premier coup (11 populations, 924 calages,
968 niveaux calés), bornes exactes de l'effort comprises sous Windows. Les 107
contre-épreuves (70 du code, 34 des contrats, 3 des fixtures), jouées une à une sans
cache de bytecode sur des copies du dépôt : 103 rougissent exactement les numéros du
brief, 3 un numéro de plus, l'équivalente déclarée survit ; aucune n'est rouge à la
seule collecte.
Conclusion : `just check` vert, 3 921 tests (3 703 + 218). Rangé dans
`src/mountain_perf/{model/baselines,schemas/calibration,backtest/calibration}.py`,
`tests/`, `docs/decisions/0010-protocole-de-backtest.md`, branche `m4c/calage`.

### 2026-10-05 · M4b-5 — Backtest : just backtest v0 et rapport D15
`just backtest <courbe.csv>` (`mperf backtest`) : l'exécution enregistrée de v0 brut sur
le manifeste — état git du code exécuté (arbre modifié refusé), domaine des sorties
(profil de domaine lu comme un tracé, traces refusées comprises), DÉCLARATION avant tout
calcul, chaîne de `mperf match --curve` sortie par sortie (prévisions datées de la
DÉCLARATION), référence D8 de chaque parcours de répétabilité, RÉSULTAT ou ÉCHEC (« non
évaluable », ou technique : exception ou interruption au clavier, motif sans chemin, son
empreinte publiée) (`backtest/execution.py`) ; les valeurs du rapport D15 en fonctions
pures — agrégats à poids égal par performance, séparés par jeu, référence D8 à côté de
v0, sous-classes de descente au seuil réglable (0,80 par défaut), diagnostic de
géométrie, âge de la courbe (`backtest/report.py`) ; la commande, son rapport complet
écrit une fois sous `MPA_DATA_DIR/rapports/` et sa synthèse avec le sceau du registre
(`cli.py` : le détail d'une sortie reprend les sections de `mperf match` par un paramètre
`out`, sortie de `mperf match` inchangée) ; le registre durci (`line_hash`, lignes forgées
relues en erreur, décalages horaires en secondes entières, recoupement des références D8
par l'accord). Huit précisions de `0010` (D2.1, D2.6, D3, D6, D8.1, deux pour D14, D15)
et le signe du « Pourquoi » corrigé (`L` est `ln` de l'effort qui aurait collé). Valeurs
du § 7 reproduites du premier coup ; synthèse du monde au caractère près, rapport de
2 020 lignes et ses huit extraits. Les 87 contre-épreuves du § 8.2, jouées une à une
sans cache de bytecode sur des copies du dépôt, rougissent toutes un test nommé — 85 avec
exactement les numéros du brief, deux avec un numéro de plus (la troisième horloge
toujours égale à l'écoulé rougit aussi le test 8 ; le seuil des descentes ignoré, aussi
le test 9). Un cas de test ajouté hors du § 8.1, à la relecture du plan : l'âge de la
courbe toujours signé (`+0`, `−7`).
Manifeste réel (décision Q6) : la date de disponibilité d'un préparé y est
conventionnelle — « un préparé est disponible 7 jours avant la première sortie de son
parcours » (rdw, 2026-10-01 et 2026-10-03) — ou celle de son téléchargement, postérieur à
ses sorties ; le format 1 du manifeste ne le marque pas, et
ni l'une ni l'autre ne fonde d'éligibilité avant M4c.
Conclusion : `just check` vert (3 661 tests, contre 3 556). Environ 5 860 lignes : 2 220
de `src/` (dont 904 dans `cli.py`) et 3 640 de tests et de fixtures. Rangé dans
`src/mountain_perf/backtest/execution.py`, `src/mountain_perf/backtest/report.py`,
`src/mountain_perf/backtest/registry.py`, `src/mountain_perf/backtest/codec.py`,
`src/mountain_perf/cli.py`, `justfile`, `tests/fixtures/backtest_*`,
`tests/test_backtest_execution*.py`, `tests/test_backtest_report.py`,
`tests/test_cli_backtest.py`, `tests/test_readme_backtest.py`,
`tests/test_backtest_registry_hardening.py`, `0010`, `README.md` ; branche
`m4b/backtest`. Le contrôle réel (`just backtest` sur le manifeste, par rdw) et son
résumé suivront.
Correctifs de la relecture (deux relectures C et le balayage de mutation de la
conception) : une exécution sans sortie scorée écrit son rapport (la géométrie levait sur
une liste vide, et le RÉSULTAT restait sans rapport), sans section « référence » quand
aucun parcours n'est de répétabilité ; « (jour multi-sorties) » finit aussi la ligne d'une
sortie non scorée d'un tel jour ; un rapport interrompu pendant son écriture ne garde pas
son nom ; la précision de D14 bornée au calcul (une interruption hors du calcul est celle
d'un processus tué) ; et des tests pour des règles écrites qu'aucun test ne tenait — la
création exclusive du rapport, quatre ordres de refus, `ManifestError` et `RegistryError`
par la commande, le premier fichier illisible et `ContractError` du profil de domaine,
l'arbre déclaré, le tracé d'une référence lu une fois, les décisions et les domaines de la
préparation, une sortie non scorée en tête d'un jour multi-sorties, le recoupement des
références D8 sur tous les jours et toutes les sorties, un décalage horaire d'un nombre
impair de secondes, `E_R − L` quand `L` manque, les motifs d'une performance sans scores,
l'instant des ÉCHECs, un parcours de répétabilité d'une seule sortie, le premier jour du
domaine, un motif inconnu refusé par `aggregate`, les onze objets gelés ; 3 699 tests.
Deux lignes de backlog.
Complément du balayage de mutation de `cli.py` sur la tête des correctifs, sans changement
de `src/` : quatre tests — la DÉCLARATION de la commande porte un arbre propre, l'erreur
publiée reste celle du rapport non écrit quand le fichier commencé ne peut pas être
retiré, une sortie scorée sans jeu ni étiquette, une sortie non scorée en tête d'un jour
multi-sorties ; 3 703 tests. Une ligne de backlog.
Contrôle réel (rdw, 2026-10-06, sur `5c028f3`, arbre propre) :
`just backtest` sur le manifeste et la courbe réels, code 0 en deux minutes et demie
environ ; au registre réel, la DÉCLARATION 1 et le RÉSULTAT 2, que `verify_registry`
accepte ; sceau (empreinte de la dernière ligne)
`d9c30ee8f9a31febb50af1fe6f4de504fc75fbe333e95b5f3acfe2cad6fdd885` ;
rapport `rapports/backtest-0002.txt` (2 279 lignes). La synthèse est identique, hors du
commit et du sceau, à celle que la conception avait calculée sur le même manifeste et
la même courbe. Ses agrégats d'usage sous l'écoulé, par jeu (moyenne à poids égal par
performance, effectif) — la synthèse par sortie reste dans le rapport, hors du dépôt
(règle 1 de `CLAUDE.md`) :
```text
                             répétabilité        développement       confirmation
             L               −0.062994 (8)       −0.127489 (3)       — (0)
             |L|             0.090563 (8)        0.127489 (3)        — (0)
             max |C_k|       430.6 (8)           193.8 (3)           — (0)
             q_usage         0.048133 (2)        0.044795 (1)        — (0)
```

### 2026-10-04 · M4b-4 — Backtest : registre des expériences
Registre D14 en bibliothèque (aucune commande) : contrats de la déclaration complète
(dont la partie « expérience » que M4c remplira, son scénario et sa date d'analyse), du
résultat, de l'échec, du journal et du comptage des essais (`schemas/registry.py`) ;
écriture canonique des contrats en JSON d'après leurs annotations, stricte (écrit, donc
relu : types voisins et textes non UTF-8 refusés à l'écriture comme à la relecture), et
documents `{type, format, data}` (`backtest/codec.py`) ; registre sur disque — journal
`evenements.jsonl` chaîné par empreintes, documents nommés par leur `sha256`, verrou,
relecture et vérification, ajout qui contrôle tout avant d'écrire, lecture des documents,
comptage des essais, `declared_performance`, `curve_artifacts` (`backtest/registry.py`).
Précisions de `0010` D14 et D2.6 ajoutées, mot pour mot. Valeurs du § 7 reproduites du
premier coup : `SAMPLE` au bit, première ligne du journal (5 474 octets, `5c6dedde…`),
huit documents, `TrialCounts`, empreinte de forme des 44 contrats stockés (`4e2f2b55…`).
113 contre-épreuves jouées une à une (110 du § 8.2, trois de `Declaration.artifacts`),
contrats actifs puis, hors règles de contrat, neutralisés : toutes rouges ; deux écarts au
tableau du brief signalés dans la PR (« ligne écrite avant les documents » placée après le
contrôle des documents présents ne rougit que le test 7 — la variante placée au début de
l'étape 7 rougit les tests 7 et 9 ; « avant-dernière empreinte », contrats neutralisés,
rougit les tests 7 et 11, le test 10 échouant déjà sous la seule neutralisation).
Conclusion : `just check` vert (3 524 tests, contre 3 163). Environ 7 800 lignes, dont
1 024 de dictionnaire régénéré, 3 000 de code et 3 750 de tests. Rangé dans
`src/mountain_perf/schemas/registry.py`, `src/mountain_perf/backtest/codec.py`,
`src/mountain_perf/backtest/registry.py`, `tests/fixtures/registry.py`,
`tests/test_schemas_registry.py`, `tests/test_backtest_codec*.py`,
`tests/test_backtest_registry*.py`, `0010` D14 et D2.6 ; branche `m4b/registre`.
Correctifs de la relecture (deux relectures C et le balayage de mutation de la conception),
sans changement de `src/` : trente-deux règles écrites reçoivent un test — la première de
deux traces nommée par le contrôle, les jours à deux sorties (sort de chaque sortie, jour
d'une référence D8 sur deux parcours, origine avant la première sortie), la forme
canonique jugée sur la réécriture de l'objet relu, les noms prescrits sur disque et les
modèles qui recopient la courbe, les messages sans chemin absolu, neuf ordres de contrôle,
l'écriture d'un document par un temporaire, le document altéré laissé tel quel, les
corrections de déclarations seules, deux effets de même nom, l'ordre des références D8,
l'instant d'un échec, le poids nul, un résultat aux documents neufs, les liens relus, les
données non textes relues, un entier hors du domaine des flottants, et les points soumis 6
à 8 du plan (réponse hors bornes, verrou effacé à la main, messages de `load_outcomes`) ;
3 556 tests. Deux lignes de backlog.

### 2026-10-02 · M4b-3 — Backtest : référence prédictive de répétabilité
Référence D8 d'un parcours sous les onze horloges, en bibliothèque (aucune commande) :
contrats (`TwoWayFit`, `RepeatabilityDay`, `ClassFit`, `ClassScore`, `FoldScores`,
`ClockReference`, `RepeatabilityReference`), `two_way_fit` (moyennes alternées
certifiées par D8.3, Python pur), `contraction_rate` (`μ₂` par Jacobi),
`repeatability_reference` (plis, quatre classes, cellules nulles, `|L|` strict, temps
nul du jour retiré propagé sur `S_j`, `F` par moyenne des plis). Précisions de D8.1 à
D8.4 ajoutées à `0010`, mot pour mot. Test des exemples du README contre les sorties
réelles de `mperf` (quatre exemples, verts sur le README de `main`). Seize cas
synthétiques : les 555 valeurs de l'oracle reproduites (écart maximal 4,3e−8, plan
Lent), itérations exactes. 55 contre-épreuves jouées une à une, contrats actifs puis
neutralisés : toutes rouges ; deux écarts signalés dans la PR (« limite exclue » ne
rougit pas le test 5 ; « prévision non finie gardée » rougit par la `ContractError` de
`MetricValue`, pas par une valeur).
Conclusion : `just check` vert (3 125 tests, contre 2 800). Environ 6 000 lignes, dont
1 334 de valeurs d'oracle recopiées par script. Rangé dans
`src/mountain_perf/schemas/repeatability.py`, `src/mountain_perf/backtest/repeatability.py`,
`tests/fixtures/repeatability*.py`, `tests/test_*repeatability*.py`,
`tests/test_readme_examples.py`, `0010` D8 ; branche `m4b/repetabilite`.
Correctifs de la relecture (deux relectures C et le balayage de mutation de la conception) :
le contrat de `ClassFit` vérifie que `residuals` est un tuple (§ 6.1) ; quinze règles
écrites reçoivent un test (bords ancrés de fin, critères après le centrage, constantes,
résidus publiés, ordre des préconditions, horloges distinctes, jours multi-sorties triés,
référence publiée, mixte contributif, composantes entremêlées, bord ancré de départ,
prévisions sous une seconde, limite de Jacobi, une itération, indépendance du jour retiré).

### 2026-10-02 · docs — Figure de la chaîne dans le README
Mission documentaire hors jalons. `scripts/readme_figure.py` écrit un tracé GPX
inventé (montée 3,5 km vers « Col », descente 3,2 km vers « Refuge », plat jusqu'à
8 km, pentes ≤ 15 %) et une trace synthétique (vitesse de la courbe ×1.10 au-dessus
de +5 %, ×0.85 sous −5 %, sans arrêt) dans un dossier temporaire, puis exécute la
chaîne de `main` comme `mperf match --curve` ; `render_svg`, pure, dessine le
résultat. Valeurs (usage, horloge écoulé) : v0 1:10:30, réalisé 1:10:38, écart
−8 s (−0.2 %) ; `L` −0.002, `A` 0.108, `B` 0.108, `E_R` montée +0.094, descente
−0.159 ; `C_comp` ≈ 0.004 (régimes homogènes), remplacé dans l'encadré par `A` et
`B`. Contre-épreuves : facteur 1.10 → 1.12 sans régénérer, image retirée du README,
chemin absolu dans le SVG — chacune rougit son test.
Conclusion : `just check` vert (2 800 tests). Script de 708 lignes, presque tout du
dessin. Rangé dans `scripts/readme_figure.py`, `docs/img/chaine.svg`, `justfile`
(`just figure`), `tests/test_readme_figure.py`, `README.md`, branche `docs/figure`.

### 2026-10-01 · docs — README à jour
Mission documentaire hors jalons, plan approuvé avec sept précisions. Le README
décrit l'état réel : ce qu'est le projet, « Pourquoi » court (livré : v0 sans
dégradation ; prévu : dégradation et profondeur de descente, M6a), installation
(`uv sync --locked`, `just check`), `mperf profile`, `project` et `match` avec
leurs options et défauts, un exemple exécuté depuis la racine sur les fixtures
synthétiques (`match --curve` en extrait marqué), liens vers ROADMAP, JOURNAL,
BACKLOG et les dix décisions. Sorties du README rejouées et comparées, liens,
options et défauts vérifiés contre `cli.py` et les `ParameterSpec`, aucune fuite.
Trois écarts relevés hors périmètre, non corrigés : `CLAUDE.md` omet
`mperf project` et cite `just backtest`, absent du `justfile` ; la commande de fin
du M3 dans `ROADMAP.md` n'a pas `--curve`.
Conclusion : `just check` vert, 2 796 tests. Rangé dans `README.md`, branche
`docs/readme`.

### 2026-10-01 · M4b-2 — Backtest : scores de v0 brut sur une sortie
Brief M4b-2 rév. 2, sept précisions de la relecture du plan (P1 à P7). Adaptateur du
moteur M3 : `ProjectedTimeline` (cumul par `accumulate`, `time_at` au corps de
`_time_at`, précondition `[0 ; L]`), `project` réécrit dessus au bit (contre une copie
figée des formules de M3). Contrats à trois étages (`schemas/scoring.py`) :
observation d'une sortie sous les onze horloges, prévision d'un modèle dans un
scénario, scores par scénario et horloge. `observe_outing`, `usage_forecast`,
`control_forecast`, `score_scenario` (fonctions de M4b-1, diagnostic de D5.5,
enveloppes sur les dix sommes), `score_outing`, `report_clocks`, `v0_scores` ;
`mperf match --curve` et `--no-reference` (sections 11 à 13).
Conclusion : `just check` vert, 2 777 tests (2 365 avant). Valeurs du § 7.3
reproduites à `1e−9` relatif sur les treize cas, sans écart ; textes du § 7.5 au
caractère près ; sans `--curve`, sortie de `main` octet pour octet. Contre-épreuves :
les 38 mutations du § 8.2, les 4 de la précision 2 et 9 rejeux contrat neutralisé,
toutes rouges sur le test désigné (l'échange de `a` et `b` arrêté par la précondition
de M4b-1 sur onze cas, par une valeur sur Arrivée hors préfixe). La campagne a trouvé
un test 6 trop faible (écart d'arrivée comparé à lui-même), corrigé. Écart au brief :
le test de réemploi de M4b-1 interdisait l'import de `backtest/metrics.py` que le § 6
prescrit ; élargi à `backtest/scoring.py`, avec l'accord de rdw, dans un commit à part.
Rangé dans `src/mountain_perf/model/engine.py`, `src/mountain_perf/schemas/scoring.py`,
`src/mountain_perf/backtest/scoring.py`, `src/mountain_perf/cli.py`,
`tests/test_model_timeline.py`, `tests/test_schemas_scoring.py`,
`tests/test_backtest_scoring_*.py`, `tests/test_cli_match_scores.py`,
`tests/fixtures/scoring.py`, `tests/fixtures/scoring_values.py`,
`tests/fixtures/scores_*.txt`, `BACKLOG.md` (six lignes), branche `m4b/scores-v0`.
Après la double relecture de la PR #15 et le balayage mécanique des modules touchés,
sept correctifs de tests (R1 à R7, `CORRECTIFS_PR-15.md`) tiennent des règles écrites
qu'aucun test ne tenait (portée de l'erreur du modèle sur toutes les classes,
`ProjectedTimeline` gelée, ordre à abscisse égale, deux limites de contrat, mise en
forme du § 6.7, noms importés) ; aucun changement de `src/`, `just check` vert,
2 796 tests.

### 2026-09-28 · M4b-1 — Backtest : métriques D7, définitions
Les métriques de `0010` D7 en fonctions pures sur des vecteurs et des statuts (brief
M4b-1 rév. 2, cinq précisions de la relecture du plan). Contrats `MetricValue`,
`ClassMetrics`, `SupportMetrics`, `PositiveTimeDiagnostic`, `LogRatioEnvelope`,
`PassageErrors`, `TargetMember`, `UsageTarget`. Fonctions `support_metrics` et
`positive_time_diagnostic` (un seul code, motifs « l'observation avant le modèle »),
`log_ratio_envelope`, `passage_errors`, `default_targets` (une seule arrivée, en
dernier) et `usage_target`. Écritures imposées : `log_ratio`, `math.fsum`,
`time_weighted_deviation`, `compensation`. Toutes les valeurs du § 7 sont reproduites,
les égalités `==` au bit. Cinq précisions ajoutées à `0010` (D5.5, D7.1 à D7.4), sur
des lignes neuves.
Conclusion : `just check` vert, 2 353 tests. Contre-épreuves : 70 mutations sur 71
rougissent sur le test que le brief désigne ; `sum` au lieu de `math.fsum` est
équivalente (§ 7.8). `C_comp = W + B − A` n'est vue que par le réemploi au bit.
Rangé dans `src/mountain_perf/schemas/metrics.py`,
`src/mountain_perf/backtest/metrics.py`, `tests/test_schemas_metrics.py`,
`tests/test_backtest_metrics_*.py`, `tests/fixtures/metrics.py`, `tests/strategies.py`,
`docs/decisions/0010-protocole-de-backtest.md` et `BACKLOG.md` (une ligne cochée, deux
ajoutées), branche `m4b/metriques-definitions`.
Après la double relecture de la PR #14 et le balayage mécanique des deux
`metrics.py`, neuf correctifs de tests (R1 à R9, `CORRECTIFS_PR-14.md`) tiennent des
règles qu'aucun test de valeur ne tenait (sélection du diagnostic, `E_R − L` et `L`
au bit, premier motif, arrivée en dernier, imports relatifs, valeurs limites), sans
changer `src/` : 2 365 tests.

### 2026-09-28 · M4b-0 — Hygiène : test instable, sortie console
PR d'hygiène avant les métriques M4b (brief M4b-0 rév. 1). Test instable
`test_pace_varies_at_the_local_slope_on_each_side` : le défaut était le pas de
référence, pas la tolérance — `edge ± ε` est arrondi et la pente locale
(K ≈ 16 000 s/m) multiplie cet arrondi au-delà de la marge absolue de `1e-12` ; le
pas est désormais mesuré sur l'abscisse évaluée (`abs(at − edge)`), marges
inchangées, et les deux contre-exemples connus (PR #11, PR #12) sont des `@example`.
`mperf` : `stdout` et `stderr` reconfigurés en UTF-8 en tête de `main`, avant la
lecture des arguments, en gardant le gestionnaire d'erreurs de chaque flux ; seuls
les `io.TextIOWrapper` sont touchés ; quatre tests de sortie sous un flux cp1252.
Les onze contre-épreuves du § 5 rougissent là où le brief l'annonce ; témoin
Windows (`cmd /c` redirigé, `PYTHONIOENCODING` retiré) : `main` rend 1 avec
`UnicodeEncodeError`, la branche rend 0 avec `→` et `D−` lisibles.
Conclusion : `just check` vert, 2 033 tests. Rangé dans `tests/test_model_pace.py`,
`src/mountain_perf/cli.py`, `tests/test_cli_profile.py`, `BACKLOG.md` (trois lignes
barrées), branche `m4b/hygiene`.

### 2026-09-27 · M4a-3 — Backtest : passages et événements
Cinquième et dernière PR du lot M4a (brief M4a-3 rév. 1, `0010` D4.12 ; `0010`
inchangé). Six types de plus au dictionnaire (`PassageRole`, `PassageStatus`,
`EpisodeOutcome`, `PassageObservation`, `EpisodeAttribution`, `PassageMatchResult`)
et la table unique `PASSAGE_STATUS_UNAVAILABILITY` ; mot-clé `end_position` de
`crossing_candidates` (borne haute stricte, arrêt anticipé, `None` inchangé) ;
`backtest/passages.py` : huit prédicats, rattachement à la grille nominale,
recherche d'une occurrence encadrée, reprise d'un point de score (fenêtre jusqu'au
premier point daté après `k`), association arrêt → passage sous `θ_c` (médiane
lissée, 1 s puis 1 m), événements, chronologie (départ et arrivée hors chronologie),
maintien dans le préfixe, `observe_passages` ; `mperf match`, section 10. Précisions
de la relecture du plan intégrées (P1 à P5 : invariants du départ et de
`passage_index`, ligne cp1252 de la section Backtest, table testée valeur par
valeur, réemploi vérifié par l'arbre syntaxique, `time_distance_s` au commit 3).
Les 26 lignes du § 7.3.1 et la section 10 des sept paires reproduites dès le premier
essai, sans tolérance élargie. 61 contre-épreuves par mutation (chaque ligne du § 8,
chaque variante), une à la fois, cache de bytecode vidé, toutes rougies, arbre
restauré et vérifié par empreinte ; deux notes : la médiane brute ne s'écrit qu'au
point d'appel (`episode_median` n'a pas la trace), où seul le test de réemploi la
rougit ; `outside_prefix → absent` est d'abord arrêtée à la collecte des tests de
contrat, puis rougit dans le corps de Passages. `mperf match` 1,03 s sur Final hors
préfixe (1 944 enregistrements), démarrage compris ; `observe_passages` 0,3 ms.
Conclusion : `just check` vert avant chacun des six commits, 2 015 tests (+308).
Contrôle des dix-neuf paires réelles à faire par rdw avant la fusion (§ 11). Trois
lignes au backlog (§ 9), et le déclencheur de la ligne cp1252 réécrit.
Correctifs de la PR après la double relecture et le balayage mécanique (R1 à R10,
tests seulement, `src/` inchangé) : motifs et pluriel de la section 10, chronologie à
trois enveloppes, Chronologie miroir, `ε` et `r_c` hors défauts, lieu d'arrivée hors
chronologie, réemploi fermé, longueur au bit près, occurrence et épisode publiés
entiers, arrivée négative refusée ; une contre-épreuve par correctif, cache de
bytecode vidé, toutes rougies dans le corps du test visé ; 2 029 tests (+14).
Rangé dans `src/mountain_perf/schemas/matching.py`, `backtest/passages.py`,
`backtest/matching.py`, `cli.py`, `tests/`, branche `m4a/passages`.

### 2026-09-27 · M4a-2c — Horloges : égalités de seuil ; tests des segments
Quatrième des cinq PR du lot M4a (brief M4a-2c rév. 2, `0010` D5.2 : une précision,
rien d'autre). Partie A : `qualify` compare aux seuils d'horloge en réels — une mesure
est égale à son seuil si `|x − s| ≤ τ·s` et le dépasse si `x − s > τ·s`,
`τ = CLOCK_THRESHOLD_RELATIVE_TOLERANCE = 1e−6` —, par un seul prédicat privé que
reprend l'économie de `window_measures` ; `confirm` inchangé. Tableau de `qualify`
réécrit (neuf lignes à `τ/2` et `2τ` des seuils dyadiques), `τ` épinglé, trois
fixtures qui atteignent les seuils exactement à travers le lissage et
l'interpolation (marche de 1,0 m sur 1 234,4 m, marche de 1,5 m, pas de 0,15 m/s) :
quinze totaux exacts reproduits dès le premier essai, intervalles 136 et 162
immobiles sous `θ_c`. Partie B : cinq tests des segments (G1 à G5), lacunes d'un
essai de mutation mécanique de `segments.py`, qui ne change pas.
Effet sur les traces réelles, chiffré en conception et **confirmé** par le contrôle
réel de rdw (12 paires conformes) : trois sorties changent, de quelques secondes de `M`
au plus ; aucun changement ailleurs.
11 contre-épreuves par mutation, une à la fois, toutes rougies, arbre restauré et
vérifié par empreinte ; l'économie restée stricte est arrêtée par `ValueError` (marche
de 1,5 m, pas de 0,15 m/s). Correctifs de la PR après deux relectures et le
balayage mécanique de `clocks.py` (R1 à R6, tests seulement, `src/` inchangé) : G5
sur trois paramètres, G4 sur les deux coordonnées, G2 sous 0,5 m, `confirm` sans
tolérance près de `c`, frontière `τ·s` incluse, six lacunes des fonctions internes
de `clocks.py` (K1 à K6) ; une contre-épreuve par correctif, cache de bytecode vidé,
toutes rougies dans le corps du test visé. 1 707 tests (+23). Trois lignes au backlog
(§ 9 du brief, et `qualify` face à une mesure non finie).

### 2026-09-25 · M4a-2b — Backtest : appariement, segments et couverture
Troisième des quatre PR du lot M4a (brief M4a-2b rév. 2, `0010` D3, D4.2, D4.3,
D4.9 à D4.11, D5.4, D6, D13 ; `0010` inchangé). Huit types de plus au dictionnaire
(`SegmentExclusion`, `Regime`, `RegimeClass`, `ScoreSegmentObservation`, `Coverage`,
`AdmittedTotals`, `SensitivityConfiguration`, `MatchResult`) ; `gap_between` extraite
de `_same_event` sans changement de comportement ; `backtest/segments.py` : quatre
prédicats de seuil, `fine_overlaps` (public, pour le diagnostic roulante / raide de
M4b), régimes et classes, chemin réalisé, `rho`, `H_1`, `H_2`, `observe_segment`,
couverture, préfixe comparable, dernier passage, totaux du support admis, `θ_bas`,
`θ_haut`, `I_sens,A` et `match_trace` ; `backtest/sensitivity.py` (19 configurations
déclarées) ; `mperf match`, sections 5 à 9. Précisions de la relecture du plan
intégrées (tolérances de la propriété 1 et ses jumeaux sans écart latéral,
« non daté » au préfixe, ligne `rho` au backlog).
Les 33 lignes du § 7.2b reproduites à `1e−6` dès le premier essai, sans tolérance
élargie (segments, couverture, préfixe, horloges des huit lignes qui les donnent).
26 contre-épreuves par mutation (au moins une par règle des §§ 5b.4 à 5b.7, trois de
jonction sur le code de M4a-2a, une sur les épisodes de `mperf match`), toutes
rougies, arbre restauré et vérifié par empreinte ; huit sont arrêtées par un contrat
(`ContractError`) avant la comparaison de valeurs. `match_trace` : 32 ms sur Fenêtre
(1 141 enregistrements), 0,62 s sur 5 570 (surtout `H_1`, une projection restreinte
par enregistrement intérieur) ; `mperf match` 1,0 s sur Fenêtre, démarrage compris
(0,9 s). Deux lignes au backlog (§ 9, et `rho` refusé par le lint).
Conclusion : `just check` vert avant chacun des huit commits, 1 679 tests à la fin.
Contrôle sur les douze paires réelles à faire par rdw avant la fusion (§ 11).
Rangé dans `src/mountain_perf/schemas/matching.py`, `backtest/segments.py`,
`backtest/sensitivity.py`, `cli.py`, `tests/`, branche `m4a/appariement-segments`.

### 2026-09-24 · M4a-2a — Backtest : appariement, points de score
Deuxième des quatre PR du lot M4a (brief M4a-2a rév. 2, `0010` D4.1 à D4.9 ; note
datée du découpage ajoutée à la fin de D16). Contrats `PointStatus` et
`ScorePointObservation` (deux types de plus au dictionnaire) ; géométrie de référence
(polyligne dédoublonnée de `0008`, position exacte aux sommets, plan local ancré,
repère, tangente indéfinie, projection restreinte et égalité de l'ancrage) ;
paramètres `Δ`, `ε`, `r_c`, grille de score et onze prédicats de seuil nommés ;
positions fractionnaires, franchissements, regroupement en événements, extrémités et
`match_points` ; `mperf match` (sections 1 à 4) avec une paire de GPX commitée.
Écart décidé à la relecture du plan : `anchor_projection` et `ANCHOR_TIE_M` vivent
dans `backtest/geometry.py`, pour éviter un import circulaire.
Les 33 lignes du § 7.2a reproduites à `1e−6` dès le premier essai, sans tolérance
élargie ; trois fixtures de session (S01 à S03) pour les règles qu'aucune ligne ne
distinguait. 35 contre-épreuves par mutation (une au moins par règle des §§ 5a.6 et
5a.7), toutes rougies, arbre restauré et vérifié par empreinte ; trois mutations
équivalentes (début du balayage, arrêt de la fenêtre, `j > π_cur` à l'arrivée),
consignées. `match_points` : 7,5 ms sur Fenêtre (1 141 enregistrements), 29 ms sur
5 570 ; `mperf match` 0,9 s, démarrage compris. Deux lignes du § 9 au backlog, plus
deux constats (sortie cp1252 de `mperf` redirigée, `ℓ` refusé par le lint).
Conclusion : `just check` vert avant chacun des six commits, 1 193 tests à la fin.
Contrôle sur les douze paires réelles à faire par rdw avant la fusion (§ 11).
Rangé dans `src/mountain_perf/{schemas,backtest}/matching.py`,
`backtest/geometry.py`, `cli.py`, `tests/`, branche `m4a/appariement-points`.

### 2026-09-24 · M4a-1 — Backtest : données et horloges
Première des trois PR du lot M4a (brief M4a-1 rév. 2, `0010`). `0010` commité octet
pour octet (SHA-256 `e020c47a…ffbe2e` vérifié avant la copie et sur le commit) ;
dix-neuf lignes « Backtest (0010) » au backlog. Contrats `outing`, `trace`, `clock`
(18 types au dictionnaire) ; `read_trace` (tronçons et fichiers concaténés, même
instant écarté et compté, instant décroissant refusé) ; séries dérivées (blocs,
lissage par bloc, `d_r`) ; calendrier de Paris et origine `o_j` avec `tzdata` sous
Windows (décision rdw du 2026-09-23) ; `load_manifest` (refus d'athlète avant toute
ouverture de fichier, trace refusée conservée pour la règle des 4 h, emplacements par
empreinte) ; sorties retenues, domaine, performances ; horloges M/S/U sous les cinq
conventions, cumulés, totaux, épisodes.
Quatre précisions de relecture intégrées : doublon sans extension → `kind`
`"unknown"`, `sha256` déclaré comparé sans tenir compte de la casse,
`clock_duration_s` refuse `start_s > end_s`, ligne `trace_reader.py` dans
`CLAUDE.md`. Toutes les valeurs du § 7.1 reproduites à leur tolérance, sans
tolérance élargie, dès le premier essai du prototype. Six contre-épreuves par mutation
exécutées et restaurées par empreinte : `>= c` → `> c`, rétention `<=`, diamètre sur
les seules bornes, lissage à travers les trous, `v_z` signée — chacune rougit le test
attendu ; seuil d'économie au minimum des conventions — `qualify` lève dès la
collecte. Partition d'une trace synthétique de 77 000 enregistrements : 4,6 s.
Contrats existants, défauts de `0008` et lignes existantes du backlog inchangés ;
aucune donnée personnelle, toutes les fixtures inventées.
Conclusion : `just check` vert avant chacun des huit commits, 939 tests à la fin.
Correctifs de relecture : tests P1 à P10, message d'erreur du manifeste (P11) ;
959 tests.
Rangé dans `src/mountain_perf/schemas/{outing,trace,clock}.py`,
`src/mountain_perf/gpx/trace_reader.py`, `src/mountain_perf/backtest/`,
`tests/test_{schemas_outing,schemas_trace,schemas_clock,gpx_trace_reader}.py`,
`tests/test_backtest_*.py`, `tests/fixtures/{outings,traces}.py`,
`tests/fixtures/trace_troncons.gpx`, `tests/fixtures/manifeste/`,
`docs/decisions/0010`, branche `m4a/donnees-horloges`.

### 2026-09-20 · M3 — Moteur de projection v0
Tranche verticale fermée : `mperf project trace.gpx --curve courbe.csv` produit un
tableau de temps de passage. Lecture d'un CSV de courbe et de son compagnon
`<stem>.meta.json` obligatoire (`curve_io`), modèle d'allure à deux régimes
(`pace`), moteur du `RouteProfile` à la `Projection` avec diagnostics (`engine`),
`format_duration`, sous-commande `project` (rapport ou `--csv`). Décisions D2 à D8
consignées dans `docs/decisions/0009`.
Deux points tranchés en cours de route, hors brief révision 4 : `PaceCurve.sport`
n'avait aucune source — il devient une clé **obligatoire** du compagnon, valeurs
`foot`/`ski_touring`/`mtb`, inconnue refusée en nommant les valeurs admises ; et le
tableau du § 5.6 ne peut pas passer par un GPX — mesuré, `haversine_m` rend
599,999 999 999 7 m sur un méridien de sept points à 100 m, et des pentes à
0,100 000 000 000 3. L'écriture CSV est donc extraite dans `write_passages_csv`,
testée cellule par cellule sur le profil synthétique, le bout en bout restant sur
`mini_11.gpx`. Aucune tolérance du brief élargie.
Valeurs du § 5 reproduites : 540 s exact, 675 s exact à effort 0,8, 370/3 à
1,4e-14, 1250/3 exact, 200 m / 300 s hors support. Seul écart, signalé et non
absorbé : `p(−5 %)` tombe à 1 ulp de `11/30` (5,6e-17), qui n'est pas représentable
en binaire — les allures sont comparées à 1e-12 absolu, trois ordres de grandeur
sous la tolérance des temps du brief.
Deux contre-épreuves exécutées en copie restaurée par empreinte : remplacer la
règle 3 de sélection du support par un filtre plat `time_min >= seuil` fait rougir
trois tests (support retenu [−40 %, +40 %] au lieu de [−20 %, +20 %]) ; écrire
`arrival_s` dans `segment_duration_s` ne fait rougir que la dernière ligne du CSV,
exactement le mode d'échec que le § 5.6 annonce.
Contrats `schemas/` inchangés, aucune dépendance ajoutée, défauts `grid_step_m = 50`
et `smoothing_window_m = 150` inchangés, aucune ligne existante de `BACKLOG.md`
cochée. Aucun accès aux données personnelles : toutes les fixtures sont inventées.
Conclusion : `just check` vert avant chacun des six commits, 523 tests à la fin.
Rangé dans `src/mountain_perf/model/`, `src/mountain_perf/{units,cli}.py`,
`tests/{test_model_*,test_cli_project}.py`, `tests/fixtures/{courbe_synthetique.csv,
courbe_synthetique.meta.json,curves.py,projection.py}`, `docs/decisions/0009`,
branche `m3/moteur-projection`.

### 2026-09-19 · Calage GPX post-M2 — maintien des défauts provisoires
Exploration sur des parcours réels de reliefs différents : répétitions
d'activités et tracés préparés, pas fixé à 50 m, fenêtres de lissage demandées
de 0, 150 et 250 m. Comparaison de l'étendue du D+ entre activités et de l'écart
du préparé à leur médiane, avec tolérances définies avant les essais, complétée
par l'examen des profils. Calculs au M2 `fe07c4020cb356b59fe5f37ff05bcd3aee72cc58`.
Aucun réglage testé ne satisfait tous les groupes ; un lissage plus fort peut
rapprocher les totaux tout en effaçant de petites formes du relief.
Décision acceptée : conserver `grid_step_m = 50` et `smoothing_window_m = 150`
comme provisoires, et différer leur validation générale. Pas de référence
altimétrique terrain ni d'étude de sensibilité au pas ; ces observations
ne valident pas les temps de projection. La préparation M3 peut poursuivre
avec ce statut explicite. Aucun changement de code ou de défaut.
Détail conservé hors dépôt dans le dossier de conception :
`11_CALAGE_GPX_POST_M2.md`, `11_CALAGE_Q2.md` et `resultat/11_LISEZ_MOI.md`.
La ligne de suivi M2/M3 du backlog demeure ouverte pour la validation différée.

### 2026-09-17 · M2 — Couverture A1/A2 après arbitrage A
Reprise de la PR #5 à `873f9f10756008c076cd96d7edb568fd5d6700ec`, tête locale
et distante inchangée depuis la relecture C. Deux tests ajoutés uniquement dans
`tests/test_gpx_profile.py` : A1 vérifie le passage au seuil exact de 3 m sur le
montage équatorial prescrit ; A2 exige la grille exacte `(0.0, 50.0, 75.0)` pour
`L = 75.0`, `h = 50.0`, en conservant les tests de bornes existants.
Preuves ciblées exécutées séparément dans deux copies jetables : chaque nouveau
test passe sur le code non muté (1 test vert), puis échoue sous sa mutation.
M09 (`<=` → `<` au filtre maximal) donne zéro passage au lieu d'un ; M10
(`<` → `<=` au reste de grille) donne `(0.0, 75.0)` au lieu des trois points.
Chaque source a été restaurée à l'identique avant suppression de la copie.
Aucune autre campagne de mutations ; aucun changement permanent de calcul,
de contrat, de fixture partagée, de dépendance ou de décision.
Conclusion : `just check` vert avant chacun des deux commits, 425 puis 426 tests,
avec lint, formatage et mypy strict verts. Rangé dans `tests/test_gpx_profile.py`
et cette entrée, branche `m2/gpx-profil`, PR #5 ; revue GitHub finale et fusion
laissées à rdw selon l'arbitrage A.

### 2026-09-17 · M2 — GPX → profil
Lecture GPX 1.0/1.1/sans namespace, dédoublonnage conservant le premier point,
distance haversine horizontale, grille puis lissage, résolution des lieux nommés
et commande `mperf profile` (texte/CSV). Reprise du plan en six commits avec les
corrections arbitrées du brief révision 5 : candidats lus sur `t`, diagnostics
issus de `profile.py`, erreurs numériques converties en `GpxError`.
Contrats M1 et dépendances inchangés ; aucun accès aux données personnelles.
Vérifications exécutées dans cette session : `just check` avant chaque commit ;
oracle 120 m et `40(1+√2)` m avec comparaison des altitudes ; subdivision avec
lissage à 1e-9 m ; décimation à 1 % ; résolution de la sucette, des lacets et de
l'aller-retour avant/après subdivision ; tests de propriété avec lieux proches.
La commande réelle sur `mini_11.gpx` affiche 1 000 m, 21 points, D+ 44 m lissé
et 50 m brut ; dernière cellule `grade` du CSV vide. `just dictionary` ne change
pas le dictionnaire. Pas de seuil modifié, de test désactivé ni de dérogation
Hypothesis. Les commits lecture, profil et résolution dépassent 300 lignes avec
leurs tests et fixtures (377, 500 et 376 lignes modifiées), signalé en session.
Conclusion : `just check` vert (424 tests). Rangé dans `src/mountain_perf/gpx/`,
`src/mountain_perf/cli.py`, `tests/test_gpx_*.py`, `tests/test_cli_profile.py`,
`tests/fixtures/mini_*.gpx`, `tests/fixtures/synthetic_routes.py`,
`docs/decisions/0008-geometrie-et-lissage.md`, branche `m2/gpx-profil`.
Les suites hors périmètre sont inscrites au backlog ; livraison en PR, sans fusion.

### 2026-09-14 · M1b — Contrats de la performance
Contrats du côté athlète et de la sortie, sans E/S ni algorithme de modélisation.
`Activity` (référence son flux, deux durées pour un résidu attribuable),
`TrackPointStream` (distance croissante au sens large, 1 point suffit),
`CurveProvenance`/`PaceCurve` (provenance et `sample_count` portés par la courbe),
`Passage`/`Segment`/`Projection` (segments en propriété, premier passage à 0 et
dernier en fin de profil, `departure[i] ≤ arrival[i+1]`, mouvement monotone et
borné par le temps écoulé), `TimingConvention`/`ObservedPassage`/`ReferencePerformance`
(convention par passage, `UNKNOWN` légitime). Décidé en cours de route : D+/D−/altitudes
de segment avec **altitude linéaire entre points de grille** (l'hypothèse de
`RouteProfile.grade`) ; invariant central sommé sur les arrêts **intérieurs** ; fixture
hors grille à 1 500 m comme seul oracle chiffré de l'interpolation. **Écart au brief** :
`utc_offset_s` n'est pas un champ mais une propriété lue sur le fuseau de
`start_time`, stocké dans son fuseau à décalage fixe — normaliser en UTC puis recouper
un champ parallèle n'était pas idempotent (`replace` levait). 0006 amendée, 0005 écrite.
`require_aware` renvoie désormais le décalage. Trois lignes de backlog.
Conclusion : `just check` vert (346 tests). `src/` ≈ 400 lignes hors docstrings, assumé comme
au M1a. Rangé dans `src/mountain_perf/schemas/{activity,curve,projection,reference}.py`,
`tests/`, `tests/fixtures/performance.py`, `docs/decisions/0005-…`, branche
`m1b/contrats-performance`.

### 2026-09-13 · M1a — Contrats du tracé
Contrats du socle et du tracé, sans E/S ni algorithme. `validation.py` :
`ContractError` et vérifications génériques (dont `require_finite` sur tout flottant
et `require_immutable_sequence`, qui refuse une `list` plutôt que de la copier).
Paquet `schemas/` : `Sport`, `QualityFlag` (trois valeurs définies, aucun détecteur),
`SourceRef` (nom de fichier jamais chemin, sha256, instant normalisé UTC),
`ParameterSpec`/`ParameterSet` (complété par les défauts, table en lecture seule),
`NamedPoint`, `Route`, `ResolvedPoint`, `RouteProfile` — pente et cumuls D+/D− en
propriétés, un même lieu résolu deux fois autorisé et testé (fixture « sucette »,
Source traversée à 1 km et 5 km). Stratégies Hypothesis réutilisables dans
`tests/strategies.py`. Dictionnaire de données généré depuis les docstrings
(`just dictionary`), avec un test qui rougit si le fichier commité est périmé
(contre-épreuve faite) ; annotations rendues depuis les chaînes sources pour ne pas
dépendre de la version de Python. Membres d'enum décrits dans des `Mapping` voisins
(Python jette les docstrings de membres). Décisions 0003, 0004, 0006, 0007 ; 0005
laissée libre. mypy : racines `src`/`tests` explicites (`fixtures/routes.py` était vu
sous deux noms).
Conclusion : `just check` vert (178 tests). Code de `src/` ≈ 510 lignes hors
docstrings, au-dessus du seuil de 300 — signalé dans la PR. Rangé dans
`src/mountain_perf/{validation.py,schemas/}`, `tests/`, `scripts/`,
`docs/DICTIONNAIRE_DONNEES.md`, `docs/decisions/`, branche `m1a/contrats-trace`.

### 2026-09-13 · Ménage post-M0
Sans logique métier. Ruff : `allowed-confusables = × − ’ … –` avec un commentaire
qui dit pourquoi RUF001-003 restent actives (homoglyphes) ; le `×` du docstring
de `units` et le `−` d'un commentaire de `test_units`, retirés au M0 pour faire
passer le lint, sont remis. Contre-épreuve : une espace insécable dans une chaîne
est toujours refusée. `CLAUDE.md` règle 8 : convention de titre de PR
`M<n> — <nom du jalon>`. `BACKLOG.md` : cinq lignes ajoutées (README « Méthode »,
signature SSH, hook `PreToolUse` sur le dossier de données, worktree M6a/M6b,
skill de la boucle effet → backtest), protection de `main` cochée.
Vérifié : `.claude/settings.local.json` n'est pas suivi par git, rien à ignorer.
Environnement : le certificat intercepté se contourne avec `UV_SYSTEM_CERTS=1`
(drapeau `--system-certs`), désormais posée au niveau utilisateur — Claude
Desktop doit être relancé complètement pour la voir. Après déplacement du dossier
du projet, les lanceurs du `.venv` (`mypy.exe`) gardaient l'ancien chemin :
`uv sync --locked --reinstall` les régénère.
Conclusion : `just check` vert (32 tests) à chaque commit. Rangé dans
`pyproject.toml`, `CLAUDE.md`, `BACKLOG.md`, branche `chore/menage-post-m0`.

### 2026-09-12 · M0 — Fondations
Socle technique posé, sans logique métier : `pyproject.toml` en src-layout géré
par uv (Python 3.12+, aucune dépendance de calcul), ruff + mypy strict, `justfile`
(`check` = lint + types + tests, une commande par ligne pour qu'aucun échec ne
soit masqué), CI GitHub Actions qui installe uv et just puis lance `just check`
sur machine vierge. Module `config.data_dir()` qui lit `MPA_DATA_DIR` et échoue
avec la marche à suivre. Module `units` (m/s interne, conversions km/h et allure,
vitesse verticale signée, `format_pace`, `format_vam`) avec tests par l'exemple et
propriétés hypothesis. Règle posée : le calcul est strict, l'affichage ne plante
jamais.
Décision affinée en passant : `vam_mh` → `vertical_speed_ms` signée, convention
`grade = Δalt / distance horizontale` avec `speed_ms` horizontale (0002, CLAUDE.md).
Conclusion : `just check` vert (32 tests), mypy strict silencieux sur `src/`.
Rangé dans `src/mountain_perf/{config,units}.py`, `tests/`, `justfile`,
`.github/workflows/ci.yml`, branche `m0/fondations`.
