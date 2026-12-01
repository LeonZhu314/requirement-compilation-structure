# Améliorations à tirer de « lean compiler v4.4 »

Étude de `lean-compiler-v4.4.zip` (extrait dans `runs/lean-v4.4/` : `main.py`, 2 014 lignes ; `scenarios.py`, 842 lignes). Rien n'est mis en place : cette liste sert à choisir.

## 1. Ce que fait lean v4.4, en bref

| Étape | lean v4.4 | Notre agent (v1.39) |
|---|---|---|
| Application | **Un seul fichier** `app.py` : Python standard, rendu serveur, formulaires HTML, presque pas de JavaScript | Gabarit React + backend TypeScript, plusieurs dizaines de fichiers |
| Écriture | **2 brouillons complets en parallèle** (température 0 et 0,4), chacun en un seul appel avec raisonnement ; le meilleur est gardé | Une boucle d'agent : 110 à 170 requêtes, chacune renvoie toute la conversation (environ 64 K tokens d'entrée) |
| Tests locaux | Scénarios traduits en **petit langage JSON** (10 scénarios par appel, en parallèle, **pendant** l'écriture des brouillons), exécutés par un moteur maison dans Chromium | Tests Playwright TypeScript générés (20 requêtes, environ 400 s), relus et corrigés par le modèle (32 requêtes sur PrestaShop v1.37) |
| Contrôles sans modèle | **Robot d'exploration** : il visite toutes les pages, connecté ou non, soumet les formulaires et signale doublons, noms manquants, mauvais rôles, comptes de démonstration qui ne se connectent pas, etc. | Aucun : tout passe par les tests générés |
| Réparation | Appels **sans historique** (exigences + fichier actuel + liste des problèmes), réponses en blocs SEARCH/REPLACE, plusieurs appels en parallèle, raisonnement `low` | L'agent répare dans sa conversation, qui grossit |
| Fin | Meilleure version gardée (score de gravité) ; arrêt quand un tour corrige moins de 4 scénarios ; échéance de 40 min ; une relecture finale sans raisonnement, annulée si elle aggrave | Arrêt sur succès, échecs persistants ou 3 tours sans nouveau record |

## 2. Améliorations possibles, par priorité

Pour chaque idée : ce que fait lean, ce que cela corrigerait chez nous (avec les runs où on l'a vu), le coût et le risque.

### Priorité 1 : forte économie ou cause directe de nos échecs récents

**1.1. Contrôles déterministes de l'application, sans modèle (robot d'exploration)**
- lean (`_check_app`, `crawl`, `main.py:898-1062` et `1397-1592`) : en quelques secondes et sans aucun token, il vérifie sur toutes les pages accessibles :
  - deux éléments visibles avec le même rôle et le même nom dans un même conteneur (mode strict) ;
  - un nom exigé `"X"(role=r)` rendu avec un autre rôle (« must have role=link but is rendered as a button on … ») ;
  - un nom exigé introuvable sur toutes les pages ; un rôle explicite exigé (`menu`, `tab`, `status`…) jamais posé ;
  - un `aria-label` qui remplace un texte visible exigé ;
  - le même texte utilisé comme nom d'un conteneur et comme libellé d'un champ (`getByLabel` trouve deux éléments) ;
  - un contrôle composé d'icônes seulement, sans nom lisible ;
  - une entrée de navigation exigée rendue seulement dans le corps de la page ;
  - les données de démonstration absentes, et chaque compte de démonstration qui ne se connecte pas ;
  - le nom affiché après connexion absent ou en double ;
  - « returns to X » sans titre `h1` exactement X ;
  - un sous-menu révélé au survol absent du HTML, ou fermé sur ses propres pages.
- Chez nous, cela aurait signalé **dès le premier tour, sans test généré** :
  - le lien « Terms and conditions » rendu en bouton (PrestaShop v1.37) ;
  - « Orders » en bouton (Ctrip v1.37, 7 tests) ;
  - le doublon « CLOTHES »/« Clothes » (PrestaShop v1.35, 27 tests) ;
  - le conflit `Section`/champ de la v1.29.
- Coût : écrire l'équivalent pour un rendu React. Il faut un vrai navigateur, car nos pages sont rendues en JavaScript. On peut parcourir l'arbre d'accessibilité de Playwright (`page.accessibility.snapshot` ou `ariaSnapshot`) au lieu d'un analyseur HTML. Risque faible : ce sont des constats, l'agent décide.

**1.2. Les noms et rôles exigés comme contrat vérifié par l'hôte**
- lean (`obligations`, `main.py:346`) extrait `"Nom"(role=x)` et les titres écrits en prose (`title "X"`), puis vérifie chacun.
- Nous extrayons déjà ce contrat (`interface_contract`), mais seulement pour le donner au générateur de tests. Depuis la v1.39, il sert aussi à refuser d'écarter un test. Un contrôle direct « ce nom avec ce rôle existe sur au moins une page » ne dépendrait plus de la qualité des tests générés.
- Coût faible, une fois 1.1 en place.

**1.3. Ne jamais imposer un rôle que l'exigence n'écrit pas**
- lean (`unsupported_roles`, `main.py:772`) remplace par `link|button`, dans ses propres tests, tout rôle de widget (`menuitem`, `tab`, `treeitem`, `switch`) que les exigences n'écrivent jamais. `split_combined` sépare les noms composés (« Log in and Register »).
- C'est la cause exacte des oscillations de Ctrip v1.37 : nos tests exigeaient tantôt `button`, tantôt `link`, tantôt `menuitem` pour « Orders ». La v1.38 signale le conflit ; lean l'empêche à la source.
- Coût faible : post-traiter nos tests générés (remplacer `getByRole('menuitem'|'tab'…, {name})` par un `.or()` quand l'exigence ne cite pas ce rôle). Risque : relâcher un test qui avait raison. Le rôle écrit dans l'exigence reste donc toujours strict.

**1.4. Raccourcir les exigences envoyées au modèle**
- lean (`condense`, `deduplicate`, `main.py:254-317`) retire les images intégrées, les lignes « References » et « Step », et **remplace les longues lignes répétées par « … (same as earlier) »**. Les mêmes données de démonstration en JSON reviennent dans chaque « Given ».
- Chez nous, les exigences forment l'essentiel du préfixe d'environ 40 K tokens renvoyé à chaque requête. **Mesure sur le `requirements.md` de Ctrip** : 90 919 caractères, dont **32 083 (35 %) sont des répétitions** de lignes de plus de 120 caractères. La même liste de commandes en JSON revient 5 fois.
- Gain estimé : sur Ctrip, environ 8 K tokens par requête, soit de l'ordre de 10 à 15 % des tokens d'entrée d'un run, pour un changement local dans la construction de la tâche. Risque faible : `read_requirement` donne toujours le texte complet.

**1.5. Raisonnement selon le rôle de l'appel**
- lean : raisonnement complet pour le brouillon, `low` pour les réparations, aucun pour la relecture finale. Il a **mesuré** sur 12306, à brouillons et tests identiques : `low` raisonne 840 tokens au lieu de 7 109 pour la même réponse, coûte 0,96 au lieu de 1,68 CNY, et donne un meilleur résultat (tests 84 contre 80).
- Chez nous, le raisonnement représente 72 à 75 % des tokens de sortie, et le temps du modèle est proportionnel aux tokens de sortie. C'est notre expérience A/B en attente : lean apporte une mesure qui va dans le sens de `low` pour les réparations.
- Coût faible (réglage par type de requête), risque à mesurer sur 1 ou 2 sites.

### Priorité 2 : architecture, gros gain possible mais changement important

**2.1. Un brouillon complet en un seul appel avant la boucle d'agent**
- lean écrit toute l'application en une réponse (jusqu'à 60 K tokens de sortie, plus 64 K de marge pour le raisonnement), en streaming pour passer le proxy qui coupe à 180 s.
- Chez nous, la phase d'écriture initiale prend environ 30 min et 40 à 60 requêtes de 64 K d'entrée (PrestaShop v1.37 : premier tour de vérification à 27 min). Un brouillon multi-fichiers en une réponse (`<<<FILE chemin … FILE>>>`), puis la boucle actuelle pour réparer, ferait l'essentiel du travail en 1 ou 2 requêtes.
- Risque : gabarit React plus long à écrire d'un bloc qu'un `app.py` ; réponse coupée si trop longue. Possible par zones (backend, puis une réponse par groupe de pages), en parallèle.

**2.2. Deux brouillons en parallèle, garder le meilleur**
- lean écrit deux brouillons en même temps (températures 0 et 0,4), les vérifie tous les deux et garde celui de gravité la plus faible. Un troisième est écrit si les deux échouent.
- Chez nous, la variance d'un run à l'autre est notre plus gros problème : PrestaShop 93,8 % puis 15,6 % avec la même logique. Choisir entre deux brouillons réduit directement ce risque. Le coût est raisonnable seulement si 2.1 rend un brouillon bon marché.

**2.3. Réparations sans historique, en parallèle**
- lean (`check_and_repair`, `main.py:1799`) : chaque appel de réparation reçoit seulement les exigences, le fichier actuel et la liste des problèmes. Les 3 problèmes les plus lourds ont chacun leur appel, plus un appel pour le reste, tous en parallèle, puis les blocs SEARCH/REPLACE sont appliqués dans l'ordre. Une même demande répétée passe à la température 0,6 pour ne pas obtenir la même réponse.
- Chez nous, 97 % des tokens sont de l'entrée, parce que chaque requête renvoie la conversation. Nous avons `parallel_repair` (désactivé depuis la v1.30, car il donnait de moins bons résultats) ; lean montre une variante plus simple : sans outils, sur le fichier complet, en une réponse.
- Point de vigilance : notre application fait plusieurs fichiers ; il faudrait envoyer seulement les fichiers concernés (nos `source_hints` les donnent déjà).

**2.4. Langage de test JSON au lieu de TypeScript généré**
- lean (`scenarios.py`) : `goto`, `login`, `click {role,name,within}`, `fill`, `check`, `select`, `expect`, `expect_absent`, `expect_text`, `expect_state`, `reload`, au plus 14 étapes par scénario. Le moteur applique lui-même les conventions : nom exact, un seul élément, rôle tiré des exigences.
- Ce que cela changerait chez nous :
  - les conventions des tests cachés (insensible à la casse dans la navigation, strict, titres, régions) seraient codées **une fois dans le moteur**, au lieu d'être répétées dans le prompt AUTHOR, que le modèle suit plus ou moins bien ;
  - plus de compilation TypeScript ni de « Test not found » ;
  - plus besoin des relectures (32 requêtes sur PrestaShop v1.37) ;
  - une sortie beaucoup plus courte, donc une génération plus rapide (400 s aujourd'hui) ;
  - la génération pourrait se faire pendant l'écriture de l'application.
- Risque : moins expressif (minuteries, horloge, plusieurs utilisateurs). On peut garder TypeScript en secours pour les scénarios que le JSON ne couvre pas, comme lean le fait en les marquant « skipped ».

**2.5. Garder la meilleure version et annuler une aggravation**
- lean calcule un score de gravité (un problème touchant un nom très cité dans les exigences pèse plus lourd, une connexion cassée pèse 10, une application qui ne démarre pas 10 000) et **réécrit la meilleure version** à la fin. La relecture finale est annulée si elle aggrave les contrôles.
- Chez nous, le diagnostic signale les régressions (v1.33), mais rien ne revient automatiquement au meilleur point de contrôle. Ctrip v1.37 a fini à 43-46/50 après avoir été meilleur à un tour antérieur. Nos points de contrôle git existent déjà : il suffirait de restaurer celui du meilleur tour quand le dernier est moins bon.
- Coût faible, risque faible.

### Priorité 3 : règles de prompt que lean a et que notre workflow n'a pas (ou partiellement)

Vérifié par recherche dans `profiles/arcbench-app/workflow.md`. Chaque règle est générale.

| Règle lean (`SYSTEM_PROMPT`, `main.py:129-207`) | Chez nous |
|---|---|
| Le `textContent` colle les éléments voisins sans espace (`<span>G101</span><div>Beijing</div>` se lit « G101Beijing ») : toujours mettre un espace entre deux éléments de texte voisins | Absent |
| Un bouton d'envoi ne partage pas son nom avec une entrée de navigation de la même page (« Sign in » dans l'en-tête pendant que le formulaire « Sign in » est affiché) : l'entrée de navigation devient un lien ou disparaît sur cette page | Absent (lean pèse ce problème 10) |
| Pas d'élément posé sur un autre (`absolute`, `fixed`, `sticky`, `z-index`, marges négatives), sauf une boîte de dialogue ouverte : un élément qui couvre un bouton fait échouer chaque clic | Absent |
| L'ordre « récent » repose sur une séquence entière croissante, pas sur l'horodatage (beaucoup d'événements tombent sur la même seconde, ou sur l'horloge fixée) | Absent |
| Les tests rejouent leur préparation avec le même compte : recréer un élément du même nom chez le même propriétaire met à jour l'existant au lieu d'en ajouter un second ; ajouter le même produit au panier augmente la quantité | Partiel (« duplicate » cité 2 fois) |
| L'unicité d'un champ (passeport, nom de liste) se vérifie seulement parmi les éléments du même utilisateur | Absent |
| L'entrée d'un parcours en plusieurs étapes (« Proceed to checkout ») repart toujours de la première étape, ouverte à la saisie | Partiel |
| L'état d'interface (barre latérale repliée, vue liste ou grille, thème) appartient au visiteur (URL ou cookie), jamais à une variable globale ou à la base | Absent |
| Ce qui se révèle au survol est déjà dans le HTML, dans le même conteneur, affiché en CSS par `:hover` et `:focus-within` ; le sous-menu de la section courante est ouvert sur ses propres pages | Partiel (le survol est cité une fois) |
| Un compteur d'un contrôle (panier, non lus) est à l'intérieur du contrôle, qui porte `aria-label` avec son nom exact | Présent en partie |
| Les titres écrits en prose (`the title "Train Information:"`) sont des titres exigés (12306 : 27 tests perdus sur ce titre dans un de leurs runs) | Absent de nos contrôles |

### Priorité 4 : robustesse et petites économies

- **Échéance globale** (`AGENT_DEADLINE` = 40 min) : plus aucun tour de réparation après l'échéance, la meilleure version est gardée. Nos runs durent 64 à 161 min. Une échéance souple (par exemple 75 min) bornerait les pires cas.
- **Arrêt sur plateau** : arrêt quand un tour corrige moins de 4 scénarios, après 2 tours. Chez eux, les tours 3 et 4 de 12306 coûtaient 35 % du run pour passer de 22 à 18 échecs. Notre arrêt (3 tours sans record, échecs persistants) est proche mais plus tardif.
- **Plus de tours seulement si l'application est grande** : 2 tours de réparation par défaut, +2 au-delà de 60 problèmes.
- **Pondération des problèmes** par le nombre de fois où le nom apparaît dans les exigences, pour classer le retour de tour. Notre diagnostic regroupe les causes communes, mais ne classe pas les échecs par impact.
- **Contrôle de charge** : 8 connexions simultanées, recherche de « database is locked ». Peu utile avec notre backend synchrone, à vérifier.
- **Contrôle d'isolation** : un visiteur A change l'interface et le visiteur B ne doit rien voir changer, car les tests tournent en parallèle.
- **Contrôle des réponses HTTP** : `Content-Length` en double, connexion réutilisée cassée.
- **Choix d'un modèle de secours** en cas de 403 (modèle refusé) : chez eux, `deepseek-v4-flash` a été refusé pendant un temps.
- **Test de transport au démarrage**, en arrière-plan, qui journalise les styles de requête qui répondent : diagnostic seulement.

## 3. Ce qu'il ne faut pas copier

- **L'architecture Python standard à fichier unique, sans JavaScript.** Elle est pensée pour un brouillon en une réponse. Notre gabarit React, avec ses blocs (`Dialog`, `MenuButton`, `Section`, `NamedValue`…), porte des conventions qui nous ont fait gagner des points. Changer de pile serait une réécriture complète de l'agent et des règles. À n'envisager que si 2.1 et 2.2 échouent avec notre gabarit.
- **Le JavaScript limité à un script imposé.** Il marche pour du rendu serveur, pas pour notre frontend.
- **La relecture « exécuter les scénarios dans sa tête ».** Utile sans tests réels ; nous exécutons de vrais tests.

## 4. Proposition d'ordre de mise en place

Une étape à la fois, chacune mesurée sur un site avant la suivante :

1. **1.4** (exigences raccourcies) et **2.5** (retour à la meilleure version) : petits changements locaux, gain sûr.
   ✅ Fait en v1.40 (2026-11-29). Gain mesuré sur les exigences envoyées : Ctrip −15 %, PrestaShop −10 %, 12306 −4 %, les autres sites 0 à 3 %.
2. **1.3** (pas de rôle de widget non écrit dans nos tests) et les règles de la **priorité 3** : prompt et post-traitement.
   ✅ Fait en v1.41 (2026-11-29). Le rôle d'origine reste accepté à côté du lien et du bouton ; la règle « recréer met à jour » n'est pas reprise.
3. **1.5** (raisonnement `low` pour les réparations) : c'est l'expérience A/B, sur un site.
   ✅ Préparé en v1.42 (2026-11-29). Nous étions déjà en `low` partout. Ajout du décompte par type de requête et du réglage `acceptance.test_reasoning`. Variante `outputs/agentnewv1.42-tests-sans-raisonnement.zip` à comparer à `outputs/agentnewv1.42.zip`.
4. **1.1** et **1.2** (contrôles déterministes par l'arbre d'accessibilité) : le plus gros gain de fiabilité, travail moyen.
   ✅ Fait en v1.43 (2026-11-29) : contrôle statique des rôles exigés et exploration anonyme des pages rendues (doublons, titres répétés). Trois défauts réels retrouvés, aucun faux positif sur 9 projets. Le contrôle des noms absents a été écarté : il ne donnait que du bruit.
5. **2.1**, **2.2**, **2.3** (brouillon d'un bloc, deux brouillons, réparations sans historique) : le plus gros gain de temps et de tokens, à prototyper à part.
   ✅ 2.1 fait en v1.44 (2026-11-29), en plusieurs requêtes parallèles plutôt qu'une seule (fondation puis pages, chacune sous la limite de sortie, sans streaming). Brouillon seul mesuré : Ctrip 45/50, PrestaShop 21/32, en environ 5 minutes. 2.2 et 2.3 sont reportés en attendant les mesures Arcbench de la v1.44.
6. **2.4** (tests en JSON) : seulement si les tests générés restent la principale source d'erreurs après l'étape 4.
   ⏸ Pas commencé : la condition sera à juger sur les runs Arcbench de la v1.44.
