# Références Google pour configurer GA4 et Google Ad Manager

Vérifié le **2026-10-08**. Portée principale : sites web, Google tag, GPT et CMP Google.
À lire avec [le guide de configuration](../../GA4_GAM_SETUP.md).
Les choix de politique de consentement appartiennent au propriétaire du site ; cette référence décrit les mécanismes techniques, pas leur conformité juridique.
Les menus, offres et seuils peuvent évoluer : rouvrir les sources avant une nouvelle configuration.

## Liaison GA4 et GAM

- Droits documentés : administrateur du réseau GAM et éditeur de la propriété GA4. Vérifier que l'identité utilisée possède les deux droits. [Prérequis Google](https://support.google.com/analytics/answer/9691421?hl=en)
- Web : Google tag pour GA4 et majorité des tags publicitaires en GPT. Les SDK Firebase/GMA concernent les applications, pas un site web. [Prérequis Google](https://support.google.com/analytics/answer/9691421?hl=en)
- Les deux pages actuelles de liaison ne posent pas d'abonnement 360 comme prérequis. Ne pas affirmer que 360 est obligatoire à partir d'une ancienne documentation Universal Analytics. La disponibilité des options reste à vérifier dans le réseau concerné. [Configuration GAM](https://support.google.com/admanager/answer/9681930)
- Dans GAM : `Admin > Global settings > Network settings`, activer les rapports des propriétés GA4 dans les réglages des rapports ; l'écran prévoit une acceptation de conditions. Puis `Admin > Linked accounts > Google Analytics 4 property > New property link`. [Configuration GAM](https://support.google.com/admanager/answer/9681930)
- Vérification côté GA4 : `Admin > Product links > Ad Manager links`. Confirmer les identifiants, pas seulement les noms affichés. [Liaison GA4](https://support.google.com/analytics/answer/9691421?hl=en)
- Exemple : propriété GA4 du site A liée au réseau éditeur commun A/B/C ; les pages B/C nécessitent leurs propres tags/propriétés correctement reliés.

## Ce que produit la liaison

- L'association web repose sur un identifiant partagé `query_id`. Un tag isolé dans un iframe, notamment un passback, peut empêcher cette communication. [Fonctionnement de la liaison](https://support.google.com/analytics/answer/9691421?hl=en)
- La section détaillée de Google liste automatiquement `ad_impression` et `ad_click` pour le web. Elle liste aussi `ad_query`, `ad_exposure` et `adunit_exposure` pour les applications. Ne pas créer un événement manuel homonyme pour doubler cette collecte. [Événements liés](https://support.google.com/analytics/answer/9691421?hl=en)
- Limite documentaire : l'introduction de cette même page mentionne `ad_query` sans distinguer les plateformes ; pour une recette web, retenir la section détaillée et les événements réellement observés.
- Les réglages et données utilisés au moment de l'événement déterminent l'association ; modifier plus tard un tarif ne réécrit pas les revenus historiques GA4. [Association des données](https://support.google.com/analytics/answer/9691421?hl=en)
- Rapports GAM actuels : `Reporting > Interactive reports`, catégorie de dimensions/métriques `Analytics`. Éviter les anciennes procédures basées sur un rapport autonome `Analytics`. [Rapports liés](https://support.google.com/admanager/answer/9681930)
- Le calendrier de retrait des anciens rapports est en transition dans la documentation ; utiliser l'interface réellement présente. [Retraits GAM](https://support.google.com/admanager/answer/7519021?hl=en)

## CMP Google et Consent Mode

La CMP recueille un choix. Consent Mode transmet ce choix aux tags compatibles. Afficher une bannière maison ne prouve ni cette transmission, ni le traitement des publicités GPT.
Les quatre signaux principaux doivent être distingués : [Vue d'ensemble Consent Mode](https://developers.google.com/tag-platform/security/concepts/consent-mode).

| Signal | Fonction |
| --- | --- |
| `analytics_storage` | Stockage utilisé pour l'analyse d'audience. |
| `ad_storage` | Stockage utilisé pour la publicité. |
| `ad_user_data` | Envoi de données utilisateur à Google pour des usages publicitaires. |
| `ad_personalization` | Personnalisation publicitaire. |

Dans GAM : `Privacy & messaging > European regulations > Settings` : [Réglages Consent Mode](https://support.google.com/admanager/answer/16053245?hl=en).

- Le réglage publicitaire couvre stockage publicitaire, données utilisateur et personnalisation.
- Le réglage analytics est distinct et apparaît après activation du réglage publicitaire.
- Ces réglages concernent l'ensemble des sites/apps associés aux messages européens ; vérifier leur portée avant de les enregistrer.
- Exemple : activer seulement les finalités publicitaires ne suffit pas à transmettre un accord pour `analytics_storage`.

La CMP Google n'actualise Consent Mode que pour les utilisateurs auxquels le message européen est présenté. Hors de ce périmètre, les défauts définis par le site restent déterminants. Cette intégration ne couvre pas les messages AMP. [Portée de l'intégration](https://support.google.com/admanager/answer/10076805?hl=en)

## Zones géographiques : trois réglages différents

| Réglage | Ce qu'il détermine |
| --- | --- |
| Ciblage du message CMP | Qui voit le message. |
| Défauts Consent Mode du site | Quels états s'appliquent avant une mise à jour. |
| Ciblage des campagnes GAM | À qui une campagne peut être diffusée. |

Le message européen propose `Countries subject to GDPR (EEA, UK, and Switzerland)` ou `Everywhere`. La seconde option affiche ce message à tous les visiteurs ; elle n'active pas le ciblage publicitaire mondial. Sites sélectionnés, langues, URL de confidentialité et publication du message sont des réglages séparés. [Création du message](https://support.google.com/admanager/answer/10076098)

- Politique possible A : proposer un choix mondial via la CMP et tester les signaux dans chaque zone pertinente.
- Politique possible B : messages régionaux et défauts régionaux explicites, selon une politique fournie par le propriétaire.
- L'agent ne choisit pas des défauts `granted` hors Europe pour augmenter artificiellement les statistiques.
- Exemple de panne : défaut mondial `analytics_storage=denied`, message limité EEE/Royaume-Uni/Suisse, aucune autre mise à jour ; un visiteur américain reste en `denied`. C'est une conséquence technique des deux réglages, pas une preuve de refus utilisateur. [Portée CMP](https://support.google.com/admanager/answer/10076805?hl=en)

Consent Mode permet des défauts par région ISO 3166-2. Une règle plus précise prime sur une règle plus large ; une règle sans région fournit le défaut pour les visiteurs non couverts par une autre règle. Les défauts précèdent les commandes de mesure ; les mises à jour suivent les choix et doivent partir avant le changement de page. [Défauts et mises à jour](https://developers.google.com/tag-platform/security/guides/consent)

Exemple de priorité, sans prescription de politique : une règle `US-CA` prime sur `US`. Ne pas recopier une liste partielle de pays en la présentant comme une couverture mondiale.

## États CMP : ne pas confondre inapplicable et accord

L'API `googlefc.getGoogleConsentModeValues()` fournit un état par finalité. [API Privacy & Messaging](https://developers.google.com/funding-choices/fc-api-docs)

| Valeur | Nom | Interprétation |
| --- | --- | --- |
| `0` | `UNKNOWN` | État inconnu, erreur ou données pas encore disponibles. |
| `1` | `GRANTED` | Accord pour cette finalité. |
| `2` | `DENIED` | Refus pour cette finalité. |
| `3` | `NOT_APPLICABLE` | Finalité déclarée inapplicable dans ce contexte. |
| `4` | `NOT_CONFIGURED` | Finalité non configurée dans Privacy & messaging. |

`NOT_APPLICABLE` et `NOT_CONFIGURED` ne constituent pas un accord. L'exemple Google peut autoriser le chargement des tags dans ces états ; cela ne transforme pas les défauts Consent Mode en `granted`. Examiner séparément disponibilité du tag et consentement effectif. [API Privacy & Messaging](https://developers.google.com/funding-choices/fc-api-docs)

Pour lire ces valeurs, utiliser le point de disponibilité adapté, notamment `CONSENT_MODE_DATA_READY`. Les anciens `getConsentStatus()` et `getConsentedProviderIds()` sont dépréciés. Un lien de réouverture peut utiliser `showRevocationMessage()` une fois l'API chargée. [API Privacy & Messaging](https://developers.google.com/funding-choices/fc-api-docs)

## États-Unis, GPP et autres régions

Le message européen, même affiché partout, ne remplace pas la configuration spécifique des messages US. Ceux-ci exposent notamment un mécanisme d'opposition à la vente/au partage et transmettent des signaux GPP. La liste d'États prise en charge évolue : la relire pour chaque projet. [Messages US](https://support.google.com/admanager/answer/10750083?hl=en)

GAM traite le TCF européen et le GPP américain par des mécanismes distincts ; une chaîne TCF envoyée dans GPP n'est pas acceptée comme substitut. Ne pas généraliser la configuration US au Canada ou au reste du monde. [Prise en charge GPP](https://support.google.com/admanager/answer/14117049?hl=en)

La documentation Google consultée mentionne désormais TCF 2.3. Utiliser une CMP actuellement certifiée et vérifier sa version plutôt que figer une ancienne version dans les projets. [Messages européens](https://support.google.com/admanager/answer/10076805?hl=en)

## Mode de base, mode avancé et rapports GA4

| Mode | Avant accord / après refus |
| --- | --- |
| Base | Les tags concernés sont bloqués ; aucun signal n'est transmis à Google sans accord. |
| Avancé | Les tags chargent avec leurs défauts ; en `denied`, des mesures sans cookies peuvent partir. |

Cette comparaison concerne les tags Google pilotés par Consent Mode ; elle ne signifie pas absence de chargement de la CMP ni arrêt automatique de toutes les requêtes GPT. La sélection du mode relève de la politique du projet ; le mode avancé n'accorde pas les finalités refusées. [Comparaison officielle](https://developers.google.com/tag-platform/security/concepts/consent-mode)

Un appel réseau reçu ne démontre pas qu'un événement sera compté dans un rapport donné. La modélisation comportementale GA4 exige notamment le mode avancé, une présence sur toutes les pages, au moins 1 000 événements/jour en `analytics_storage=denied` pendant 7 jours et 1 000 utilisateurs/jour en `granted` sur 7 des 28 jours précédents. Ces seuils ne garantissent pas l'éligibilité. Vérifier l'identité de reporting mixte et l'indicateur de qualité des données. [Modélisation comportementale](https://support.google.com/analytics/answer/11161109?hl=en)

Exemple : 10 événements sans identifiant persistant ne prouvent pas 10 utilisateurs. Si le modèle n'est pas suffisamment fiable, les événements des utilisateurs refusant le consentement peuvent ne pas être rapportés. [Limites de modélisation](https://support.google.com/analytics/answer/11161109?hl=en)

Le traitement de nombreux rapports demande 24 à 48 heures ; le temps réel sert au diagnostic, pas à réconcilier une journée avec GAM. Certains crédits d'attribution peuvent encore évoluer ensuite. Comparer des journées complètes avec les mêmes fuseaux, sites et filtres. [Fraîcheur GA4](https://support.google.com/analytics/answer/11198161?hl=en)

## Formats publicitaires et image haute densité

GPT propose uniquement les tailles déclarées pour le slot et compatibles avec son mapping. Le mapping dépend du viewport ; une liste vide à un seuil signifie aucun format servi. Prévoir un conteneur capable d'accueillir les dimensions retenues. [Tailles GPT](https://developers.google.com/publisher-tag/guides/ad-sizes)

- Exemple : mobile `320x100`, ordinateur `728x90`. Une création `728x90` seule ne fournit pas automatiquement une création `320x100`.
- Ajouter `300x600` aux tailles mobiles est une décision de format qui exige 300 pixels utiles en largeur et une place adaptée en hauteur.
- Réserver l'espace réduit les déplacements de contenu. Réduire une création desktop par CSS n'est pas une nouvelle création mobile ; à 320 pixels de large, un `728x90` mesure environ 40 pixels de haut et son texte rétrécit.

Dans GAM, une création de type **Image** dispose d'un réglage **Density** pour l'image importée. Exemple : taille cible `320x100`, fichier `640x200`, densité `2x`. Le slot GPT reste `320x100` ; il n'est pas nécessaire de créer un format d'inventaire `640x200`. Google décrit des créations séparées pour les densités `1x`, `1.5x`, `2x`. Valider l'aperçu et le rendu réel selon le type de création utilisé. [Création Image](https://support.google.com/admanager/answer/3180371?hl=en)

Le réglage qui autorise une taille de création différente de celle du bloc n'est pas la densité : il peut modifier la taille de l'iframe GPT sans produire une adaptation graphique responsive. [Différence de tailles](https://support.google.com/admanager/answer/3180371?hl=en)

## Non-remplissage, rendu et visibilité

Un non-rempli correspond à une requête sans élément de campagne éligible. Examiner bloc d'inventaire et tailles demandées ; une requête existante ne prouve pas qu'une impression a été diffusée. [Définition du non-rempli](https://support.google.com/admanager/answer/4556972?hl=en)

Pour diagnostiquer, vérifier statut, calendrier, ciblage, tailles/créations associées et restrictions dans GAM, puis le panneau `Troubleshoot` de l'élément de campagne. Une prévisualisation de création ne prouve pas son éligibilité dans une requête réelle. [Diagnostic de diffusion](https://support.google.com/admanager/troubleshooter/7476595?hl=en), [configuration des campagnes](https://support.google.com/admanager/answer/82236?hl=en).

`slotRenderEnded` expose notamment `isEmpty`, les identifiants de réponse et la taille ; `impressionViewable` concerne la visibilité. Les utiliser comme preuves distinctes, sans inventer d'impression GA4 manuelle pour corriger un écart. [Référence GPT](https://developers.google.com/publisher-tag/reference)

Une impression diffusée n'est pas nécessairement visible. Pour un display ordinaire, Active View demande 50 % des pixels visibles pendant une seconde ; d'autres seuils concernent les grands formats et la vidéo. Exemple : une publicité en bas de page peut produire une impression sans que le lecteur descende jusque-là. [Active View](https://support.google.com/admanager/answer/4524488?hl=en)

## UTM, campagnes et navigation SPA

Pour un lien entrant, les UTM source/support/campagne alimentent les dimensions d'acquisition. Exemple : `?utm_source=newsletter&utm_medium=email&utm_campaign=Newsletter-quotidienne-2026-10-08&utm_content=article-1`. Une convention stable évite les campagnes fragmentées ; les valeurs sont sensibles à la casse. [Campagnes UTM](https://support.google.com/analytics/answer/10917952?hl=en)

Dans `Acquisition > Traffic acquisition`, lire `Session source / medium` et `Session campaign` pour comparer les sessions. Les UTM ne figurent pas dans les dimensions chemin + requête ou page de destination + requête, mais dans `Page location`. Modifier les futurs liens ne renomme pas les liens déjà envoyés. [Dimensions UTM](https://support.google.com/analytics/answer/10917952?hl=en)

Une SPA nécessite un `page_view` par vue effectivement mesurée. Choisir une seule stratégie par transition : mesure automatique de l'historique ou événements manuels/GTM. Vérifier `page_location` et `page_referrer` lors des navigations. [Mesure SPA](https://developers.google.com/analytics/devguides/collection/ga4/single-page-applications)

Si le site envoie les pages manuellement, `send_page_view: false` désactive l'envoi lié à `config`, mais pas les événements indépendants de l'historique par Enhanced Measurement. Désactiver aussi cette option si elle produit les mêmes vues. Exemple : accueil puis article doit produire deux vues, pas quatre. [Pages vues et doublons](https://developers.google.com/analytics/devguides/collection/ga4/views)

## Incertitudes à conserver dans un audit

- Bouton grisé : constater le blocage ; ne pas attribuer sa cause aux droits sans vérifier rôle, état du compte et contexte de l'écran.
- Écart GAM/GA4 : ne pas attribuer tout l'écart au consentement ; comparer périmètre, disponibilité des tags, association, temporalité et métriques.
- Part des impressions d'un pays : ne pas la présenter comme part des visiteurs. Exemple : 5 % d'impressions américaines ne signifie pas 5 % d'utilisateurs américains.
- Ciblage mondial du message : aucun gain d'impressions ou de revenus garanti ; les choix des utilisateurs et l'éligibilité des campagnes restent déterminants.
- Configuration admin confirmée : recette navigateur et rapports différés restent nécessaires ; un appel HTTP `204` constitue seulement une preuve de transport.
- Non testé dans une zone : le marquer explicitement ; un aperçu forcé du message ne remplace pas un test avec une sortie réseau réelle de cette zone.
