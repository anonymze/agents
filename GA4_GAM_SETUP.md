# Configurer et auditer GA4 + Google Ad Manager

Guide pour agents, applicable aux sites web. Établi le 8 octobre 2026 à partir des audits EventMedia et de la documentation Google. Les menus, droits et politiques évoluent : revalider les sources avant une nouvelle configuration.

## Mode d'emploi

Suivre les étapes dans l'ordre. Pour chaque site, produire une fiche de configuration et des preuves datées. Une vérification réussie sur un domaine ne valide pas les autres sites du même réseau.

- **Nouveau projet** : exécuter les étapes 1 à 8.
- **Audit ou incident** : relever l'existant, utiliser le diagnostic de l'étape 7 et exécuter les scénarios concernés. Une demande d'audit reste en lecture seule.
- **Projet EventMedia** : lire aussi [le bilan et les points d'entrée du code](ga4-gam/references/echo-eventmedia.md).
- **Réglage Google à appliquer** : consulter [les références officielles vérifiées](ga4-gam/references/google.md), puis la page Google correspondante.

Respecter le périmètre autorisé dans la session. Une recette documentaire n'autorise pas à publier un message CMP, modifier une campagne ou déployer du code. Si ces actions sont autorisées, les réaliser et les vérifier ; sinon, préparer les valeurs exactes et identifier ce qui reste à publier.

## 1. Identifier le projet et les responsabilités

Remplir ce relevé avec des valeurs observées, sans mots de passe ni jetons :

```yaml
site:
  nom: A_RELEVER
  domaine_canonique: A_RELEVER
  autres_domaines_et_preprod: []
  langues: []
  parcours: [accueil, article, rubrique, compte]
ga4:
  compte: A_RELEVER
  propriete_numerique: A_RELEVER
  flux_web_numerique: A_RELEVER
  measurement_id: G-A_REMPLACER
  integration: direct_ou_gtm
  gtm_container_id: null
  fuseau: A_RELEVER
  devise: A_RELEVER
  filtres_et_etats: []
  identite_reporting_et_modelisation: A_RELEVER
gam:
  reseau: A_RELEVER
  edition_standard_ou_360: A_RELEVER
  fuseau: A_RELEVER
  devise: A_RELEVER
  liaison_ga4: A_VERIFIER
cmp:
  fournisseur: A_RELEVER
  message_et_version_publiee: A_RELEVER
  domaines_et_langues: []
  zones_geographiques: []
  consent_mode_ads: A_RELEVER
  consent_mode_analytics: A_RELEVER
  politique_avant_choix_et_hors_zone: A_DECIDER
  mode_ga4: base_ou_avance
acces:
  ga4: lecture_ou_modification
  gam: lecture_ou_modification
  cms: lecture_ou_modification
  reseau_navigateur: non_teste
  pays_reellement_testables: []
```

Les quatre identifiants GA4, GTM, réseau GAM et chemin d'inventaire ne sont pas interchangeables. Exemple : `G-ABC...` désigne une destination Analytics ; `/123456/site/banniere` désigne un bloc GAM.

| Sujet | Où configurer ou corriger |
| --- | --- |
| Propriété, flux, filtres, mesures améliorées, rapports | GA4 |
| Association de GA4 au réseau publicitaire | Liaison GA4/GAM, avec les droits requis |
| Message Google, langues, domaines, zones, finalités | GAM > Confidentialité et messages, ou CMP choisie |
| Créations, formats actifs, calendrier, ciblage, priorité | GAM, côté régie |
| Chemin de bloc, tailles sélectionnées, emplacements activés | Admin du site si ces champs existent |
| Catalogue absent de l'admin, responsive, intégration CMP, tags, navigation | Code du front et éventuellement schéma/API/admin |
| Politique de consentement, finalités et périmètre régional | Décision du propriétaire, traduite dans CMP et code |

Google Ads est le produit d'achat de publicité : ce n'est pas l'endroit où réparer l'inventaire éditeur de ce guide.

**Terminé lorsque** les identifiants, domaines, droits, propriétaires des réglages et inconnues sont consignés. Un bouton grisé prouve une action indisponible ; il ne prouve pas à lui seul la cause du blocage.

## 2. Définir la politique de consentement par zone

Séparer trois notions : zone où la CMP présente un choix, pays où une campagne GAM peut diffuser, et emplacement dans la page. Le réglage CMP "Toutes les zones géographiques" concerne le premier uniquement.

Compléter une matrice avec le propriétaire avant de changer le comportement :

| Zone à couvrir | Message présenté | Avant choix | Après accord | Après refus / retrait |
| --- | --- | --- | --- | --- |
| EEE, Royaume-Uni, Suisse | CMP et finalités définies | Défauts explicites | Seulement les finalités accordées | Refus respecté |
| États-Unis, États pertinents | Message/politique adaptés, y compris dispositifs US si requis | Politique explicite | Décision effectivement transmise | Opt-out et retrait vérifiés |
| Canada | Politique explicite, test distinct | À spécifier | À vérifier | À vérifier |
| Autres pays de l'audience | Politique explicite | À spécifier | À vérifier | À vérifier |

Ces groupes sont une matrice technique de test, pas une qualification juridique de tous les pays ou territoires. Un test américain ne valide pas le Canada.

Deux architectures possibles :

1. **Choix explicite mondial** : défauts refusés partout ; CMP configurée pour proposer le choix partout ; décisions transmises aux tags. C'est l'option à évaluer en premier pour un site déjà construit sur des défauts globaux refusés.
2. **Politique régionale** : messages et défauts régionaux explicitement définis, avec un responsable de leur validation. Chaque pays hors message possède un comportement voulu et testé.

`NOT_APPLICABLE` signifie que ce recueil ne s'applique pas ; ce n'est ni un accord du visiteur ni une commande `granted`. CMP absente, bloquée ou lente : conserver le comportement prévu pour l'absence de décision. Un délai expiré ne crée pas un consentement.

Afficher le message européen partout ne configure pas automatiquement les dispositifs américains, GPP ou toutes les obligations locales. Voir [CMP et couverture géographique](ga4-gam/references/google.md).

**Terminé lorsque** aucun pays cible n'a un état implicite et que chaque finalité a un propriétaire et une règle avant/après décision. Si la décision manque, consigner ce manque et poursuivre l'inventaire technique.

## 3. Configurer la CMP et le Consent Mode

Dans la CMP Google : vérifier le bon réseau, les domaines, langues, boutons, lien de confidentialité, statut publié et ciblage de chaque message. Contrôler les options de Consent Mode publicitaire **et** Analytics ; une seule option cochée ne valide pas les deux usages. Relever aussi les variantes, expériences et options d'optimisation de couverture pour savoir quel message est réellement montré.

| Signal | Ce qu'il contrôle |
| --- | --- |
| `analytics_storage` | Stockage pour la mesure Analytics |
| `ad_storage` | Stockage publicitaire |
| `ad_user_data` | Envoi de données utilisateur à Google à des fins publicitaires |
| `ad_personalization` | Personnalisation publicitaire |

Dans l'intégration : poser les défauts avant les tags dépendants ; désigner une seule autorité pour les décisions ; vérifier restauration du choix, choix partiel et retrait. Avec GTM, vérifier l'initialisation du consentement et les exigences de chaque tag. Un tag tiers ne respecte pas nécessairement le Consent Mode automatiquement. [Implémentation Google](https://developers.google.com/tag-platform/security/guides/consent).

| Mode GA4 choisi | Avant décision / après refus | Après accord Analytics |
| --- | --- | --- |
| Base | Tag bloqué, pas de collecte GA4 via ce tag | Tag chargé |
| Avancé | Tag chargé avec signaux sans cookies de mesure | Mesure avec stockage autorisé |

Le mode avancé transmet des données. Il n'est pas synonyme d'anonymat ni d'exemption générale au consentement. Le choix du mode suit la politique retenue. La possibilité de diffuser une annonce après refus Analytics doit être évaluée séparément selon les signaux publicitaires. [Modes Google](https://developers.google.com/tag-platform/security/concepts/consent-mode).

Prévoir un accès permanent aux paramètres et vérifier son fonctionnement dans toutes les zones retenues. Tester une page sans publicité : si le chargeur CMP dépend de GPT, le message doit encore fonctionner là où un choix Google est nécessaire. Une bannière limitée aux vidéos/contenus externes ne doit pas accorder Analytics implicitement.

**Terminé lorsque** la version publiée produit les quatre états attendus, y compris après retrait et hors Europe. Un brouillon enregistré ou une capture de cases cochées ne suffit pas.

## 4. Configurer GA4 et la liaison GAM

1. Vérifier la propriété et le flux avec le propriétaire. Réutiliser le bon historique lors d'une migration ; ne pas créer une nouvelle propriété par réflexe. Renseigner la destination dans le site, contrôler domaine canonique, fuseau et devise.
2. Choisir qui envoie GA4 : intégration directe ou conteneur GTM. Si les deux existent, attribuer chaque destination/événement pour éviter les doublons. Examiner aussi plugins historiques, snippets et sous-domaines.
3. Choisir une seule stratégie de `page_view` pour la navigation sans rechargement : mesure améliorée sur changements d'historique ou émission manuelle. Vérifier URL, titre et référent sur deux articles successifs de la même rubrique. En manuel, `send_page_view: false` ne désactive pas à lui seul les vues d'historique de la mesure améliorée. [SPA Google](https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications), [pages vues](https://developers.google.com/analytics/devguides/collection/ga4/views).
4. Relever les filtres de données, leur portée et leur état. Tester les exclusions avant activation : les données exclues par un filtre actif ne seront pas récupérées. Isoler préprod et visites techniques sans masquer une erreur de flux. [Filtres GA4](https://support.google.com/analytics/answer/13296761?hl=fr).
5. Définir les événements métier et paramètres utiles. Les paramètres standards disposent de leur traitement standard ; un paramètre spécifique comme `site_language` nécessite une définition personnalisée pour son exploitation comme dimension. Vérifier qu'il est réellement envoyé. Éviter données personnelles et identifiants individuels dans les URLs, UTM et dimensions. [Dimensions personnalisées d'événement](https://support.google.com/analytics/answer/14239696?hl=en).
6. Relever conservation, identité de reporting et statut de modélisation. L'identité Mélangée rend la modélisation utilisable lorsqu'elle est disponible ; elle ne rend pas la propriété éligible par elle-même. Les seuils et délais figurent dans [les références](ga4-gam/references/google.md).
7. Dans les associations de produits, vérifier/créer la liaison avec le bon réseau GAM si autorisé. Contrôler les prérequis actuels et l'installation des tags web Google + GPT sur les pages concernées. Confirmer ensuite les données d'annonces de l'éditeur. [Intégration GA4/GAM](https://support.google.com/analytics/answer/9691421?hl=fr).

Google Signals, personnalisation publicitaire et association Google Ads sont des décisions supplémentaires, pas des boutons à activer pour réparer des comptes d'impressions. Les données géographiques GA4 sont approximatives ; elles ne certifient pas le pays de chaque visite. [Google Signals](https://support.google.com/analytics/answer/9445345?hl=fr), [dimensions géographiques](https://support.google.com/analytics/answer/9268042?hl=fr).

**Terminé lorsque** une page vue contrôlée part vers la bonne destination, la navigation n'en double pas le nombre et la liaison au bon réseau est vérifiée. Qualité de balise "Excellente" ne signifie pas recette complète réussie.

## 5. Aligner inventaire, admin, front et campagnes GAM

Créer une ligne par emplacement réel et par contexte :

| Page / emplacement | Mode | Chemin GAM exact | Tailles ordinateur | Tailles mobile | Seuil responsive | Création active compatible | Résultat |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Article / bannière | GAM | `/RESEAU/site/banniere` | 728x90 | 320x100 | À lire dans le code | À contrôler dans GAM | À tester |
| Article / pavé | GAM | `/RESEAU/site/pave` | 300x250, 300x600 | Selon choix éditorial et mise en page | À lire dans le code | À contrôler dans GAM | À tester |

Ces tailles sont des exemples, pas un catalogue universel. Le nom d'un bloc, même s'il contient `300x250`, ne décrit pas forcément la taille réellement servie.

Pour chaque ligne :

1. Vérifier activation, contexte de page, héritages/surcharges par rubrique et mode GAM ou média direct dans l'admin.
2. Relier le chemin complet au vrai bloc du bon réseau GAM. Un champ vide utilisant un chemin par défaut ne crée pas ce bloc dans GAM.
3. Lire le catalogue de formats, les tailles sélectionnées, le `sizeMapping` et la largeur utile du conteneur. Un tableau mobile vide peut signifier qu'aucune annonce ne doit être demandée à cette largeur.
4. Contrôler dans GAM : commande et élément actifs, dates, inventaire ciblé, formats attendus, création associée et active, pays/appareils, clés-valeurs, cadence, budget/objectif et priorités pertinents. Utiliser les diagnostics de diffusion pour identifier pourquoi une création perd ou n'est pas éligible.
5. Déclencher une visite contrôlée : confirmer tailles demandées, annonce remplie, format reçu et rendu lisible sans débordement. Faire défiler pour déclencher les slots chargés à l'approche du viewport.

Une demande vide n'est pas nécessairement une panne : elle peut ne rencontrer aucune campagne éligible. Inversement, augmenter les tailles proposées ne fournit pas de créations. [Tailles GPT](https://developers.google.com/publisher-tag/guides/ad-sizes).

### Décider où corriger un format manquant

- Création compatible existante et format déjà supporté par le site : sélectionner le format dans l'admin, puis tester.
- Format correct demandé mais création absente/inactive : régie dans GAM, avec validation commerciale avant réactivation.
- Format voulu absent du catalogue : modifier catalogue, validation API/admin si nécessaire, mapping GPT et rendu front ; tester avant déploiement.
- Création uniquement desktop : préférer une déclinaison mobile lisible. Une réduction proportionnelle est une adaptation à concevoir et faire valider, pas une conversion automatique du format commercial.

Exemple : une création 728x90 réduite à 320 px devient environ 320x40. Changer simplement la taille déclarée en 320x100 la déforme ou la recadre ; cela ne produit pas une vraie création mobile.

Pour une **création GAM de type Image** destinée au 320x100, un fichier 640x200 avec densité 2x permet de conserver une taille cible de 320x100. Le site continue de demander 320x100. Vérifier les options du type de création utilisé ; ne pas généraliser aux tags tiers/HTML. [Créations Image et densité](https://support.google.com/admanager/answer/3180371?hl=fr).

### Formats et intégrations particuliers

- Habillage/image en média direct : aucun compteur GAM automatique. Définir une mesure séparée si nécessaire ; ne pas fabriquer un événement d'intégration GAM pour une image qui ne passe pas par GAM.
- Interstitiel et ancre : vérifier éligibilité, déclencheur, fréquence, pages autorisées, overlays CMP et navigation. L'absence à l'arrivée n'est pas à elle seule un échec.
- Clés-valeurs : documenter les valeurs réellement envoyées par page, langue et rubrique ; vérifier leur actualisation à chaque navigation.
- Renouvellement : déterminer quand un slot est demandé, détruit ou rafraîchi. Une navigation ne doit pas créer des slots dupliqués. Une politique de rafraîchissement périodique nécessite sa propre validation, pas une activation pour augmenter artificiellement le ratio.
- Monétisation programmatique/tiers : vérifier `ads.txt` et les instructions des partenaires concernés. Conserver les entrées autorisées lors d'une migration ; le code réseau GAM n'est pas l'identifiant vendeur `pub-...` à inventer dans ce fichier. [Déclarer les vendeurs autorisés](https://support.google.com/admanager/answer/7544382?hl=en).

**Terminé lorsque** chaque format activé possède une chaîne admin -> demande GPT -> campagne éligible -> rendu validé, ou un motif de non-remplissage documenté.

## 6. Vérifier les UTM si le projet envoie des newsletters

Adopter une convention stable, sans informations personnelles. Exemple retenu pour EventMedia :

```text
utm_source=newsletter
utm_medium=email
utm_campaign=Newsletter-la-quotidienne-2026-10-08
utm_content=article-1
```

Le nom doit identifier la newsletter réelle, pas uniquement son modèle graphique. La date ci-dessus est celle de l'édition. Si plusieurs envois/langues portent le même nom et la même date, définir un suffixe distinct avant de promettre une identification unique de chaque envoi.

Tester un lien du véritable HTML envoyé, ses redirections, la destination finale et l'attribution GA4 par campagne associée à la session. Les UTM standards ne nécessitent pas de dimension personnalisée. Ils précisent l'origine mesurée ; ils ne contournent pas le consentement et ne récupèrent pas l'historique absent. [Campagnes UTM](https://support.google.com/analytics/answer/10917952?hl=fr).

**Terminé lorsque** les paramètres survivent jusqu'à la page finale et le rapport adapté les expose après traitement. Dans EventMedia, les aperçus et envois de test ne reçoivent pas automatiquement ces UTM : voir l'annexe.

## 7. Exécuter la recette et diagnostiquer

### Accès navigateur et réseau

Utiliser les outils de navigateur disponibles selon leurs instructions. Vérifier une capture réelle avant de déclarer l'accès CDP opérationnel : début de capture, rechargement, requêtes, corps POST et réponses lisibles. L'absence de port CDP ne prouve pas l'absence d'un autre accès via extension.

Si l'outil ne voit pas la fenêtre privée, utiliser les DevTools natifs/HAR si disponibles et autorisés. Déclarer les limites : capture tronquée, corps absent, contexte privé inaccessible. Changer langue, fuseau ou géolocalisation JavaScript ne simule pas une sortie réseau américaine : vérifier la région du VPN dans le navigateur utilisé. Sans sortie distante, marquer le scénario régional non testé.

Créer un profil/session neuf par scénario régional pour éviter de réutiliser un choix mémorisé. Consigner pays, navigateur, mode privé, bloqueurs, politique de cookies tiers, largeur réelle et état initial. Les DevTools dockés peuvent changer le breakpoint.

### Matrice minimale

Exécuter pour chaque domaine, avec desktop/mobile et les seuils particuliers pertinents :

| Scénario | Preuve attendue |
| --- | --- |
| Arrivée neuve sans décision | Message attendu ; défauts corrects ; comportement base/avancé conforme |
| Accord | Finalités choisies appliquées, cookies autorisés et appels vers bonne destination |
| Refus | Refus effectif, comportement de collecte prévu, publicité évaluée séparément |
| Choix personnalisé | Analytics et finalités publicitaires suivent leurs choix respectifs |
| Retrait puis rechargement | Révocation effective et choix persistant ; stockage traité selon implémentation |
| Retour avec décision enregistrée | Pas d'accord perdu ni de défaut réinitialisé par un remontage |
| Hors Europe, session neuve | Message ou règle régionale attendus, sans accord inventé |
| Accueil -> article -> autre article -> retour | Pages vues uniques, contexte à jour, slots sans duplication |
| Page sans pub / compte | CMP disponible si nécessaire, emplacements conformes au parcours |
| CMP/GPT bloqué ou retardé | Pas d'accord implicite ; état d'erreur/attente prévu |

Au minimum, inclure un navigateur mobile réel ou un appareil distant si disponible ; l'émulation de largeur seule ne valide pas Safari iOS. Une indisponibilité reste une limite explicite, pas un test réussi.

### Preuves à lire ensemble

1. **Consentement** : API CMP après initialisation, quatre finalités, défauts et décisions ; `gcs`/`gcd` en complément. `gcs` seul ne décrit pas les quatre finalités du Consent Mode v2. Garder les états lisibles plutôt qu'une interprétation figée d'encodages internes.
2. **Diffusion** : chemin, tailles demandées, réponse GAM, état vide/rempli et format effectivement rendu.
3. **Collecte GA4** : destination `tid`, événement, URL de page et statut HTTP. Lire URL **et corps POST** : une requête peut regrouper plusieurs événements.
4. **Association d'annonce** : pour une annonce web GAM, rechercher le même `query_id` entre la réponse publicitaire, le DOM si exposé et l'événement GA4 correspondant.
5. **Rapport traité** : consulter ensuite les données du bon périmètre. Un HTTP 204 confirme la réponse du collecteur, pas l'apparition de l'événement dans un rapport.

Conserver des preuves minimales : horodatage, scénario, états, tailles et identifiants publicitaires utiles. Les HAR, même dits nettoyés, peuvent contenir IDs de visiteur/session et données personnelles dans les URLs : extraire uniquement les champs nécessaires, sans cookies, autorisations ni IP dans la documentation partagée. Restaurer les réglages de test du navigateur et arrêter la capture.

### Diagnostic rapide

| Symptôme | Vérifier d'abord | Correctif probable à localiser |
| --- | --- | --- |
| Aucune demande GAM | Activation, mode, contexte, scripts bloqués, mapping vide | Admin ou front |
| GAM répond mais annonce vide | Tailles, créations actives, inventaire, dates, ciblage | GAM ; admin si tailles omises |
| Pub visible mais aucun événement GA4 | Destination, tag, liaison, consentement, POST en lots | GA4 ou intégration front |
| Événement envoyé mais rapport faible | Délais, filtres, consentement, modélisation, périmètre | GA4/reporting, pas forcément transport |
| Hors Europe toujours refusé sans choix | Défauts globaux + ciblage de message + NOT_APPLICABLE | CMP et/ou politique régionale du front |
| Doubles pages vues | GA4 direct + GTM, automatique + manuel, plugins | Propriétaire des tags / front |
| Mauvais format malgré admin correct | Catalogue/résolveur, mapping, largeur effective, création servie | Front ou GAM selon preuve |
| Ratio pubs/pages jugé trop bas | Slots réels, mobile vide, lazy load, pubs directes, refus | Périmètre et diffusion avant GA4 |

**Terminé lorsque** chaque scénario a un résultat, une preuve et une limite éventuelle ; chaque défaut possède un responsable et un réglage/fichier précis.

## 8. Rapprocher les rapports et livrer

Comparer des journées complètes suffisamment traitées, en pratique au moins 48 heures après clôture pour un premier bilan stabilisé, puis vérifier la fraîcheur réelle. Aligner fuseau, dates, domaines, blocs/enfants, pays, appareils et canal de demande. Exclure ou identifier la préprod. Une dimension GAM incompatible avec un filtre impose un autre rapport et une limite de comparabilité documentée.

Séparer requêtes, demandes non remplies, impressions GAM, impressions visibles, `ad_impression` GA4, pages vues, sessions et utilisateurs. Exemple : deux slots GAM remplis et trois images d'habillage direct ne donnent pas cinq impressions GAM.

GAM sert de référence pour les annonces diffusées dans le périmètre GAM. GA4 décrit les interactions qu'il peut mesurer/rapporter. Ne pas exiger l'égalité des deux outils ni attribuer tout l'écart au consentement sans preuve. Un taux CMP porte sur son propre dénominateur : il ne permet pas de corriger les visites GA4 par une simple division.

Livrer dans le dépôt du projet :

- Fiche par domaine, état avant/après, date, version publiée ou déployée.
- Matrice d'emplacements et recette, preuves expurgées, liens vers sources.
- Tableau `constaté / modifié / testé / restant`, avec responsable GAM, GA4, admin ou front.
- Validation différée des rapports, sans promettre qu'elle a été faite si seuls les appels réseau ont été vérifiés.

La configuration est **validée sur les scénarios exécutés** lorsque décisions de consentement, collecte, diffusion et rendu concordent. Tout scénario inaccessible reste explicitement ouvert. Distinguer toujours code local, configuration publiée, comportement réseau observé et données traitées.
