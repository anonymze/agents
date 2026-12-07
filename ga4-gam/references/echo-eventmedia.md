# Retour d'expérience : L'Écho touristique et EventMedia

Synthèse au 8 octobre 2026. Ces constats sont datés ; ils ne décrivent pas automatiquement la production actuelle ni les autres médias. Le guide réutilisable est [GA4_GAM_SETUP.md](../../GA4_GAM_SETUP.md).

## Sources internes

Dans le dépôt EventFlow, alors situé dans `/Users/ano/dev/pro/eventflow` :

- `docs/performance/lechotouristique-ga4-audit-2026-09-14.md` : audit après migration, ancien consentement local et mode avancé.
- `docs/performance/lechotouristique-ga4-audit-2026-10-07.md` et son fichier `-evidence.json` : audit CMP Google, diffusion mobile, collecte CDP et VPN américain.
- `docs/runbooks/ga4-consent-mode.md` : architecture EventMedia. Certaines limitations régionales y décrivent l'existant, pas une configuration cible satisfaisante pour tous pays.
- Ticket [EFDS-372](https://traveltechfactory.atlassian.net/browse/EFDS-372) et code newsletter : convention UTM discutée puis implémentée localement dans cette session.

L'audit d'octobre concerne `www.lechotouristique.com`, propriété GA4 `314398184`, flux `3551747799`, destination `G-VZ54X59N44`, réseau GAM `29885240`. Ce sont des identifiants de référence historique, jamais des valeurs par défaut pour un nouveau projet.

## Ce qui a été fait, et son niveau de validation

| Sujet | Action / observation | État au dernier contrôle de cette session |
| --- | --- | --- |
| GA4 direct sans cookies | Option constatée active, chargement et événements contrôlés | Observé en production, 7 octobre |
| CMP Google | Consentement publicitaire et Analytics cochés ; message publié pour le domaine | Observé, pas modifié par l'assistant |
| Zone du message | EEE, Royaume-Uni, Suisse uniquement | Observé ; extension mondiale demandée au client, pas revalidée |
| Pavés mobiles accueil et article | Utilisateur : ajout de 300x600 à la sélection mobile, en plus de 300x250 | Diffusion et événements GA4 validés à 375 px, 7 octobre 20 h 37-40 |
| Bannière mobile | Site demande 320x100 ; créations inspectées sans format compatible actif | Vide lors du dernier test ; action GAM demandée au client |
| Réponse client sur la bannière | Client accepte de préparer du 320x100 et demande un fichier 640x200 pour la qualité | Solution cible : Image, densité 2x, taille GAM 320x100 ; livraison non vérifiée |
| Consentement aux États-Unis | Test VPN réel en fenêtre privée neuve, puis acceptation du bandeau local | Défaut refusé maintenu ; cause reproduite, correction pas revalidée |
| Consentement des trois médias | Demande client étendue à L'Écho, DéplacementsPros et Tom.travel | Seul L'Écho a cette recette complète ; ne pas marquer les autres validés |
| UTM newsletters | Nom réel de newsletter + date d'édition, à l'envoi et lors d'une resynchronisation | Code local vérifié ; déploiement et attribution GA4 réelle non vérifiés dans cette session |

Les échanges avec le client ont été envoyés par l'utilisateur. L'assistant n'a publié aucun réglage Google, modifié aucune campagne ni déployé de code pendant ces audits.

## Enseignements démontrés

### 1. Une absence de format actif était un problème de diffusion

Dans les deux éléments contrôlés : Echo_AWFT possédait un 728x90 actif et un 300x250 inactif ; SUMO_TES_LECHO possédait un 300x600 actif. Aucune création 320x100 n'y était associée. Ce n'était pas un inventaire exhaustif du réseau.

Le catalogue EventMedia acceptait déjà 300x600 sur mobile. L'utilisateur pouvait donc réparer les pavés par sélection dans l'admin, sans changer le code. Après enregistrement, accueil et article ont reçu la création 300x600, sans débordement à 375 px, avec événement GA4 et `query_id` correspondant.

La bannière nécessitait une création compatible dans GAM ou une adaptation distincte du front/admin. Réduire 728x90 à 320 px de large aurait donné environ 40 px de haut. Le client a choisi une véritable déclinaison mobile 320x100. Un fichier 640x200 sert la netteté avec la densité 2x du type Image ; il ne change pas la taille demandée par le site.

### 2. Un défaut refusé mondial et un message régional laissaient les États-Unis sans choix Google

Chaîne observée le 7 octobre :

1. Le front posait les quatre défauts refusés partout.
2. La CMP publiée ne couvrait que EEE/Royaume-Uni/Suisse.
3. Depuis Raleigh, la CMP renvoyait `NOT_APPLICABLE` ; aucune mise à jour accordée n'était observée.
4. GA4 envoyait des signaux sans cookies, avec HTTP 204 ; GAM diffusait les annonces.
5. Le bouton local "Accepter" ne concernait que les contenus externes. Son clic ne modifiait pas le consentement Google.

Étendre le message à toutes les zones a été proposé pour offrir un choix réel avec l'architecture existante. Cette proposition ne signifie ni consentement accordé partout ni ciblage mondial des campagnes. Elle restait à tester après publication, notamment pour le retrait du choix. Une politique régionale explicite aurait demandé une autre spécification du front/CMP.

### 3. Diffusion, transport et rapports sont trois preuves différentes

Les captures européennes et américaines ont retrouvé le même `query_id` dans GAM, le DOM et GA4. Certains POST GA4 contenaient deux événements dans leur corps : compter uniquement les URLs aurait manqué ces impressions.

Avec refus européen, deux annonces étaient servies et leurs événements transmis sans accord Analytics. L'identité de reporting était Mélangée mais la modélisation indisponible. La présence individuelle des événements dans les rapports n'a pas été vérifiée ; leur HTTP 204 ne permettait pas de la déduire.

L'accès réseau CDP par extension Chrome fonctionnait le 7 octobre en fenêtre normale, sans navigateur détecté sur un port CDP par Argent. La fenêtre privée n'était pas accessible par cette extension : des DevTools natifs et exports HAR ont servi au test américain. Cette disponibilité est propre à cette session.

### 4. Les chiffres exigeaient un dénominateur précis

| Mesure historique | Valeur | Limite |
| --- | --- | --- |
| 5-6 octobre, mobile GAM | 28 impressions, environ 36 000 demandes non remplies | Avant la correction utilisateur des pavés |
| 5-6 octobre, deux blocs | 13 283 impressions GA4, environ 18 300 GAM | Totaux arrondis GAM, tous pays |
| 5 octobre, États-Unis | 453 impressions GAM / 8 641 mondiales = 5,2 % | Pourcentage d'impressions, pas de visiteurs |
| Même pays/date, GA4 | 16 impressions | Écart non attribuable intégralement au seul mécanisme testé |
| 5 octobre, États-Unis + Canada | 624 impressions GAM, 18 GA4 | Canada non testé par VPN |
| Groupe EEE + UK + CH, préprod exclue | 7 495 GAM, 6 550 GA4 ; écart 945, soit 12,6 % de GAM | Territoires séparés exclus, rapprochement agrégé |

GA4 et GAM étaient en Europe/Paris. Le filtre GA4 Internal Traffic était en Test. Quatorze impressions GAM de préprod étaient identifiées le 5 octobre ; elles n'expliquaient pas l'écart. Certaines données avaient moins de 48 h de recul lors du relevé.

Le taux de consentement CMP d'environ 94 % portait sur les décisions du message, pas sur tous les visiteurs. L'habillage direct avec plusieurs images n'ajoutait pas de slots GAM ni d'événements d'intégration.

## Points d'entrée EventMedia à retrouver dans le dépôt

Lire le code actuel : le catalogue et le comportement peuvent avoir changé depuis l'audit.

| Domaine | Fichiers / contrat |
| --- | --- |
| Configuration par site | `apps/api/prisma/schema.prisma` : `ga4MeasurementId`, `gtmContainerId`, `ga4CookielessEnabled`, `gamNetworkCode`, `ads`, `adsTxt` |
| Défauts et tags Google | `packages/shared/src/analytics-gtag.ts` : `buildCmp*`, `CMP_CONSENT_DEFAULTS` |
| Lecture du choix Google | `apps/web/app/_components/consent/google-consent.ts` |
| Chargement GA4/GTM | `apps/web/app/_components/consent/analytics-tags.tsx` |
| Bandeau contenus externes | `apps/web/app/_components/consent/site-consent-banner.tsx` |
| CMP apportée par GPT | `apps/web/app/_components/ads/gpt-script.tsx` : paramètre `network-code` |
| Catalogue / résolution publicitaire | `packages/shared/src/site-ad-placements.ts`, `site-ads.ts`, `ad-manager.ts` |
| GPT, tailles, cycle de vie | `packages/site-blocks/src/lib/ad-gpt.ts`, `ad-slot.tsx` |
| Admin | `apps/app/app/(dashboard)/eventmedia/sites/[siteSlug]/settings/` et `advertising/` |
| UTM | `apps/api/src/media-newsletter/newsletter-tracking.ts`, `newsletter-edition.service.ts`, `newsletter-ads.service.ts` |
| Application UTM aux liens | `packages/site-newsletter/src/tracking.ts` |

Spécificités constatées dans ce projet :

- GA4 avancé direct est une option par site. GTM demeure conditionné par l'accord ; cocher cette option ne transforme pas tous les tags du conteneur en mode avancé.
- Le code EventMedia laisse la CMP faire les mises à jour Google. Les défauts ont une garde par document ; `wait_for_update: 500` n'est pas un accord après 500 ms.
- GPT est chargé pour la CMP même sur des pages sans slots ; la preview est isolée des tags Google.
- Les seuils varient selon emplacement. Plusieurs bannières/pavés basculent à 1024 px ; le masthead et les habillages ont d'autres seuils. Lire le catalogue, pas un breakpoint global inventé.
- Les champs GAM vides utilisent des chemins calculés ; les tailles inconnues sont filtrées par le résolveur. Une valeur ajoutée seulement en base/admin ne suffit pas si le catalogue l'exclut.
- Le renouvellement observé était lié aux changements de page, sans rafraîchissement périodique. Recontrôler ce comportement dans une nouvelle version.
- Les newsletters utilisent `Newsletter-<nom normalisé>-<date édition>`. Sans nom exploitable, le code se rabat sur le modèle. Une série renommée changera ses campagnes futures ; plusieurs éditions de même série/date ne sont pas distinguées par cette convention seule.
- UTM ajoutés aux articles internes, une et sponsorisés lors des envois réels. Les aperçus/tests ne les ajoutent pas. Les liens possédant déjà un paramètre `utm_` sont préservés en entier ; les liens externes et blocs non concernés ne sont pas réécrits.

## Validation restant à refaire après actions client / déploiement

1. Vérifier une création 320x100 active et éligible, puis sa diffusion sur accueil/article mobile.
2. Vérifier le ciblage CMP publié de chacun des trois sites ; refaire choix, refus et retrait en Europe et aux États-Unis avec sessions neuves.
3. Exécuter les régions/appareils encore non testés selon audience et moyens disponibles.
4. Vérifier la version newsletter déployée, un lien reçu après envoi réel autorisé et la campagne dans GA4 après traitement.
5. Comparer une journée stabilisée après changements, avec le même périmètre GAM/GA4. Aucune récupération rétroactive des événements absents n'est promise.
