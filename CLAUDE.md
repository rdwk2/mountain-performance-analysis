# mountain-performance-analysis

Analyse de données de sport de montagne et modélisation de la performance.

**Premier outil (v1)** : projeter les temps de passage sur un tracé GPX à partir de
la courbe allure↔pente personnelle de l'athlète, et valider ces projections contre
des performances réelles.

**Piste analyse** (jalons `AN<n>`) : analyser les données d'entraînement, de
récupération et de sommeil de l'athlète, des tableaux de bord jusqu'à
l'apprentissage automatique (`docs/analyse/`).

Python. Usage personnel d'abord, projet portfolio ensuite. Le repo est public.

---

## Règles dures — non négociables

1. **Aucune donnée personnelle dans le repo.**
   Pas de JSON/FIT Garmin, pas de CSV d'activités, pas de GPX de courses, pas
   d'identifiants, pas de tokens. Rien, tiré des données réelles, qui date ou situe
   l'athlète : aucune date, aucun lieu ni nom de parcours, aucune valeur par sortie,
   aucune valeur de santé, nulle part dans le repo (code, documentation, `JOURNAL`,
   `BACKLOG`), ni dans les messages de commit et les descriptions de PR.
   Un agrégat d'un protocole scellé (les erreurs du backtest par jeu, avec leur
   effectif, même d'une seule sortie : une erreur du modèle ne date ni ne situe
   l'athlète) peut y figurer ; la piste analyse n'y met aucun chiffre tiré des
   données (`docs/analyse/CHARTE.md`). Tout le reste vit hors du repo, dans le dossier
   pointé par la variable d'environnement `MPA_DATA_DIR`.
   Les tests n'utilisent **que** les fixtures synthétiques de `tests/fixtures/`,
   qui sont minuscules, inventées, et commitées. Les tests de la démo construisent
   aussi, dans un dossier temporaire, des données entièrement synthétiques ; `demo/`
   (ignoré par git) en reçoit de même, construites à la demande par `mperf demo`, dont
   les nombres sont inventés, ou d'ordre de grandeur courant, et jamais tirés des
   données de l'athlète (ni valeur, ni loi, ni ordre de grandeur) ni d'un jeu externe
   (`docs/decisions/0022`). Claude Code ne lit ni n'écrit rien
   sous `MPA_DATA_DIR` : le hook de `.claude/settings.json` le refuse, et les
   commandes sur les données réelles (`just ingest`, `just process`, `just q1`,
   `just q2`, `just backtest`, `just curve`, `just project`, `mperf project … --at`, `just ui`,
   et `streamlit run`, que le hook refuse aussi) sont lancées par l'humain. `just demo`
   aussi, que le hook refuse. Le hook trouve le dossier des données dans
   l'environnement, sinon dans le `.env` à la racine du projet : dans une copie de
   travail qui n'a ni l'un ni l'autre (un worktree git, par exemple), il ne le connaît
   pas : il refuse encore les commandes nommées ci-dessus et celles qui nomment
   `MPA_DATA_DIR`, mais plus celles qui nomment le dossier par son chemin, ni les
   outils de fichiers et de recherche (`Read`, `Write`, `Edit`, `Glob`, `Grep`…) ; la
   règle tient quand même.

2. **`just check` doit être vert sur la tête d'une PR.**
   Avant chaque commit : `uv run ruff check .`, `uv run ruff format --check .`,
   `uv run mypy` et la suite ciblée que donne le brief (sans brief, les tests des
   fichiers touchés), tout vert. Avant le dernier commit livré à la relecture, puis
   avant le dernier de chaque série de correctifs : le `just check` complet, une fois,
   sous Windows si tu y travailles (la CI, sous Linux, ne voit pas les écarts propres
   à Windows) ; s'il rougit, un commit `fix:` de plus, puis `just check` à nouveau,
   jusqu'à une tête verte. La CI le rejoue sur la tête, et la PR est fusionnée en
   « Squash and merge ». Un brief qui allège ces vérifications le dit.
   Si tu n'arrives pas à les rendre vertes, tu t'arrêtes et tu le dis. Tu ne
   contournes pas (pas de `# type: ignore` posé pour faire taire, pas de test
   désactivé) sans le signaler explicitement et en donner la raison.

3. **Tu ne fais que ce qui est demandé.**
   Toute autre idée, amélioration, refactoring ou bug repéré en passant va dans
   `BACKLOG.md` — une ligne, et rien d'autre. Tu ne l'implémentes pas.

4. **Toute logique de calcul a un test.** Un calcul sans test n'est pas fini.
   Pour la modélisation, privilégier les **tests de propriété** (invariants,
   monotonie, comportement aux limites) aux seuls tests par l'exemple.

5. **Pas de nouvelle dépendance sans accord.**
   Tu la proposes, avec la raison et ce que ça coûterait de s'en passer, et tu
   attends. Une dépendance ajoutée en douce est un bug.

6. **`data/raw/` est immuable.**
   On ne modifie jamais un fichier brut. Tout ce qui est en aval doit être
   entièrement régénérable à partir de `raw/`. Si un parsing est faux, on
   re-parse — on ne re-télécharge pas.

7. **Pas de logique métier dans l'interface, ni dans un notebook.**
   L'UI et les notebooks appellent la bibliothèque. S'ils calculent quelque chose,
   c'est que ça manque dans `src/`. Un notebook peut calculer pour explorer, mais ce
   calcul est jetable : **tout chiffre rapporté** (compte rendu, décision, tableau de
   bord, journal des essais, moteur) vient d'une fonction testée de `src/`. Les
   notebooks sont des fichiers marimo (`.py`, sans sortie) qui ne lisent que
   `processed/` et la configuration, jamais `raw/` (`docs/decisions/0012`).

8. **Jamais de commit direct sur `main`.**
   Une tâche = une branche (`<jalon>/<sujet>`, ex. `m2/gpx-profil`, `an1/ingestion` ;
   `docs/<sujet>` hors chantier)
   = une pull request. La PR est le moment de revue : c'est là que le diff se relit,
   avec la CI verte à côté. Messages de commit préfixés : `feat:` `fix:` `docs:`
   `test:` `refactor:` `build:` `ci:`.
   Titre de PR : `M<n>-<k>` ou `AN<n>-<k>`, puis son objet (ex. `M6a-1 — …`,
   `M8-1 — …`, `AN4-1 — …`). M0 à M4 sont des étapes closes ; M5 à M9 sont des
   chantiers ouverts, qui ne se ferment pas tant que le modèle s'améliore : chaque PR
   d'un chantier y prend le numéro suivant. La piste analyse titre de même ses PR
   `AN<n>-<k>` (une lettre suit `<k>` quand une PR se coupe en deux : `AN4-2a`) ;
   ses jalons `AN<n>`, eux, se ferment. L'origine glissante est rattachée à M6b :
   OG-1 à OG-3 gardent leurs noms, la suite se titre `M6b-…` ; les titres d'avant
   (`M4b-5`, `OG-UI`…) restent tels quels dans l'historique. Une PR de documents
   hors chantier : `docs — …`. Les jalons `M` sont ceux du moteur de prédiction, les
   jalons `AN` ceux de la piste analyse (`docs/ROADMAP.md`). Avec
   « Squash and merge », ce titre devient le message du commit sur `main` : la
   liste des PR est donc la table des matières du projet.

---

## Ce qui appartient à l'humain

Ces décisions ne sont **jamais** prises sans accord explicite. Si l'une se présente
en cours de tâche, tu t'arrêtes et tu demandes :

- l'**architecture** : quelles briques existent, quels contrats entre elles
- le **modèle mathématique** : les équations, les hypothèses et leur justification
- la **métrique d'erreur** et le **protocole de validation** (dont le découpage
  entraînement / test)
- tout ce qui touche aux **données personnelles** de l'athlète

⚠️ **Fuite de données** : calibrer des paramètres sur une course puis rapporter
l'erreur sur cette même course ne veut rien dire. Tout backtest doit expliciter
sur quoi il a été calibré et sur quoi il est évalué. Si une tâche te conduit à
mélanger les deux, tu t'arrêtes et tu le signales.

---

## Méthode de travail

- **Mode plan avant toute tâche non triviale.** Tu proposes le plan, j'y réponds,
  et seulement ensuite tu écris du code.
- **Une tâche = un périmètre borné + un critère d'acceptation vérifiable.**
  Si le critère d'acceptation n'est pas clair, tu le demandes avant de commencer.
- **Petits commits, un concept chacun.** La taille d'une PR, c'est son brief qui la
  fixe, pas un nombre de lignes de diff.
- **Jamais de fin de session sur du cassé non commité.**
- **Une entrée dans `docs/JOURNAL.md`** à la fin de chaque session de travail :
  date, ce qui a été fait, la conclusion, où c'est rangé.
- **Le README, `CONTRIBUTING.md`, `docs/README.md` et `docs/commandes/` décrivent
  `main`** : une PR qui rend une de leurs phrases fausse la corrige.
- **Une décision structurante = un fichier dans `docs/decisions/`** (voir le
  template `0000-template.md`).

---

## Commandes

```bash
just check      # lint + types + tests  ← LA commande. Vert = le projet va bien.
just test       # pytest seul
just lint       # ruff
just fmt        # formatage
just dictionary # régénère docs/DICTIONNAIRE_DONNEES.md depuis les docstrings
just backtest courbe.csv  # backtest enregistré des cinq modèles, rapport D15 (M4b-5, M4c-2) ; MPA_DATA_DIR/reference/
just backtest courbe.csv --sensitivity  # puis la sensibilité D13, enregistrée, rapport sensibilite-<n>.txt (M4d-3)
just backtest-rolling 28,56,all --covered-threshold … --coverage-tolerance …  # le backtest glissant (OG-2), lancé par l'humain
just ingest     # raw/garmin/ et raw/strava/ → interim/activities/ et interim/days/, extra ingest (AN1-1, AN2-0, AN2-1, AN1-3) ; MPA_DATA_DIR
just process    # raw/ → interim/ → processed/ : ingest, puis mperf tables, extras ingest et analyse (AN1-2b)
just q1         # processed/ → resultats/Q1/<date>_<empreinte>/ : la figure de Q1, extra analyse (AN1-2c)
just q2 puissance --processus 8  # processed/ → resultats/Q2/puissance/ : la puissance de Q2, avant toute estimation (AN3-3b)
just q2         # processed/ → resultats/Q2/<date>_<empreinte>/ et resultats/essais.jsonl : les 24 essais de Q2 (AN3-3b)
just curve nom --from AAAA-MM-JJ --to AAAA-MM-JJ --athlete x  # une courbe allure↔pente depuis interim/ (M6b-1) ; MPA_DATA_DIR/reference/<nom>.csv
just curve nom --at AAAA-MM-JJ --athlete x  # la courbe de la règle à l'origine (OG-1)
just project course.gpx --at AAAA-MM-JJ  # la projection avec la courbe à l'origine d'une course (OG-UI) ; préparé de MPA_DATA_DIR/routes/
just ui         # l'interface (M5, AN2-3) : appli Streamlit locale sur MPA_DATA_DIR, extras tableau et analyse
just demo polyvalente  # les profils de démo (M5-3) : construit demo/<personnage>/, puis l'interface dessus
uv run mperf profile tests/fixtures/mini_11.gpx  # compte-rendu GPX (M2), --csv pour la grille
uv run mperf project tests/fixtures/mini_11.gpx --curve tests/fixtures/courbe_synthetique.csv  # temps de passage (M3)
uv run mperf match tests/fixtures/appariement_reference.gpx tests/fixtures/appariement_trace_x01.gpx  # points de score (M4a-2a)
# mperf match, sections 5 à 9 (M4a-2b) : segments, couverture, préfixe, horloges, épisodes
# mperf match, section 10 (M4a-3) : passages nommés, événements, attribution des arrêts
uv run mperf match tests/fixtures/appariement_reference.gpx tests/fixtures/appariement_trace_x01.gpx --curve tests/fixtures/courbe_synthetique.csv  # scores de v0 brut, sections 11 à 13 (M4b-2)
```

---

## Structure

```
src/mountain_perf/     le code de la bibliothèque
  validation.py        vérifications partagées des contrats, ContractError (M1)
  codec.py             écriture canonique des contrats en JSON et enveloppe des documents,
                       commune au moteur et à la piste analyse (M4b-4, AN1-0)
  series.py            trous, blocs, lissage par bloc, d_r ; commun au moteur et à la piste
                       analyse (M4a, AN1-2a)
  clocks.py            fenêtres, qualification, confirmation, partition M/S/U, horloges
                       cumulées, totaux, épisodes ; commun au moteur et à la piste analyse
                       (M4a, AN1-2a)
  gitstate.py          état git du code exécuté (commit, arbre modifié) ; commun au
                       moteur et à la piste analyse (M4b-5, AN1-2c)
  controls.py          contrôles de l'interface générés depuis les specs (M5)
  data_files.py        fichiers de l'interface : lister, ajouter dans routes/ et sorties/ (M5)
  runs.py              enchaînements de `mperf project` et `mperf match`, communs à
                       mperf et à l'interface, et le chargement du corpus de la règle
                       à l'origine ; importe les seuls modules purs de `backtest/`
                       (M5), `estimation/origin.py` et `ingest/interim.py` (OG-1) ;
                       les sources de courbe des pages et de `mperf project --at`
                       (OG-UI)
  reports.py           textes de mperf profile et project, communs (M5) ; les lignes
                       de l'origine et les avertissements (OG-UI)
  outing_views.py      ce que la page sortie affiche d'une sortie : tracé suivi,
                       effort effectif, écarts ; libellés communs avec mperf match
                       (M5-2)
  schemas/             les contrats de données (M1) — aucune E/S, aucun algorithme
    common.py          Sport, QualityFlag, SourceRef, plages physiques
    parameters.py      ParameterSpec, ParameterSet ; ParameterDisplay (M5)
    route.py           PointKind, NamedPoint, Route, ResolvedPoint, RouteProfile
    activity.py        Activity, TrackPointStream (M1b)
    curve.py           PaceCurve, CurveProvenance (M1b)
    projection.py      Passage, Segment, Projection (M1b)
    reference.py       TimingConvention, ObservedPassage, ReferencePerformance (M1b)
    outing.py          sorties, artefacts, rétention, performance, statuts (M4a)
    trace.py           RecordedTrace, trace réalisée lue sans rien de dérivé (M4a)
    clock.py           conventions, horloges, partition M/S/U, totaux, épisodes (M4a)
    matching.py        PointStatus, ScorePointObservation : points de score (M4a-2a) ;
                       segments, Coverage, AdmittedTotals, MatchResult (M4a-2b) ;
                       PassageObservation, EpisodeAttribution, PassageMatchResult (M4a-3)
    metrics.py         MetricValue, ClassMetrics, SupportMetrics, PositiveTimeDiagnostic,
                       LogRatioEnvelope, PassageErrors, TargetMember, UsageTarget (M4b-1)
    scoring.py         Scenario, AdmittedSegment, ObservedPoint, OutingObservation,
                       ModelForecast, ClockScores, ScenarioScores, OutingScores :
                       observation, prévision, scores d'une sortie (M4b-2)
    repeatability.py   TwoWayFit, RepeatabilityDay, ClassFit, ClassScore, FoldScores,
                       ClockReference, RepeatabilityReference : référence de
                       répétabilité (M4b-3)
    registry.py        EventKind, Declaration, Result, Failure, RegistryEvent,
                       RegistryLog, TrialCounts… : registre des expériences (M4b-4) ;
                       formats 3 (M4c-3), 4 (M4d-2) et 5 (M4d-3)
    calibration.py     ModelKind, CalibrationPopulation, ModelCalibration,
                       CalibratedScenarioScores, CalibratedPerformance… : calage des
                       modèles de référence (M4c-1) ; candidat calé (M4c-3)
    admission.py       contrats du document d'admission (M4c-3)
    drift.py           contrats du diagnostic de longue course, non stockés (M4d-1)
    bands.py           contrats des fourchettes, stockés au registre au format 4 (M4d-2)
    sensitivity.py     contrats de la sensibilité, stockés au registre au format 5 (M4d-3)
    interim.py         IndexedActivity, ActivityIndex, ActivityRecording et ses canaux,
                       IngestionReport : contrats d'interim/activities/ (AN1-1) ;
                       plusieurs exports : ExportReport, RetiredActivity,
                       IndexDifference (AN2-0)
    days.py            DayRecord (le document d'un jour : fenêtre, état, nuit, siestes,
                       valeurs, séries, Training Readiness), TrainingStatusHistory et
                       ses blocs, DaysReport et ses comptes : contrats d'interim/days/
                       (AN2-1, 0018)
    processed.py       ClimbRow, ClimbVariantRow, ActivityRow, ProcessedProvenance,
                       drapeaux, régimes, strates : contrats des tables de processed/
                       (AN1-2b, AN1-2c) ; DayRow, DayRowState, JournalEventType,
                       NormalAbsence, AdmissionRefusal, et les champs neufs de la
                       provenance : la table jours (AN2-2, 0019)
    _dictionary.py     rendu du dictionnaire de données depuis les docstrings
  gpx/                 lecture GPX, profil, grille de pente (M2)
    geo.py             haversine 2D, polyligne dédoublonnée, projection point-segment
    reader.py          read_gpx, GpxReadResult, GpxError
    trace_reader.py    read_trace, TraceError : trace réalisée horodatée (M4a)
    profile.py         paramètres, grille, lissage, passages et diagnostics de calcul
  model/               le moteur de projection (M3, puis M6a, M7) ; ProjectedTimeline,
                       la chronologie projetée d'un profil (M4b-2)
    baselines.py       vitesse constante, Naismith, Tobler : allures et chronologies
                       des baselines de 0010 D9.1 (M4c-1)
    curve_io.py        lecture du fichier de courbe (M3), en-tête étendu et
                       écriture (M6b)
    export.py          export CSV des passages (M3, M5)
    views.py           ce que l'interface affiche d'une projection : passages, vitesses,
                       heures (M5)
  estimation/          estimation de la courbe personnelle depuis `interim/` (M6b,
                       `0017`) ; Python pur, n'importe ni `analyse/` ni `backtest/`
    intervals.py       les intervalles d'une activité : grille du profil, temps
                       M/S/U sous θc, plafond, FC décalée ; l'intégrale de la FC d'une
                       fenêtre, commune avec la piste analyse (AN3-1a)
    curve.py           tranches, valeurs (a) et (b), niveau, forme, comptes ; lignes
                       du fichier et document du compagnon
    origin.py          la règle à l'origine : fins, corpus, sélection, issue, compagnon
                       (OG-1) ; le cache des intervalles (OG-UI)
    decision.py        la décision de F et la borne basse, écrites une fois (OG-2)
    levels.py          l'ajustement joint des niveaux et l'écart récent de la règle en
                       couches (M6b-3, `0025`)
  backtest/            évaluation contre des performances réelles (M4)
    calendar.py        jour civil à Paris, origine o_j, disponibilité (M4a)
    manifest.py        load_manifest, ManifestReadResult, ManifestError (M4a)
    outings.py         sorties retenues, domaine, performances (M4a)
    series.py          réexport de mountain_perf.series (AN1-2a)
    clocks.py          réexport de mountain_perf.clocks (AN1-2a)
    geometry.py        géométrie de référence, plan local, repère, projection (M4a-2a)
    matching.py        grille de score, prédicats, franchissements, match_points (M4a-2a)
    segments.py        régimes, admissibilité, couverture, préfixe, totaux admis, match_trace (M4a-2b)
    passages.py        rattachement, recherche, association, chronologie, maintien, observe_passages (M4a-3)
    sensitivity.py     les 19 configurations de sensibilité, déclarées (M4a-2b) ;
                       comparaisons, réserves, qualification : fonctions pures (M4d-3)
    sensitivity_run.py sensibilité enregistrée d'une centrale, paire par paire (M4d-3)
    metrics.py         seuil, prédicats, métriques du support, diagnostic, enveloppes, C_k,
                       K par défaut, q_usage : métriques D7, fonctions pures (M4b-1)
    scoring.py         observe_outing, usage_forecast, control_forecast, score_scenario,
                       score_outing, report_clocks, v0_scores : scores de v0 brut (M4b-2) ;
                       clock_scores, realized_profile (M4c-1)
    repeatability.py   two_way_fit, contraction_rate, repeatability_reference : référence
                       D8 d'un parcours (M4b-3)
    codec.py           documents du registre : types, premier format, écriture et relecture
                       par le codec commun (M4b-4, AN1-0) ; formats 3 (M4c-3), 4 (M4d-2)
                       et 5 (M4d-3)
    registry.py        journal, documents, ajout, relecture, comptage des essais (M4b-4) ;
                       format 2, accord des modèles déclarés et des références D8 (M4c-2) ;
                       format 3 (M4c-3) ; format 4, accord des fourchettes (M4d-2) ;
                       format 5, accord de la sensibilité (M4d-3)
    execution.py       git (depuis gitstate.py, AN1-2c), domaine, déclaration, exécution
                       enregistrée de just backtest (M4b-5) ;
                       cinq modèles et leur calage, calcul avant le RÉSULTAT (M4c-2) ;
                       observation partagée (M4c-3) ; fourchettes (M4d-2) ; tracé et
                       évaluation séparés, pour la sensibilité (M4d-3)
    report.py          valeurs du rapport D15, fonctions pures (M4b-5) ; sensibilité (M4d-3)
    calibration.py     baseline_scores, calibration_population, calibrate,
                       calibrated_scores, calibrate_performances : calage D9 (M4c-1) ;
                       candidat calé (M4c-3)
    admission.py       règle d'admission D10, fonctions pures (M4c-3)
    experiment.py      expérience d'admission enregistrée, par API (M4c-3) ; scores et
                       entrées de l'admission, repris par la sensibilité (M4d-3)
    drift.py           diagnostic de longue course D12 : SVD de Jacobi, pente
                       descriptive, retraits, cumuls, fonctions pures (M4d-1)
    bands.py           fourchettes D11 : réservoir, résidus, quantiles, bornes, score
                       d'intervalle, couverture, médiane, fonctions pures (M4d-2)
    correspondence.py  activity_refs : les trois contrôles de correspondance (OG-2)
    rolling.py         le backtest glissant : préparation, figement, parts, évaluation (OG-2)
    student_t.py       la table des quantiles de Student, recopiée (OG-2)
  ingest/              ingestion Garmin et Strava, `raw/garmin/` et `raw/strava/` →
                       `interim/` (piste analyse, AN1-1 ; M6b ; AN1-3) ; seul `fit.py`
                       importe l'extra `ingest` (`0011`, `0013`)
    types.py           SOURCE_TYPE_SPORTS : types de la source → Sport
    views.py           activity_view, stream_view : vues Activity et TrackPointStream ;
                       `trace_view`, la trace du moteur, commune avec la piste
                       analyse (M6b)
    interim.py         documents d'interim/ : écriture et relecture par le codec commun ;
                       interim/days/ : write_days, read_days, read_training_status,
                       read_days_report (AN2-1) ; l'empreinte des octets lus (OG-1)
    index.py           read_index : l'index d'un export
    strava.py          lecteur d'un export Strava (AN1-3) ; n'importe ni fit ni export
    fit.py             read_fit : le lecteur FIT, lecture stricte ; read_fit_detailed :
                       la lecture tolérante bornée, des seuls FIT Strava (AN1-3)
    families.py        read_family : un fichier d'une famille journalière, depuis ses
                       octets ; plages, codes, descripteurs de colonnes (AN2-1)
    days.py            load_export_days, build_days : les familles de tous les exports
                       → les documents des jours ; export de référence, emprunts, écarts
                       entre exports, Training Status, rapport (AN2-1)
    day_views.py       les vues des jours, lues par M7 et par la piste : instant propre,
                       seuils en arguments (AN2-1)
    export.py          ingest_export : les exports de raw/garmin/ et raw/strava/ →
                       interim/activities/ (AN1-1, AN2-0, AN1-3), puis interim/days/
                       (AN2-1)
  analyse/             tables de `processed/`, figures et méthodes statistiques de la
                       piste analyse (AN1) ; Python pur, sauf `parquet.py` (pyarrow),
                       `plot.py` (plotly) et `inference/` (numpy, scipy), seuls
                       importeurs de l'extra `analyse` (`0011`, `0014`, `0015`,
                       `0021`) ; n'importe jamais `backtest/`
    climbs.py          la montée : vue, horloges communes, profil, bornes et gain en
                       temps, horloge du gain, mesures (AN1-2b)
    quality.py         drapeaux, régimes par le gain, strates (AN1-2b)
    stability.py       variantes déclarées, appariement en temps, stabilité (AN1-2b) ;
                       paramètres de chaque variante (AN1-2c)
    athlete.py         table [analyse] d'athlete.toml : V_ref, produits barométriques
                       (AN1-2b) ; table [periodes], les périodes de Q2 (AN3-3b)
    journal.py         lecture de journal.csv, tenu à la main : événements, empreinte,
                       types par jour ; Python pur (AN2-2)
    normals.py         normales, plages, segments, ruptures de rang et de version,
                       jours incertains, normale à cheval, paramètres normal.* ;
                       fonctions pures sur des suites de jours (AN2-2)
    days.py            la ligne de chaque jour : les vues des jours sur une tranche
                       bornée, les validités, l'activité du jour, l'admission, les
                       normales ; seuils days.*, DayDefinition (AN2-2) ; la demi-heure
                       de FC la plus basse du jour (AN3-3a)
    recovery.py        la vue de la page récupération : marques, suites de la normale,
                       étendue, rubans, activité, légende ; Python pur (AN2-3) ; sur
                       les bornes de la Fenêtre (AN4-1)
    window.py          la Fenêtre des pages de la piste : l'étendue des données, les
                       bornes de 28, 56 ou 90 jours, de tout l'historique ou d'une
                       plage, le filtre ; Python pur (AN4-1)
    heart_rate.py      la FC d'une montée : support en mouvement, seconde moitié,
                       fenêtres décalées, par l'intégrale de la FC du moteur ; Python
                       pur (AN3-1a)
    tables.py          interim/activities/ → lignes des tables activites et montees,
                       provenance (AN1-2b) ; table variantes (AN1-2c) ; interim/days/
                       et journal.csv → table jours, son résumé, la provenance
                       étendue (AN2-2) ; la FC décalée des montées (AN3-1a) ; les
                       positions de leurs bornes (AN3-3a)
    parquet.py         écriture et relecture des tables en Parquet (AN1-2b) ; trois
                       tables, mises en place par échange de dossier (AN1-2c) ; quatre
                       tables, dates et instants facultatifs, refus des tables d'avant
                       AN2-2 (AN2-2) ; tables_key, la provenance lue dans les seules
                       métadonnées (AN2-3)
    q1.py              figure de Q1 : points, stabilité des points, flux, changements
                       de montre ; Python pur (AN1-2c)
    results.py         dossier de résultats de Q1 : CSV, provenance, écriture jamais
                       réécrite ; Python pur (AN1-2c) ; relecture des résultats, le
                       dernier, sa comparaison aux tables actuelles (AN2-3)
    plot.py            rendu HTML de la figure de Q1 ; seul importeur de plotly (AN1-2c) ;
                       la figure de Q2 (AN3-3b)
    inference/         outils d'inférence, sans rien de propre à une question ; seul
                       importeur de numpy et de scipy (AN3-1, `0021`) : base.py ;
                       linear.py (MCO, GLS, Student ; blanchiment, p-valeur,
                       AN3-3b) ; reml.py (covariance à trois
                       composantes) ; readings.py (Holm, Bonferroni, lectures) ;
                       autocorrelation.py ; clusters.py (CR2, bootstrap sauvage par
                       grappes ; ddl de Bell-McCaffrey, intervalle CR2, AN4-2a) ;
                       bootstrap.py (paramétrique, résidus, max-t) ;
                       robust.py (Huber) ; spline.py ; power.py (puissance, seuil
                       calibré)
    q2/                le code de Q2, Python pur, sans numpy (AN3-3b, `0023`) :
                       parameters.py (seuils, graine) ; data.py (journées,
                       exclusions, normale de repos) ; routes.py (parcours) ;
                       model.py (budget, étages 1 et 2, inverse, lecture bornée) ;
                       power.py (simulation de puissance) ; trials.py (les 24
                       essais) ; figure.py ; results.py (flux, dossiers, essais.jsonl,
                       relecture)
    ascent/            le modèle de la montée des tableaux de bord, Python pur, sans
                       numpy (AN4-2a, `0024`) : parameters.py ; states.py (états,
                       Unavailable) ; selection.py (montées gardées, motifs) ;
                       references.py (FC, altitude, D+ de référence) ; structure.py
                       (étage 1, en deux temps) ; speed.py (vitesse habituelle τ) ;
                       daily.py (étage 3, le jour) ; window_fit.py (étage 2, la
                       Fenêtre, la tendance, l'échelle, la courbe de G2) ;
                       altitude.py (les tranches d'altitude, AN4-2b) ; view.py (la
                       vue de la page « Montée », AN4-2b)
  ui/                  interface — appelle la bibliothèque, ne calcule rien (M5) ;
                       extra tableau, seul importeur de streamlit (0016)
    app.py             point d'entrée ; PAGES, une ligne par page
    components.py      dossier des données, ajout d'un fichier, contrôles, l'abscisse
                       des figures ; la source de la courbe et le corpus gardé (OG-UI)
    projection.py      la page projection, M5-1 ; la courbe à l'origine, OG-UI
    sortie.py          la page sortie, M5-2 ; la courbe à l'origine, OG-UI
    fenetre.py         la page « La fenêtre », OG-UI
    piste.py           le cache des tables et le contrôle de la Fenêtre, communs aux
                       pages de la piste, AN4-1 ; les réglages de la montée, AN4-2b ;
                       importe analyse dans ses fonctions seulement
    recuperation.py    la page récupération, AN2-3 ; sur la Fenêtre, AN4-1 ; importe
                       analyse dans ses fonctions seulement
    montee.py          la page Montée, AN4-2b ; importe analyse dans ses fonctions
                       seulement
    q1.py              la page Q1 : la dernière figure de just q1, AN2-3
    q2.py              la page Q2 : le dernier résultat de just q2, AN3-5
  demo/                profils de démo (M5-3, 0022) : personnages, parcours, FIT et export
                       Garmin inventés, jours ; constantes.py, tous les nombres ; la
                       construction par les vraies commandes
  cli.py               mperf profile <fichier.gpx>, compte-rendu ou CSV sur stdout ;
                       mperf match <référence.gpx> <trace.gpx>, points de score (M4a-2a),
                       segments, couverture et horloges (M4a-2b), passages (M4a-3) ;
                       --curve, --no-reference : scores de v0 brut (M4b-2) ;
                       mperf backtest <manifeste.json> --curve : backtest enregistré, rapport D15 (M4b-5) ;
                       cinq modèles (M4c-2) ; --sensitivity : sensibilité D13 (M4d-3) ;
                       mperf ingest : raw/garmin/ et raw/strava/ → interim/activities/
                       (AN1-1, AN2-0, AN1-3) et interim/days/ (AN2-1) ;
                       mperf tables : interim/activities/ → processed/ (AN1-2b) ;
                       interim/days/ et journal.csv → jours, son résumé (AN2-2) ;
                       mperf q1 : processed/ → resultats/Q1/ (AN1-2c) ;
                       mperf q2 [puissance] : processed/ → resultats/Q2/ (AN3-3b) ;
                       mperf curve <nom> : interim/ → reference/<nom>.csv (M6b) ;
                       --at : la règle à l'origine (OG-1) ;
                       mperf demo <personnage> : demo/<personnage>/, --interface (M5-3)
tests/
  conftest.py          MPA_DATA_DIR sur un dossier temporaire neuf pour chaque test (M4c-1)
  strategies.py        stratégies Hypothesis des contrats, réutilisées par tous les jalons
  fixtures/            données synthétiques minuscules, commitées
scripts/               outillage du dépôt (ex. `just dictionary`), jamais de logique métier ;
  hooks/               proteger_donnees.py : le hook de `.claude/settings.json`, qui refuse
                       à Claude Code l'accès à `MPA_DATA_DIR` (AN1-1)
docs/                  README (l'index), commandes/ (une page par commande), ROADMAP,
                       JOURNAL, PIEGES_DATA, MODELE_V1, decisions/,
                       analyse/ (charte et questions de la piste analyse),
                       DICTIONNAIRE_DONNEES (généré — ne pas éditer à la main)
notebooks/             exploration, fichiers marimo sans sortie ; calcul jetable, tout
                       chiffre rapporté vient de `src/` (règle 7)
.streamlit/config.toml configuration de l'interface : localhost, sans télémétrie (M5)
```

Les données réelles vivent **hors du repo**, sous `MPA_DATA_DIR` :

```
$MPA_DATA_DIR/
  raw/          exports bruts — IMMUABLES : raw/garmin/<export>/ et raw/strava/<export>/,
                un dossier par export Garmin ou archive Strava, jamais retiré (AN2-0,
                AN1-3) ; raw/<source>/ (CHARTE, § 12)
  interim/      parsé et normalisé — régénérable depuis raw/
  processed/    prêt à l'analyse — régénérable
  routes/       tracés préparés (GPX), ajoutés à la main ou par l'interface (M5)
  sorties/      traces des sorties (GPX horodatés), ajoutées par l'interface (M5)
  reference/    performances réelles (jeu de backtest)
  registre/     registre des expériences (0010 D14), écrit par just backtest seul
  rapports/     rapports D15 de just backtest, jamais réécrits
  resultats/    résultats et journal des essais de la piste analyse (CHARTE, § 10)
  athlete.toml, journal.csv, notes de sorties : tenus à la main (CHARTE, § 3)
```

---

## Conventions

- Python 3.12, annotations de type partout, `mypy` en mode strict sur `src/`
- `ruff` pour le lint et le formatage
- Noms de domaine en anglais dans le code (`grade`, `pace`, `ascent`), commentaires
  et documentation en français
- **Unités** : la vitesse circule en **m/s** partout dans le code. `min/km` et
  `VAM` sont des formats d'**affichage**, jamais de stockage — voir
  `docs/decisions/0002-unites.md`, qui explique pourquoi (min/km diverge en montée
  raide et casse les produits du modèle).
- Unités **explicites dans les noms** : `distance_m`, `speed_ms`, `duration_s`,
  `elevation_m`, `vertical_speed_ms`, `grade` (fraction, pas pourcentage). Une
  variable d'unité ambiguë est un bug en attente.
- `vertical_speed_ms` est **signée** ; une seule grandeur pour la montée et la
  descente. « VAM » est une étiquette d'affichage, pas un nom de variable.
- `grade = Δaltitude / distance horizontale`, `speed_ms` est la vitesse
  horizontale ; cette convention doit être **identique** à la construction de la
  courbe (M6b) et à son application au GPX (M2/M3) — un mélange des deux crée un
  biais systématique qui croît avec la pente.
- Les conversions se font **aux frontières** (lecture de fichier, affichage),
  jamais au milieu d'un calcul.
- Les paramètres du modèle sont **déclaratifs** (un schéma, pas des constantes
  éparpillées) : l'interface génère ses contrôles à partir de ce schéma.

---

## Avant de toucher aux données Garmin

Lis **`docs/PIEGES_DATA.md`**. Il liste des pièges déjà rencontrés et déjà payés
sur la version précédente du projet. Les redécouvrir coûterait plusieurs heures
chacun.
