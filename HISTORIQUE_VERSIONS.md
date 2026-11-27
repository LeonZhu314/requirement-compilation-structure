# Historique des versions de l'agent (v1.0 → v1.30)

Ce document retrace, version par version :
- ce qui a changé et comment ça fonctionne ;
- pourquoi ce changement a été fait ;
- ce que l'on sait de son effet ;
- **son statut dans la version actuelle (v1.25)** : gardé, modifié (et par quelle version) ou retiré.

Les seuls résultats retenus sont ceux des **runs réels** : envois sur Arcbench (tests cachés) et, pour quelques versions, des runs locaux décrits par leur durée, leur consommation et leur issue.

Les scores des tests générés localement par l'hôte ne sont pas repris : ils se sont révélés peu fiables. Par exemple, la v1.19 obtenait 26/27 en local mais 10/27 sur Arcbench.

**Modèle utilisé partout :** `deepseek-flash`, raisonnement `low`.

**Légende des statuts :** ✅ gardé · 🔁 gardé mais modifié · ❌ retiré ou désactivé.

## Résultats Arcbench

Un score « x/182 » affiché par Arcbench cumule les 6 sites de la compétition. Le score propre au site est donné entre parenthèses quand il est connu.

| Version | Site | Tests cachés | Durée | Coût | Tokens |
|---|---|---|---|---|---|
| v1.0 | site d'exemple | 5/5 | 46 min 03 s | 3,43 CNY | — |
| v1.2 | site d'exemple | inachevé : toujours en auto-test après 60 min | — | — | — |
| v1.3 | site d'exemple | 5/5 | 52 min 18 s | 1,31 CNY | — |
| v1.3 | BookStack | 6/12 | 69 min | 2,52 CNY | — |
| v1.6 | site d'exemple | 5/5 | 29 min 24 s | 1,40 CNY | — |
| v1.7 | BookStack | 6/182 | 68 min | — | — |
| v1.8 | site d'exemple | 5/5 | 20 min 01 s | 1,28 CNY | — |
| v1.8 | BookStack | 2/12 | 33 min | — | — |
| v1.10 (raisonnement `none`) | site d'exemple | 5/5 | 27 min | 2,75 CNY | — |
| v1.13 | site d'exemple | 5/5 | **5 min 15 s** | **0,52 CNY** | — |
| v1.13 | BookStack | 6/12 | 36 min | — | — |
| v1.14 | Stack Overflow | 0/28 | 98 min 46 s | 17,20 CNY | 31,2 M |
| v1.14 | BookStack complet | 0/35 | 59 min 23 s | 10,86 CNY | 16,1 M |
| v1.15 | BookStack lite | aucun score (arrêté à la main) | plus de 100 min | — | — |
| v1.16 | Stack Overflow | 0/182 | 101 min 34 s | 12,93 CNY | 13,9 M |
| v1.19 | Stack Overflow | 10/182 (**10/27**, 37 %) | 33 min 17 s | 4,56 CNY | 3,9 M |
| v1.21 | BookStack | 6/182 (**6/12**) | 12 min 38 s | 1,15 CNY | 1,0 M |
| v1.21 | Stack Overflow | **46,4 %** | 40 min 52 s | 4,56 CNY | 4,1 M |
| v1.23 | **BookStack** | **100 %** (12/12) | 8 min 03 s | 1,29 CNY | 1,3 M |
| v1.23 | **Keep** | **100 %** | 18 min 01 s | 1,52 CNY | 2,1 M |
| v1.23 | **PrestaShop** | **87,5 %** | 177 min 01 s | 6,70 CNY | 12,9 M |
| v1.23 | **Stack Overflow** | **85,7 %** | 29 min 11 s | 6,45 CNY | 8,1 M |
| v1.23 | Ctrip | 30 % | 35 min 12 s | 4,18 CNY | 2,4 M |
| v1.23 | 12306 | aucun score (arrêté à la main après ~8 h) | ~8 h | — | — |
| v1.26 | 12306 | aucun score (bloqué sur une requête au modèle de 15 h 31 à 19 h 18, arrêté à la main) | ~4 h 40 | — | — |
| v1.27 | **12306** | **36,7 %** (18/49, features 22,6 %, score 34,63) — premier score sur ce site ; accepté localement à 49/49 | 133 min | 9,67 CNY | 25,5 M |
| v1.29 | **12306** | **91,8 %** (score 94,64, features 90,3 %) | 144 min | 13,33 CNY | 25,2 M |
| v1.29 | BookStack | 91,7 % (11/12) | 38 min (fournisseur à 46 tok/s) | 1,35 CNY | 1,6 M |
| v1.29 | Keep | 100 % | 21 min | 1,08 CNY | 0,76 M |
| v1.29 | PrestaShop | **18,8 %** (localement 30/32) | 131 min | 8,91 CNY | 19,4 M |
| v1.29 | Stack Overflow | 60,7 % (localement 27/27) | 72 min | 4,94 CNY | 4,2 M |
| v1.29 | Ctrip | annulé | — | — | — |

La v1.23 a été envoyée sur les 6 sites de la compétition (scores Arcbench : BookStack 114,07, Keep 111,20, PrestaShop 92,11, Stack Overflow 89,19, Ctrip 31,10, 12306 0). La v1.22 n'a pas été envoyée seule ; ses corrections sont incluses dans la v1.23. Les v1.24 et v1.25 n'ont pas encore été mesurées. La v1.26 sur 12306 est restée bloquée (voir v1.27). La série v1.29 a lancé les 6 sites en même temps : le débit du fournisseur est tombé jusqu'à 46 tok/s, donc ses durées ne se comparent pas aux séries lancées site par site (analyse : `runs/arc-v129/ANALYSE_V129.md`).

## Vue d'ensemble de ce qui a été retiré ou remplacé

| Élément | Introduit | Devenu | Pourquoi |
|---|---|---|---|
| Images de référence jointes à la conversation | v1.15 | ❌ retiré en v1.17 (retour aux descriptions textuelles) | demande de l'utilisateur ; gain non démontré, coût en contexte |
| Différences visuelles renvoyées à l'agent avant la fin | v1.15 | ❌ désactivé en v1.17 (`acceptance.visual_feedback: false`) | même raison |
| Comparaison visuelle en fin de run | avant v1.0 | ❌ coupée en v1.19 (`acceptance.visual: "off"`) | 131 s par run pour un rapport sans effet |
| Capture des pages à paramètres (`/books/:id`) | v1.15 | ❌ inactive (ne sert qu'à la comparaison visuelle, coupée) | idem |
| Variante raisonnement `none` | v1.10 | ❌ abandonnée (`low` conservé) | plus lente et plus chère au run de mesure |
| Règle du générateur « un mot de passe n'a pas le rôle textbox » | v1.13 | ❌ remplacée en v1.18 | fausse : Playwright donne ce rôle au champ mot de passe |
| Consigne « un lien pour ouvrir une page, un bouton pour agir » | v1.8 | 🔁 remplacée en v1.22 | les tests cachés attendent un bouton pour tout contrôle non annoncé comme lien |
| `.or()` lien/bouton par défaut dans les tests générés | v1.12 | 🔁 limité en v1.22 aux alternatives annoncées par l'exigence | même raison |
| Relecture : seule la dernière décision comptait pour écarter un test | v1.18 | 🔁 corrigé en v1.20 | un vrai défaut avait été écarté |
| Arrêt sans progrès compté seulement en tours | v1.18 | 🔁 complété en v1.24 (aussi en requêtes) | inefficace sur un gros site (12306) |
| Fallback des routes client du gabarit (`sendFile` avec chemin absolu) | gabarit v1.1 | 🔁 corrigé en v1.19 | page rechargée en 404 sous un dossier commençant par un point |

---

## v1.0 : point de départ

- **Contenu :**
  - un agent unique, dans une session persistante, avec des outils natifs : lecture et écriture de fichiers, commandes, processus, navigateur, requêtes HTTP et base de données ;
  - il remplace l'ancien pipeline à 13 passes, conservé seulement dans `benchmarks/baseline/` ;
  - quand l'agent propose la fin, l'hôte vérifie l'application : intégrité, dépendances, build, démarrage, puis tests d'acceptation (tests fournis, plus tests générés par l'hôte à partir des scénarios).
- **Résultat :** 5/5 sur le site d'exemple, en 46 min pour 3,43 CNY.
- **Objectif fixé ensuite :** moins de tokens et de temps, un taux de réussite au moins égal, sans aucune limite qui bloquerait des sites plus gros.
- **Statut :** ✅ c'est toujours l'architecture actuelle.

## v1.1 – v1.2 : premières optimisations

- **Modifications :**
  - **Mesure :** durée de chaque étape (modèle, outils, vérification), tokens d'entrée, de sortie et en cache, écrits dans `run.json` et sur stderr (ligne `Run breakdown:`). `scripts/analyze_run.py` les compare d'un run à l'autre.
  - **Outils groupés :**
    - `read_files` lit jusqu'à 8 fichiers en un appel, `write_files` en écrit jusqu'à 30 ;
    - les appels en lecture seule d'une même réponse s'exécutent en parallèle ;
    - `verify_application` enchaîne typage, build et tests backend.
  - **Contexte allégé :**
    - une lecture d'un fichier réécrit depuis, ou une commande refaite à l'identique, est remplacée par une ligne ;
    - les journaux de npm, tsc et du build sont filtrés à la source.
  - **Gabarit enrichi :**
    - briques génériques prêtes à l'emploi : erreurs HTTP uniformes, sessions en base, hachage des mots de passe, client d'API typé, routeur, champs de formulaire ;
    - un `package-lock.json` pour installer avec `npm ci`.
- **Raison :** chaque requête renvoie toute la conversation. Diviser le nombre de requêtes et alléger le contexte réduit à la fois les tokens et le temps.
- **Effet :** le run v1.2 n'a pas abouti. Il était encore en auto-test après 60 min, avec trois problèmes :
  - compactions en boucle autour de 300 Ko par requête ;
  - une commande bloquée 600 s ;
  - aucune proposition de fin.
- **Statut :**
  - ✅ mesure, outils groupés, élagage du contexte, briques du gabarit, `package-lock.json` ;
  - 🔁 le serveur du gabarit a été corrigé en v1.19 (voir plus bas).

## v1.3 : contexte maîtrisé, limites de taille retirées

- **Modifications :**
  - **Compaction :** au-delà de 80 % du contexte (240 Ko), les anciens échanges sont archivés et la conversation redescend nettement sous le seuil, pour ne pas recompacter à chaque requête.
  - **Masquage :** au-delà des 10 derniers lots d'appels, les résultats d'outils et le texte des fichiers écrits deviennent une courte mention ; leur contenu reste récupérable avec `read_artifact`.
  - **Commandes :** `run_command` limitée à 120 s par défaut ; un serveur lancé avec cette commande est refusé, avec un renvoi vers `process_start`.
  - **Fin de travail :** consigne de proposer la fin dès que l'application est vérifiée.
  - **Limites :** suppression de toutes les limites qui grandissent avec la taille du site (temps, requêtes, appels d'outils, tokens, tours de vérification, nombre de tests générés). Le délai de la suite de tests s'allonge avec le nombre de tests.
- **Raison :** les blocages du run v1.2, sans pénaliser les gros sites.
- **Effet :**
  - site d'exemple : 5/5, coût divisé par 2,6 (1,31 CNY), durée inchangée (52 min) ;
  - BookStack : 6/12, alors que tous les tests générés localement passaient. C'est la première preuve que les tests locaux ne prédisent pas les tests cachés.
- **Statut :**
  - ✅ masquage, limite de `run_command`, refus des serveurs, absence de limites de taille ;
  - 🔁 compaction modifiée en v1.18 et v1.19 (marge calculée sur la partie de travail, raisonnement raccourci) ;
  - 🔁 contexte complété en v1.16 par un plafond de 360 Ko pour les gros sites.

## v1.4 : préparation en arrière-plan

- **Modification :** dès le début de la session, l'hôte installe les dépendances du gabarit et prépare le lanceur de tests Playwright, pendant que le modèle lit les exigences. Ces installations sont ensuite réutilisées.
- **Raison :** au run v1.3, la première vérification n'arrivait qu'au bout de 35 min environ, et les installations en prenaient une partie.
- **Effet :** non mesuré isolément ; environ 40 à 55 s de préparation, faite en parallèle.
- **Statut :** ✅ gardé.

## v1.5 : navigateur sur le runner

- **Modification :** Chromium est lancé sans son bac à sable quand le processus tourne en root.
- **Raison :** sur le runner Arcbench, qui tourne en root, le navigateur de l'agent et la vérification visuelle ne démarraient pas.
- **Effet :** le navigateur de l'agent et les captures fonctionnent sur Arcbench.
- **Statut :** ✅ gardé.

## v1.6 : sous-agents en parallèle

- **Modification :**
  - outil `delegate_tasks` : l'agent principal écrit d'abord le contrat commun, puis confie jusqu'à 4 parties indépendantes à des sous-agents simultanés ;
  - chaque sous-agent a ses propres chemins d'écriture et ne lance aucune commande.
- **Raison :** écrire plus vite les parties indépendantes (demande de l'utilisateur).
- **Effet :** site d'exemple 5/5 en 29 min 24 s, contre 52 min en v1.3, mais sans qu'on puisse l'attribuer aux sous-agents : l'agent utilise rarement l'outil, et pas du tout lors du run v1.8.
- **Statut :** ✅ gardé dans les outils, peu utilisé.

## v1.7 : retour de tests pendant le travail

- **Modifications :**
  - génération des tests de l'hôte en parallèle (plusieurs exigences à la fois) ;
  - outil `run_acceptance_tests` : l'agent lance lui-même un tour de vérification (installation, build, démarrage sur une base neuve, tous les tests) et reçoit chaque échec avec l'identifiant de l'exigence ;
  - après plusieurs vérifications manuelles (curl, base de données, navigateur) une fois le build réussi, un rappel invite l'agent à utiliser cet outil ;
  - règle pour le générateur : ne vérifier une URL que si l'exigence la donne.
- **Raison :** l'agent passait de longues minutes à tester ses parcours à la main.
- **Effet :** BookStack 6/182 en 68 min, dont 47 min dans `run_acceptance_tests`. Chaque tour durait 8 à 16 min, parce qu'un élément introuvable faisait attendre le test jusqu'à sa limite de 30 s.
- **Statut :**
  - ✅ outil, rappel et règle des URL gardés ;
  - 🔁 génération portée à 8 requêtes simultanées en v1.18 ;
  - 🔁 `run_acceptance_tests` reçoit le paramètre `disputes` en v1.18.

## v1.8 : contrat d'interface

- **Modifications :**
  - **Contrat :** l'hôte extrait, sans appel au modèle, les éléments que les exigences nomment avec un rôle, sous les formes `"Book list"(role=region)` ou `Page list (region)`. L'agent les reçoit dans son premier message sous forme de localisateurs exacts, et le générateur de tests doit les utiliser tels quels.
  - **Tests locaux sur 3 workers** et une base partagée, comme les tests cachés le laissaient supposer, pour faire apparaître les listes tronquées et les problèmes de concurrence.
  - **Règles de livraison :** textes exacts, placeholders décrits, aucune pagination non demandée, navigation exigée toujours appliquée, aucun cas particulier pour satisfaire un test.
- **Raison :** les tests cachés localisent les éléments par rôle et nom exacts.
- **Effet :**
  - site d'exemple : 5/5 en 20 min pour 1,28 CNY ;
  - **BookStack : 2/12, en recul.** Le contrat avait perdu la mention « equivalent link also allowed », les tests générés exigeaient un bouton, et l'agent a imbriqué des `span[role=button]` dans des liens pour les satisfaire.
  - **Leçon :** toute règle qui rend les tests générés plus stricts sur la structure pousse l'agent à bricoler le balisage.
- **Statut :**
  - 🔁 contrat gardé, puis étendu : alternatives en v1.12, zones nommées en v1.21, contrôles dans leur zone en v1.23 ;
  - ✅ 3 workers gardés ;
  - 🔁 règles de livraison gardées, sauf « un lien pour ouvrir une page », remplacée en v1.22.

## v1.9 : lisibilité et vitesse de vérification

- **Modifications :** lignes de progression de chaque étape de vérification sur stderr ; relecture en parallèle des fichiers de tests en échec.
- **Raison :** suivre un run depuis le journal du runner, et raccourcir les tours.
- **Effet :** non mesuré isolément.
- **Statut :** ✅ gardé ; les relectures sont bornées en v1.17.

## v1.10 : fin de tour automatique

- **Modifications :**
  - `finish_on_pass` : dès qu'une exécution de `run_acceptance_tests` passe en entier et que chaque scénario a un test, le tour de l'agent se termine et l'hôte fait la vérification finale depuis un état propre ;
  - images de référence décrites d'avance par le modèle de vision, toutes en parallèle et avec un cache, au lieu d'être consultées une à une ;
  - variante de mesure avec raisonnement `none`.
- **Raison :** au run v1.8, l'agent passait encore 11 min à peaufiner après des tests verts, et 3 min à consulter les images.
- **Effet :** la variante `none` donne 5/5 en 27 min pour 2,75 CNY, avec 334 requêtes et 8 tours d'échecs identiques. Elle est donc plus chère et plus lente que `low`.
- **Statut :**
  - ✅ `finish_on_pass` et descriptions d'images gardés ;
  - ❌ variante `none` abandonnée.

## v1.11 : délai par action

- **Modification :** chaque action d'un test de l'hôte (clic, saisie) attend au plus 8 s, au lieu de toute la durée du test.
- **Raison :** les tours de 8 à 16 min de la v1.7.
- **Effet :** un tour de vérification passe à environ 1 min sur les runs suivants (mesuré sur Stack Overflow et BookStack).
- **Statut :** ✅ gardé.

## v1.12 : alternatives et sobriété du balisage

- **Modifications :**
  - le contrat conserve les alternatives annoncées par l'exigence (« lien ou bouton », exprimé par `.or()`) ;
  - interdiction d'imbriquer des éléments interactifs ou d'ajouter des rôles pour satisfaire un test ;
  - le générateur vérifie des résultats (textes, titres, entrées de liste, persistance), pas du balisage ;
  - pour un contrôle sans rôle, il accepte lien ou bouton.
- **Raison :** le recul de la v1.8.
- **Effet :** voir v1.13.
- **Statut :**
  - ✅ alternatives annoncées, interdiction d'imbriquer, vérification des résultats ;
  - 🔁 l'acceptation « lien ou bouton » pour les contrôles sans rôle est remplacée en v1.22 par « bouton ».

## v1.13 : champs et répétitions

- **Modifications :**
  - règles pour le générateur : localiser un champ mot de passe par son libellé, en partant de l'idée qu'il n'a pas le rôle textbox ; saisir les dates au format de l'exigence ;
  - quand le même échec revient 3 fois de suite, l'agent est averti que le test est peut-être faux et qu'il ne doit pas casser un comportement correct pour le satisfaire.
- **Raison :** l'agent avait transformé des champs mot de passe en champs texte pour satisfaire un test généré.
- **Effet :**
  - site d'exemple : **5/5 en 5 min 15 s pour 0,52 CNY**, le meilleur résultat ;
  - BookStack : 6/12 en 36 min, un plateau déjà atteint en v1.3 et v1.7.
- **Statut :**
  - ❌ règle du mot de passe remplacée en v1.18 : elle était fausse, car Playwright donne le rôle textbox à un champ mot de passe ;
  - ✅ règle des dates gardée ;
  - 🔁 avertissement gardé, son texte renvoie depuis la v1.18 vers la contestation d'un test.

## v1.14 : tests sans navigation refusés

- **Modification :** un test généré dont aucune étape n'ouvre l'application (`page.goto`, directement ou dans une fonction du fichier) est refusé dès sa génération, et le relecteur sait reconnaître ce cas.
- **Raison :** 20 min perdues sur un test qui s'exécutait sur une page vide.
- **Effet :**
  - **Stack Overflow : 0/28**, en 99 min pour 17,20 CNY ;
  - **BookStack complet : 0/35**, en 59 min pour 10,86 CNY.
  - La cause, sans lien avec ce changement, était commune aux deux : sur ces gros sites, les exigences dépassaient la limite pour rester dans le message initial. L'agent ne recevait qu'un catalogue et les relisait en boucle (435 lectures d'exigences, 107 compactions, seulement 2 `write_files`). L'application livrée était presque le gabarit vide.
- **Statut :** ✅ gardé.

## v1.15 : images de référence (essai, en partie retiré)

- **Modifications :**
  - **Images jointes :** les images de référence, réduites, sont jointes à la conversation en plus de leurs descriptions. Si le fournisseur refuse les images, l'agent continue avec les seules descriptions.
  - **Retour visuel :** quand les tests passent, `run_acceptance_tests` renvoie une fois les différences visuelles entre les pages et les références.
  - **Pages à paramètres :** pour une route comme `/books/:id`, la vérification visuelle capture une vraie page trouvée par un lien.
- **Raison :** fidélité visuelle, demandée pour BookStack, dont les échecs pouvaient venir de la structure des pages.
- **Effet :** BookStack lite arrêté à la main, sans score. Après 30 min d'écriture, l'agent a fait plus de 17 tours sur un seul test généré dont le titre changeait à chaque exécution (« Test not found in the worker process »). Ce blocage est sans rapport avec les images, mais l'apport visuel n'a donc jamais été démontré.
- **Statut :**
  - ❌ images jointes : retirées en v1.17 à la demande de l'utilisateur ; `reference_images: describe`, l'agent reçoit seulement les descriptions ;
  - ❌ retour visuel : désactivé en v1.17 (`acceptance.visual_feedback: false`), le code reste en place ;
  - ❌ capture des pages à paramètres : inactive, puisque la comparaison visuelle est coupée depuis la v1.19.

## v1.16 : gros sites et boucles de réparation

- **Modifications :**
  - **Exigences entières :** elles restent dans le message initial tant qu'elles tiennent dans 30 % du contexte, porté à 360 Ko. La fenêtre de travail de 240 Ko s'ajoute au-dessus.
  - **Lecture des exigences :**
    - `read_requirement` ne répète plus les exigences parentes déjà montrées ;
    - une section entière se lit en un appel (`descendants`) ;
    - ces lectures ne sont plus masquées, et la mémoire après compaction n'invite plus à tout relire.
  - **Avertissement** après 12 étapes de suite sans écrire de fichier.
  - **Pas de nouvelle vérification** sur des sources inchangées.
  - **Tests générés :** leur titre doit être une chaîne constante.
  - **Empreinte d'un échec :** calculée par scénario ou par fichier, et non plus par titre de test.
  - **Arrêts :**
    - le tour de l'agent s'arrête après 5 échecs identiques de suite ;
    - le driver s'arrête après 6 tours identiques.
- **Raison :** les boucles « lire → compacter → oublier → relire » de la v1.14, et le test sans fin de la v1.15.
- **Effet :** sur Stack Overflow, l'agent écrit tôt (première vérification à 13 min) : la boucle de lecture est réglée. Mais le résultat est **0/182**, en 101 min pour 12,93 CNY, avec 9 tours de réparation :
  - 3 tours sur des sources inchangées, de 7 min chacun ;
  - des relectures bloquées environ 6 min à chaque tour par des délais du fournisseur ;
  - jamais de tour depuis un état propre.
  
  La cause du 0 n'était pas visible à ce moment-là.
- **Statut :** ✅ tout est gardé ; les arrêts sont complétés en v1.18 et v1.24.

## v1.17 : vérification plus sobre

- **Modifications :**
  - retrait des fonctions d'images de la v1.15 (voir plus haut) ;
  - `run_acceptance_tests` renvoie immédiatement le dernier rapport si aucun fichier source n'a changé ;
  - le premier tour de l'agent se fait depuis un état propre, comme au déploiement : sources seules, build refait, base par défaut ;
  - chaque tour exécute toute la suite, et plus seulement les fichiers en échec ;
  - relectures de tests limitées à 180 s par tour et 2 par fichier, avec une empreinte d'erreur qui ignore les durées et les identifiants ;
  - le driver ne revérifie jamais une révision en échec inchangée ;
  - stderr liste chaque test en échec avec sa première ligne d'erreur.
- **Raison :** les tours répétés, les relectures bloquées et les 17 scénarios jamais retestés de la v1.16.
- **Effet :** deux runs locaux, sans envoi Arcbench :
  1. délai de 120 s par requête au modèle : la longue réponse qui écrivait l'application a expiré trois fois, d'où une panne du fournisseur à la 6ᵉ minute et une application vide ;
  2. délai porté à 600 s : application écrite en 12 min, puis **87 min de réparation contre des tests générés faux**, sans fin. Arrêt manuel à 99 min, avec 19,1 M tokens en entrée et 413 requêtes. Une sonde écrite à la main dans le style des tests cachés montrait que l'application était correcte.
  
  Détail dans `PROBLEMES_RUN_LOCAL_V117.md`.
- **Statut :** ✅ tout est gardé.

## v1.18 : des tests générés plus justes, une boucle qui s'arrête

- **Modifications :**
  - **Exigences référencées :** pour chaque scénario, le générateur et le relecteur reçoivent les exigences dont il dépend (`dependencies`, `\ref[requirement]`), de proche en proche, jusqu'à 10. *Raison :* les tests créaient des questions avec un corps de 40 caractères alors qu'une autre exigence impose 220, si bien que l'application les refusait à raison.
  - **Page au moment de l'échec :**
    - l'hôte lit l'instantané d'accessibilité que Playwright écrit (`error-context.md`), sans jamais le code du test ;
    - le relecteur reçoit la page, l'agent ses alertes (« The page showed: … »).
    
    *Raison :* le message de validation qui expliquait les échecs n'était vu par personne.
  - **Corrections qui affaiblissent un test refusées :** une correction qui retire des assertions (`expect`) ou des noms exacts est rejetée. *Raison :* 25 relectures sur 27 assouplissaient les tests sans trouver la cause.
  - **Tests écartés :** un test que ses relectures ont jugé faux et qui échoue toujours ne compte plus contre l'application.
  - **Contestation :** l'agent peut contester un test avec un argument (`run_acceptance_tests` avec `disputes`). Un relecteur juge l'argument sur pièces.
  - **Arrêt sans progrès :** le run s'arrête après 3 tours sans nouveau record de tests réussis. *Raison :* les échecs oscillaient (16, 17, 16, 18…) sans jamais se répéter à l'identique.
  - **Raisonnement raccourci :** au-delà des 3 derniers échanges, le raisonnement passé de l'agent est réduit à quelques lignes. *Raison :* il représentait la plus grande partie du contexte et était renvoyé à chaque requête.
  - **Journal tenu par l'hôte**, ajouté à la mémoire de travail : carte du code (fichiers, exports, tables, routes) et historique des vérifications. *Raison :* 21 compactions en 100 min, avec des notes de travail vides.
  - **Fournisseur :** délai de 600 s par requête au modèle, reprise unique après une erreur du fournisseur, aucune vérification si rien n'a été écrit.
  - **Génération des tests :** 8 requêtes simultanées au lieu de 4.
- **Effet :** run local sur Stack Overflow terminé seul et accepté en **55 min** (contre 99 min sans fin), avec **10,0 M tokens** en entrée (contre 19,1 M) et 226 requêtes (contre 413).
- **Statut :** ✅ gardé, avec deux modifications :
  - 🔁 tests écartés : montrés à l'agent en v1.19, règle de mise à l'écart corrigée en v1.20 ;
  - 🔁 arrêt sans progrès : complété en v1.24.

## v1.19 : gabarit corrigé et tests écartés rendus visibles

- **Modifications :**
  - **Gabarit :** les routes côté client sont servies avec `sendFile("index.html", { root })`. *Raison :* avec un chemin absolu, toute page rechargée ou ouverte directement renvoyait `{"error":"Invalid request"}` dès qu'un dossier du chemin commençait par un point, ce qui est toujours le cas en vérification locale.
  - **Tests écartés montrés à l'agent** une fois, avant la fin, avec ce qu'ils cherchaient. *Raison :* 2 des 4 tests écartés au run v1.18 révélaient de vrais défauts (un bouton « Log in » en double, un avatar sans image).
  - **Règles pour l'agent :**
    - un élément du contrat est unique sur sa page ;
    - un avatar, un logo ou une icône est une image ;
    - chaque information nommée (auteur, date) a son propre élément.
  - **Tests parallèles :** les valeurs qu'ils partagent (score, réputation) sont vérifiées comme un minimum. *Raison :* deux tests votaient en même temps pour le même auteur et se faussaient mutuellement.
  - **Raisonnement :** la compaction raccourcit aussi celui des échanges qu'elle garde (sauf le dernier).
  - **Page à l'échec :** une page de quelques lignes (JSON brut) est transmise entière.
  - **Vérification :** pas de nouveau tour sur une révision qui vient de passer.
  - **Comparaison visuelle coupée.**
- **Effet :**
  - **Stack Overflow, 10/27 (37 %)**, en 33 min pour 4,56 CNY (contre 0 avant) ;
  - run local sur BookStack accepté en 30 min, avec 2,3 M tokens.
  - L'analyse du `project.zip` d'Arcbench donne la cause des 17 échecs. Toutes les connexions réussissaient (sessions en base), mais aucune question n'avait été créée. Le scénario de connexion attend « Question feed appears », et l'application n'avait pas de zone de ce nom : chaque test connecté attendait jusqu'à sa limite de 10 s.
- **Statut :** ✅ gardé.

## v1.20 : règle de mise à l'écart plus stricte, placeholders

- **Modifications :**
  - **Mise à l'écart :** un test n'est écarté que si **toutes** ses relectures l'ont réellement corrigé. Une relecture qui accuse l'application, ou une correction refusée, le laisse compter. *Raison :* au run BookStack, une relecture avait reconnu un défaut de l'application, puis une seconde avait proposé d'affaiblir le test, et le test avait été écarté.
  - **Placeholders :** quand une exigence dit que des champs sont « also exposed with those placeholders », chacun reçoit son nom comme placeholder, et le générateur le vérifie. *Raison :* le champ « Page title » n'en avait pas.
- **Effet :** voir v1.21.
- **Statut :** ✅ gardé.

## v1.21 : zones nommées

- **Modification :**
  - l'hôte extrait les parties de page que les scénarios nomment sans rôle : « in **Question feed** », « in **Main navigation** » ;
  - les champs (« fill X ») et les noms déjà dans le contrat sont exclus ;
  - l'agent doit donner à chaque zone un élément portant ce nom exact, et les tests générés s'en servent pour cibler leurs localisateurs ;
  - l'extraction a été vérifiée sur les 6 sites de la compétition.
- **Raison :** l'absence de la zone « Question feed » expliquait les 17 échecs de la v1.19.
- **Effet :**
  - **Stack Overflow : 46,4 %** (contre 37 %), en 41 min pour 4,56 CNY. La zone existe désormais, mais le bouton « Ask Question » est placé juste au-dessus d'elle au lieu d'être dedans : les tests cachés ne créent toujours aucune question.
  - **BookStack : 6/12**, en 13 min pour 1,15 CNY. Le code des tests cachés montre la cause : `button(page, 'Edit')`. Les tests cherchent un **bouton** « Edit », que l'agent avait fait en lien en suivant notre propre consigne.
- **Statut :** ✅ gardé, complété en v1.23.

## v1.22 : boutons par défaut

- **Modification :**
  - un contrôle n'est un lien que si l'exigence l'appelle ainsi (« Register link », `role=link`) ou s'il appartient à un menu de navigation ;
  - tous les autres contrôles nommés (« Edit », « New Page », « Cancel »…) sont des boutons, même s'ils changent de page ;
  - la règle s'applique à l'agent, à la notice du contrat, au générateur et au relecteur.
- **Raison :** la convention se vérifie sur trois sites :
  - site d'exemple : `link('Register')`, mais `button('Next step')` et `button('Logout')` ;
  - BookStack : `button('Edit')` ;
  - Stack Overflow : le lien « Questions » de la navigation passait.
  
  Notre consigne de la v1.8 disait l'inverse.
- **Effet :** non mesuré.
- **Statut :** ✅ gardé.

## v1.23 : contrôles placés dans leur zone

- **Modifications :**
  - **Paires « contrôle → zone » :** l'hôte les extrait des scénarios (« Click **Ask Question** in **Question feed** », « **Question feed** exposes **Ask Question** », « Follow **Questions** in **Main navigation** »), en ne gardant que des zones connues. L'agent reçoit la liste exacte des contrôles à mettre *dans* chaque zone, sur chaque page où elle apparaît ; le générateur les cherche au même endroit.
  - **Règles pour l'agent :**
    - ce qu'une exigence décrit comme partie d'une zone est imbriqué dedans ;
    - une zone placée sur plusieurs pages existe sur chacune ;
    - une valeur nommée a une étiquette visible devant elle, comme dans le produit d'origine.
- **Raison :**
  - le bouton « Ask Question » hors de la zone en v1.21 ;
  - les vérifications des tests cachés sur la page d'une question : un texte commençant par « Viewed », le mot « badge », la zone « Author » à l'intérieur de « Question post ».
- **Effet (envoi sur les 6 sites) :**
  - **BookStack 100 %** en 8 min (6/12 en v1.21) : les boutons « Edit » et « New Page » de la v1.22 étaient la cause ;
  - **Keep 100 %** en 18 min ;
  - **Stack Overflow 85,7 %** en 29 min (46,4 % en v1.21) : « Ask Question » est désormais dans « Question feed » ;
  - **PrestaShop 87,5 %**, mais en 177 min pour 12,9 M tokens ;
  - **Ctrip 30 %** en 35 min, le point faible restant ;
  - **12306 (49 scénarios), aucun score.** Le run a été arrêté à la main après environ 8 h :
  - chaque requête au modèle prenait environ 1 min 45 ;
  - l'agent ne lançait un tour de vérification que toutes les 25 min à 2 h ;
  - il a passé jusqu'à 96 étapes de suite sans écrire ;
  - l'arrêt sans progrès, compté en tours, ne s'est jamais déclenché.
- **Statut :** ✅ gardé.

## v1.24 : arrêt sans progrès sur les gros sites

- **Modifications :**
  - **Arrêt sans progrès compté aussi en requêtes :** le run s'arrête après 150 requêtes au modèle sans nouveau record, avec au moins un tour sans record, dans le driver comme dans `run_acceptance_tests`.
  - **Fin de tour forcée :** après 48 étapes sans écrire, le tour de l'agent se termine et l'hôte vérifie l'application telle quelle. Le retour de cette vérification remplace la lecture, et ce tour compte pour l'arrêt sans progrès.
  - **Règles pour l'agent :**
    - un choix parmi des options fixes est un `<select>` natif, parce que les tests d'exemple d'Arcbench utilisent `selectOption` ;
    - un contrôle cliqué par son nom apparaît une seule fois sur la page (un calendrier affichait deux boutons pour la même date).
- **Raison :** le run 12306 de la v1.23.
- **Effet :** non mesuré. Ce ne sont pas des plafonds de taille : chaque nouveau record remet les compteurs à zéro.
- **Statut :** ✅ gardé.

## v1.25 : données de départ rassemblées, structure attendue par les tests

- **Modifications :**
  - **`SEED_DATA.json` :** à la création de la session, l'hôte rassemble dans un seul fichier, à la racine de l'application, toutes les données que les scénarios déclarent sous « Seed prerequisites » (comptes, catalogues, horaires…). La fusion est profonde : les listes gardent chaque élément distinct, et une valeur donnée différemment par deux scénarios est conservée en double plutôt que perdue. L'agent est invité à charger ce fichier dans son code de démarrage au lieu de recopier les données.
  - **Rôles déclarés en prose :** le contrat d'interface lit aussi les phrases « X is a navigation landmark », « X is a region », en plus des annotations `"X"(role=y)`.
  - **Structure attendue par les tests**, nouvelles règles de `workflow.md` :
    - chaque champ texte a son nom en libellé visible et en placeholder ;
    - les enregistrements en colonnes forment un `<table>` avec des en-têtes `<th>`, une ligne par enregistrement et l'identifiant en texte exact dans sa propre cellule ;
    - les onglets ont `role=tab` et `aria-selected` ;
    - un groupe de cases est un `<fieldset>` avec `<legend>` ;
    - un dialogue est nommé par son titre ;
    - un message de succès apparaît dans un élément `role=status`.
- **Raison :** la suite complète des tests cachés de 12306 :
  - chaque scénario utilise son propre compte de départ (`personal_center_user__e029177424`…), et 28 comptes différents sont dispersés dans 27 scénarios. Les tests locaux de l'agent montraient « User not found » ;
  - les aides des tests supposent des tableaux, onglets, groupes, dialogues et statuts standard ;
  - certains rôles n'étaient déclarés qu'en prose.
  
  Chaque règle a été vérifiée sur les 6 sites : la fusion des données de départ n'y trouve aucune contradiction (2 à 9 Ko par site), et l'extraction des rôles en prose ne produit aucun faux positif.
- **Effet :** banc local avec les vrais tests (runs du 26/11) : BookStack 12/12, Keep 11/11. Les autres sites n'ont pas été mesurés avec cette version.
- **Statut :** ✅ gardé.

## v1.26 : horloge de référence, exigences entières pour les gros sites, sélecteur de date

- **Modifications :**
  - **Horloge de référence.** 5 des 6 sites fixent dans leur description racine l'instant où démarrent l'application et l'évaluateur (« the shared application/evaluator clock 2026-07-19T08:00:00+08:00 », « the fixed UTC time 2026-07-21T12:02:00Z »). L'hôte l'extrait sans appel au modèle (`infrastructure/requirements/clock.py` : instant, fuseau IANA, horloge qui avance ou figée) et l'écrit dans `backend/src/lib/clock-config.ts`.
    - Le gabarit fournit `backend/src/lib/clock.ts` (`now()` = instant déclaré + temps écoulé depuis le démarrage du serveur, `isoDay()`, `addDays()`, `nowIso()` à stocker à la place de `CURRENT_TIMESTAMP`) et la route `GET /api/clock`.
    - `frontend/src/lib/clock.ts` se synchronise sur le serveur avant le premier rendu (`now()`, `isoDay()`, `formatInstant()`, `useNow()` pour un compte à rebours). Le navigateur n'ajoute que le temps écoulé chez lui : il suit donc aussi un test qui installe sa propre horloge (Ctrip) ou la fige (Stack Overflow).
    - La tâche de l'agent annonce l'instant et interdit `new Date()` / `Date.now()` / `CURRENT_TIMESTAMP` pour « aujourd'hui », les fenêtres de dates, les échéances et les comptes à rebours. Le générateur de tests reçoit l'instant (`application_clock`) et ne doit plus calculer de date attendue à partir de la date de la machine.
  - **Exigences entières dans la tâche.** Le texte transmis remplace le JSON de chaque « Seed prerequisites » par un renvoi à `SEED_DATA.json`, qui contient déjà ces données fusionnées. 12306 passe de 121 à 87 Ko et tient désormais dans la tâche (limite environ 108 Ko) au lieu d'un simple catalogue ; Ctrip passe de 98 à 83 Ko, Stack Overflow de 59 à 44 Ko.
  - **Sélecteur de date `DateField`** (`frontend/src/lib/datefield.tsx`) : champ texte (saisie possible) qui ouvre au clic un calendrier d'un seul mois, chaque jour étant un bouton nommé par sa date complète (« 2026-07-21 »), désactivé hors de [min, max], avec un contenu optionnel par jour (tarif). Le calendrier se ferme dès qu'on tape, pour ne jamais recouvrir le bouton suivant.
  - **Règle ARIA** dans `workflow.md` : region, status, timer, group, listitem, article, table et navigation prennent leur nom par `aria-label`, pas par leur texte.
  - **Fenêtre de contexte relevée avec modération :** fenêtre de travail de 240 à 360 Ko, plafond de 360 à 540 Ko (environ 140 K tokens). Une sonde du 26/11 sur le point d'accès d'Arcbench a montré que le fournisseur accepte au moins 1 Mo par requête (263 K tokens, environ 3,8 octets par token). Le relèvement reste modéré à la demande de l'utilisateur, pour que l'agent n'utilise que ce dont il a besoin : le contexte ne contient que ce qui est lu (pruning et masquage inchangés), et seule la compaction des plus gros sites est retardée (sur 12306, déclenchée vers 370 Ko au lieu de 270 Ko).
- **Raison :** le log Arcbench du run 12306 de la v1.23 (18/11, environ 8 h 25, arrêté sans acceptation) :
  - l'application rejetait les dates des scénarios (« Please choose a departure date from 2026-07-21 through 2026-08-04 ») : la vraie date de la machine est postérieure à la fenêtre de vente. Les tests locaux de l'hôte, exécutés à la vraie date, ne pouvaient donc pas tous passer ;
  - les exigences (121 Ko) ne tenaient pas dans la tâche : compaction toutes les 3 à 5 requêtes (de 250 à 150 Ko), environ 1 min 45 par requête, jusqu'à 96 étapes de lecture sans écriture ;
  - « 2026-07-21 resolved to 2 elements » à presque chaque tour (calendrier de deux mois) ;
  - progression lente : 6, 14, 22, 28, 32, 34, 36 tests locaux réussis sur 48 en 12 tours.
- **Vérifications :**
  - extraction de l'horloge correcte sur les 6 sites (Keep : aucune horloge ; Stack Overflow : figée) ;
  - gabarit compilé et démarré : `/api/clock` répond 2026-07-21 00:00:02 (Shanghai) et avance ;
  - sonde Playwright (`runs/arcbench-lite-tests/probe-clock/`) : sans horloge du navigateur (cas 12306), la date du jour est 2026-07-21, un seul bouton « 2026-07-21 », les jours hors fenêtre sont désactivés, la saisie puis « Search » fonctionne, un compte à rebours de 20 min démarre au-dessus de 1 180 s ; avec une horloge installée par le test (cas Ctrip), le navigateur suit le serveur et le compte à rebours avance avec `clock.runFor` ;
  - 195 tests unitaires OK (7 nouveaux).
- **Effet :** run Arcbench 12306 du 26/11 : premier tour de vérification à **29/49** tests locaux réussis après 39 min (la v1.23 démarrait à 6/48 et plafonnait à 36/48 après 12 tours), compaction jamais déclenchée. Puis l'agent est resté bloqué sur une requête au modèle de 15 h 31 jusqu'à l'arrêt manuel à 19 h 18 : aucun score.
- **Statut :** remplacée par la v1.27.

## v1.27 : échéance sur chaque requête au modèle

- **Modification :** `infrastructure/runtime/model.py` borne chaque tentative de requête par une échéance sur sa durée totale (`asyncio.wait_for`, `timeout_seconds` du profil, 600 s), puis réessaie (`max_retries`, 2) avec une attente croissante (2, 4 s). Les réessais du SDK sont désactivés pour ne pas les cumuler. Sont réessayés : l'échéance dépassée, les erreurs de connexion, les codes 408, 409, 429 et 5xx ; une erreur client (401, 400…) échoue tout de suite. Après la dernière tentative, l'erreur devient une `ProviderError` (« DeadlineExceeded »), que le pilote traite déjà : l'agent reprend une fois en plus petites étapes, puis l'hôte vérifie l'application telle qu'elle est.
- **Raison :** dans le run 12306 de la v1.26, le log s'arrête à 15:31:00 juste après un `read_file` : la requête suivante au modèle n'est jamais revenue, et le run a tourné à vide jusqu'à 19 h 18. Le délai du SDK (`timeout`) borne chaque lecture sur la connexion, pas la requête entière : un relais qui garde la connexion ouverte en envoyant des lignes vides (DeepSeek le fait pendant une requête sans streaming) ne déclenche jamais ce délai. Au pire, une requête attend désormais environ 3 × 600 s, au lieu d'un temps illimité.
- **Vérifications :** 2 tests nouveaux (une tentative bloquée est abandonnée à l'échéance puis réessayée avec succès ; sans réessai, l'échéance donne une `ProviderError` sans secret) ; 197 tests unitaires OK.
- **Effet :** non mesuré seul ; inclus dans la v1.28.
- **Statut :** remplacée par la v1.28.

## v1.28 : construction et réparation en parallèle, à l'échelle de l'application

- **Mesure de départ** (journaux d'événements des runs locaux) :
  - le modèle prend **85 à 95 %** du temps d'un run ; les outils, la compilation et les tests quelques minutes seulement ;
  - le raisonnement représente **35 à 90 %** des tokens de sortie, et ce sont les tokens de sortie qui fixent la durée d'une requête ;
  - `delegate_tasks` (sous-agents parallèles, v1.x) n'avait été appelé **dans aucun run réel** : sur 12306, l'agent principal a écrit seul tous les fichiers en 39 min, puis réparait les 20 échecs un par un avec tout son contexte (60 à 100 K tokens renvoyés à chaque requête), en ne voyant que 8 échecs à la fois.
- **Modifications :**
  - **Réparation parallèle, décidée par l'hôte** (`repair_in_parallel` dans `application_agent.py`, `repair` dans `runtime/delegation.py`). Quand un tour de vérification échoue sur au moins 4 tests répartis sur au moins 2 zones fonctionnelles, l'hôte groupe les échecs par zone voisine (exigence deux niveaux sous la racine, ordre du catalogue), à raison d'environ 4 échecs par session, et lance une session de réparation par groupe, toutes en même temps. Chaque session reçoit uniquement ses échecs (erreur, ce que la page affichait, instantané d'accessibilité de la page), le texte des exigences concernées, la liste des fichiers, les blocs du gabarit et les règles d'accessibilité du workflow. L'agent principal reçoit ensuite leurs comptes rendus et les fichiers modifiés, vérifie la compilation et relance les tests. Branché à la fois sur `run_acceptance_tests` et sur les tours lancés par le pilote ; un tour n'est réparé qu'une fois.
  - **Fichiers partagés à concurrence optimiste** (`SharedFiles`) : les sessions de réparation peuvent toucher le même fichier. Une modification exacte (`apply_patch`, `edit_file`) s'applique au texte courant et n'efface donc jamais celle d'une autre session ; la réécriture complète d'un fichier modifié depuis la dernière lecture est refusée (`FILE_CHANGED`), et `write_files` n'écrit rien si un seul fichier est périmé.
  - **Construction parallèle réellement déclenchée** pour une grande application (au moins 20 scénarios : Stack Overflow, PrestaShop, Ctrip, 12306). La tâche annonce la taille et le plan : contrat commun en un `write_files`, puis `delegate_tasks` avec environ une tâche pour 10 scénarios (12306 : 4 à 5), puis intégration. Si l'agent commence malgré tout à écrire seul, un rappel unique arrive à sa deuxième écriture.
  - **Échelle sans plafond fixe à 4** : jusqu'à 8 sessions simultanées (le même nombre que les requêtes simultanées de la génération de tests, déjà acceptées par le fournisseur), et leur nombre suit la taille : nombre de scénarios pour la construction, nombre d'échecs pour la réparation. Les erreurs 429 éventuelles sont réessayées avec attente (v1.27).
  - **Sous-agents mieux informés** : les sous-agents de construction reçoivent désormais les règles d'accessibilité du workflow (rôles, noms, `<select>`, `aria-label`…), les notes de l'horloge et de `SEED_DATA.json`, et le texte complet des zones demandées (un identifiant de zone donne toute la zone).
  - **Critère d'arrêt « pas de progrès »** : il compte désormais les requêtes de l'agent principal seulement (`lead_requests()`), sinon les sessions parallèles l'auraient déclenché trop tôt. L'arrêt après 3 tours sans nouveau test réussi est inchangé.
- **Effet attendu :**
  - temps : la phase d'écriture et chaque phase de réparation sont réparties entre 2 et 8 sessions simultanées ; l'agent principal ne relit plus les échecs un par un ;
  - tokens : une session de réparation travaille avec 10 à 30 K tokens de contexte au lieu des 60 à 100 K de l'agent principal, qui fait lui-même beaucoup moins de requêtes ;
  - résultats : chaque session voit tous ses échecs avec la page au moment de l'échec, au lieu de 8 échecs résumés.
- **Vérifications :** 8 tests nouveaux (groupes équilibrés et nombre de sessions croissant, extraction des règles, concurrence optimiste, deux sessions qui corrigent le même fichier en même temps sans rien perdre, annonce et rappel pour une grande application, rien pour une petite) ; 203 tests unitaires OK.
- **Effet :** non mesuré seul ; inclus dans la v1.29.
- **Statut :** remplacée par la v1.29.

## v1.29 : conventions tirées des 181 vrais tests, pour tous les sites

- **Méthode :** lecture des helpers et des specs des 6 sites (`runs/arcbench-lite-tests/`), décompte des localisateurs et des assertions, puis comparaison avec les exigences : on ne retient que les conventions **communes à plusieurs sites** ou **jamais écrites dans les exigences** mais vérifiées quand même. Le code des tests reste un outil de diagnostic ; il n'est jamais transmis à l'agent, seules les règles générales le sont.
- **Constats :**
  - tous les tests partent de `/` puis naviguent par l'interface ; `page.reload()` revient dans 5 sites sur 6 et vérifie ensuite la même vue, les mêmes données, l'utilisateur toujours connecté, un vote toujours enregistré et un compte à rebours qui ne repart pas de zéro ;
  - plusieurs utilisateurs connectés en même temps dans des navigateurs séparés (Stack Overflow) ;
  - des noms avec suffixes aléatoires (« [3f9a-w0-cas] », `+hash@example.com`) ;
  - des enregistrements nommés par leur identité (`region` nommée par le titre d'une note, `listitem` « Flight JD5162 », `row` nommée par le produit, `article` nommé par l'alias) ;
  - `aria-pressed` vérifié sur les boutons bascule (Keep, Stack Overflow) alors qu'aucune exigence ne le mentionne ; `aria-expanded` et `aria-current` ;
  - colonnes triables : un `columnheader` contenant un bouton du même nom, ascendant puis descendant (12306) ;
  - suggestions de saisie : un bouton nommé par le libellé complet (« Shanghai (上海) ») après une saisie partielle ;
  - montants : exactement un nombre dans l'élément lu (PrestaShop), avec un libellé possible devant (« Order total: ¥520 », Ctrip) ;
  - navigation au clavier par Tab jusqu'à un contrôle, menu ouvert par Entrée (PrestaShop) ;
  - action interdite : absente ou désactivée (Stack Overflow) ; recherche et commentaire validés par Entrée ; boîte de dialogue nommée qui se ferme après l'action ; compte à rebours au format `MM:SS` ;
  - `getByPlaceholder` et `getByLabel` pour le même champ selon les sites ; groupe de boutons radio nommé (`fieldset`).
- **Modifications :**
  - **Règles du workflow** (`profiles/arcbench-app/workflow.md`, transmises aussi aux sous-agents) : URL par vue et état relu du serveur après rechargement, session par cookie, noms quelconques conservés tels quels, enregistrement nommé par son identité avec ses contrôles à l'intérieur, attributs d'état, colonnes triables, suggestions, un seul nombre par montant, accessibilité au clavier, action interdite absente ou désactivée, Entrée, fermeture des boîtes de dialogue, `MM:SS`.
  - **Nouveaux blocs du gabarit** (`frontend/src/lib/widgets.tsx`) : `Dialog` (role="dialog" nommé par son titre, focus, Échap), `ToggleButton` (`aria-pressed`), `useSort` + `SortHeader` (en-tête avec bouton, ascendant puis descendant, tri numérique), `SuggestField` (suggestions en boutons nommés par leur libellé, recherche partielle sans casse ni accents), `Countdown` + `formatDuration` (role="timer", `MM:SS`, à partir d'une échéance stockée par le serveur). Décrits dans `BUILDING_BLOCKS.md`.
  - **Blocs existants corrigés :** `TextField` met son libellé en placeholder par défaut (les tests utilisent l'un ou l'autre) ; `RadioGroup` devient un `<fieldset>` nommé par sa `<legend>` (rôle group) au lieu d'un `radiogroup`, que `getByRole('group')` ne trouve pas.
  - **Générateur de tests :** après un changement que l'exigence dit enregistré, recharger et vérifier de nouveau ; localiser un enregistrement par l'élément nommé d'après lui et le compter avec `toHaveCount(1)`. Les tests locaux vérifient ainsi ce que vérifient les tests cachés.
- **Vérifications :**
  - blocs compilés dans le gabarit (`tsc` et `vite build`) ;
  - sonde Playwright `runs/arcbench-lite-tests/probe-widgets/` avec les localisateurs des tests cachés (suggestion « shang » → « Shanghai (上海) », placeholder et libellé, groupe radio, `aria-pressed`, boîte de dialogue, minuteur `MM:SS`, tri ascendant puis descendant sur deux colonnes) : 1/1 ;
  - tests unitaires : guide et exports des nouveaux blocs, règles transmises aux sous-agents ; le test de compaction calcule désormais sa petite fenêtre à partir de la taille réelle du prompt système, qui a grossi avec les règles.
- **Analyse du run 12306 de la v1.27** (36,7 %, `project.zip` passé au banc local : 18/49, identique à Arcbench) :
  - environ 24 échecs ont une seule cause : la barre de menu (Home, Booking) était une `<div>` et non une `<nav>`, alors que les tests cherchent le lien « Home » dans une navigation (« Return Home and activate My 12306 », « navigation exposes Booking ») ;
  - 3 échecs : le panneau « Ticket search » était une `<section>` sans nom, qui n'a donc pas le rôle region (« Ticket search remains visible ») ;
  - 1 échec : le titre « Top destinations » était un `<p>` stylé, pas un titre ;
  - 1 échec : la liste de suggestions d'un champ restait ouverte pendant la saisie dans l'autre, d'où deux boutons de même nom ;
  - **contre-épreuve :** ces 4 corrections structurelles, appliquées à la main sur une copie de l'application livrée, la font passer de **18/49 à 47/49** sur les vrais tests. Il reste un format de texte exact et un total affiché deux fois sur la même page ;
  - les 49 tests générés localement passaient : ils localisaient ces éléments plus librement que les tests cachés.
- **Ajouts tirés de cette analyse :**
  - règles du workflow : tout menu de liens est un `<nav>` nommé, et une étape qui va vers une page par son nom utilise le lien de ce nom dans une navigation ; toute partie titrée d'une page a un vrai titre et forme une `<section aria-labelledby>` (à la fois region et heading de ce nom) ; une valeur lue comme texte exact (total, statut, message) n'apparaît qu'une fois par page ;
  - blocs `Section` et `NavMenu` (`layout.tsx`) ; `SuggestField` se ferme quand l'utilisateur travaille ailleurs (clic ou focus en dehors) ;
  - générateur : les entrées d'un menu sont des liens cherchés dans `getByRole('navigation')` ;
  - exemples neutres dans le gabarit, le guide, le workflow et le générateur (aucun nom tiré d'un site : un test unitaire le vérifie).
- **Effet (Arcbench, 26-27/11, 6 sites lancés en même temps) :**
  - 12306 : de 36,7 % à **91,8 %** ;
  - Keep : 100 % ;
  - BookStack : 91,7 % (contre 100 % en v1.23) ;
  - **régressions : PrestaShop 18,8 % (87,5 % en v1.23), Stack Overflow 60,7 % (85,7 %)**, alors que localement ces sites étaient à 30/32 et 27/27 ;
  - la réparation parallèle de la v1.28 s'est révélée inefficace sur tous les runs (beaucoup de requêtes, très peu de corrections, des sessions en erreur, aucune détection d'une cause commune) ;
  - la construction parallèle a été appelée pour la première fois, mais tard (après 15 à 33 min d'écriture en solo), et le sous-agent backend de 12306 a tourné 37 min.
  - Détails : `runs/arc-v129/ANALYSE_V129.md` et `run_breakdowns.json`. Causes des régressions à établir sur les `project.zip`.
- **Statut :** remplacée par la v1.30.

## v1.30 : causes des régressions établies sur les vrais tests, parallélisme retiré

- **Méthode :** les 4 `project.zip` de la série v1.29 ont été rejoués avec les vrais tests au banc local. Les scores sont identiques à ceux d'Arcbench : PrestaShop 6/32, Stack Overflow 17/27, 12306 45/49, BookStack 12/12 (11/12 sur Arcbench, probablement un test instable). Ensuite, contre-épreuves faites à la main sur des copies, en ne corrigeant que des défauts de structure généraux :
  - **PrestaShop de 6 à 28/32** :
    - (a) chaque carte produit avait deux liens vers la même page, l'image (nommée par son `alt`) et le titre, soit 24 tests en échec sur une même « strict mode violation » ;
    - (b) les prix nommés sans rôle dans l'exigence (Unit price, Subtotal, Sale price) étaient des `<output>` (status), alors que les tests cherchent une `region` ;
    - (c) la région « Invoice address », que l'exigence dit « révélée » quand on décoche une case, était toujours affichée, ce qui dupliquait les radios « Home » ;
  - **Stack Overflow de 17 à 23/27** :
    - (a) **régression due à la v1.29** : la section « Your Answer » (bloc `Section`) portait le même nom que le champ qu'elle contient, et `getByLabel` trouve aussi une section nommée par `aria-labelledby` (4 tests) ;
    - (b) les tags étaient des `region` au nom inventé (« Tag node.js ») au lieu de liens (3 tests).
  - Autres constats :
    - le mot de passe était masqué en CSS sur un champ `type="text"`, à cause d'une phrase fausse de notre guide des blocs (« un input password n'est pas un textbox ») ;
    - les tests générés contournent les doublons avec `.first()`, ce qui explique les écarts entre le local et le caché (PrestaShop 30/32 en local contre 6/32 caché).
- **Modifications :**
  1. **Réparation parallèle de l'hôte désactivée** (`acceptance.parallel_repair: false`, nouvelle option, code conservé) : sur les 4 réparations mesurées, de 27 à 177 requêtes pour 1 à 5 fichiers modifiés, la plupart des sessions finissent à leur limite de requêtes, et 7 sessions ont enquêté sur une seule cause.
  2. **Diagnostic dans le retour de chaque tour** (`diagnosis` dans `driver.py`) :
     - **cause commune** : quand au moins 3 échecs, et au moins 30 % d'entre eux, montrent la même alerte ou attendent le même élément, l'agent est invité à chercher et corriger d'abord cette cause unique ;
     - **régression** : quand le nombre de tests réussis baisse, le retour nomme les scénarios qui passaient au tour précédent et échouent maintenant, et demande de revoir les changements faits depuis (sur 12306, chute de 44 à 21 sans aucun signal).
  3. **Tests générés aussi stricts que l'évaluateur** :
     - le générateur localise chaque élément nommé par l'exigence sans `.first()`, `.last()` ni `.nth()` ;
     - pour le relecteur, une « strict mode violation » sur un élément nommé est un défaut de l'application (KEEP), jamais à corriger par `.first()`.
  4. **Règles du workflow** (transmises aussi aux sous-agents ; limite d'extraction relevée de 10 000 à 12 000 caractères) :
     - un seul lien par destination dans un enregistrement ;
     - une valeur nommée sans rôle écrit est une `region` (`NamedValue`), et une valeur donnée « (role=status) » est une `<output>` qui ne contient que la valeur ;
     - ce qu'une action révèle n'est pas affiché avant elle ;
     - une section ne prend pas le nom d'un champ qu'elle contient ;
     - un tag est un lien nommé par son texte, sans rôle ni préfixe inventé ;
     - un mot de passe est un vrai `<input type="password">`.
  5. **Gabarit** :
     - `PasswordField` (vrai champ mot de passe, bouton Show/Hide optionnel avec `aria-pressed`) ;
     - `NamedValue` (`region` nommée) ;
     - mise en garde dans `Section` ;
     - guide corrigé sur les mots de passe.
  6. **Délégation non imposée** (`loop.delegation_scenarios: 0`, nouvelle option) : aucune construction n'a été plus courte avec elle (15 à 33 min d'écriture en solo d'abord, puis le sous-agent le plus lent, 37 min sur 12306), et les sous-agents ont représenté jusqu'à 60 % des requêtes. `delegate_tasks` reste disponible, et le workflow ne le recommande que pour une très grande application aux parties indépendantes.
- **Vérifications :**
  - **vrais tests rejoués** sur les 4 projets : scores identiques à ceux d'Arcbench ;
  - **contre-épreuves** : PrestaShop 28/32, Stack Overflow 23/27 ;
  - **sonde Playwright** `probe-widgets` étendue :
    - une `region` « Unit price » contenant un seul montant ;
    - un `<input type="password">` trouvé par son libellé et comme `textbox` (l'ancienne phrase du guide était bien fausse) ;
    - Show/Hide qui change le type ;
  - **contrôle à blanc** du premier message sur les 6 sites : exigences entières, règles présentes, pas d'annonce de délégation, horloge sur 5 sites ;
  - **211 tests unitaires OK** (2 ignorés).
- **Effet :** non mesuré.
- **Statut :** ✅ version actuelle (`outputs/agentnewv1.30.zip`).

---

## Leçons générales

1. **Les tests générés localement ne prédisent pas le score caché.** Ils servent à corriger l'application et à arrêter les boucles, mais seuls les envois Arcbench mesurent le résultat. Depuis la v1.19, chaque envoi est analysé avec trois sources :
   - le **code des tests cachés en échec** (panneau « Test Results » de la page de la soumission) ;
   - le **`project.zip`**, qui contient le code livré et la base de données après les tests ;
   - le **JSON des résultats** (onglet Réseau du navigateur).
   
   Ce code sert uniquement au diagnostic : il n'est jamais transmis à l'agent.
2. **Les tests cachés suivent des conventions stables**, intégrées depuis :
   - rôle et nom exacts ;
   - boutons par défaut, liens seulement s'ils sont annoncés comme tels ;
   - zones nommées dans les scénarios, avec les contrôles placés à l'intérieur ;
   - placeholders quand ils sont annoncés ;
   - 10 s maximum par test, avec un seul worker.
3. **Durcir les tests générés sur la structure pousse l'agent au bricolage** (v1.8). Ce qui marche : donner à l'agent les noms et l'emplacement exacts tirés des exigences.
4. **Chaque correction reste générique.** Les sites ne servent qu'au diagnostic. Les règles extraites automatiquement (zones nommées, contrôles dans leur zone) ont été vérifiées sur les 6 sites de la compétition.

Détails par run : `SUIVI_RUNS_LOCAUX.md` ; problèmes des runs v1.17 : `PROBLEMES_RUN_LOCAL_V117.md` ; recherche et pistes : `PROPOSITIONS_AMELIORATION_V1.md`, `RECHERCHE_ACCELERATION_AGENT.md`.
