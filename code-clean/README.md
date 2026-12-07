# Code clean

Guide pour l'agent qui prépare un nouveau projet à partir de ces modèles. Adapter l'installation à sa structure : front seul, application complète ou monorepo. Fusionner les fichiers existants et installer uniquement les éléments utiles.

## 1. Choisir les packages et actualiser les versions

Les `package.json` sont des bases de dépendances, pas des applications exécutables. Initialiser le framework choisi, puis fusionner le modèle adapté :

| Usage                      | Modèle                        |
| -------------------------- | ----------------------------- |
| Interface publique         | `packages/front/package.json` |
| Interface d'administration | `packages/admin/package.json` |
| API NestJS ou AUTRE        | `packages/api/package.json`   |
| Application Expo           | `packages/expo/package.json`  |

À chaque nouveau projet, vérifier et installer les **dernières versions stables compatibles** des bibliothèques et outils. Les numéros présents dans les modèles sont des points de départ, pas des versions à conserver indéfiniment. Exemple : `pnpm view typescript version` permet de connaître la version stable publiée.

Exception choisie pour les tests Expo : `vitest-native` est accepté en bêta. Vérifier sa compatibilité avec le SDK et les modules du projet avant de valider l'installation.

Vérifier les exigences Node, les peer dependencies et les instructions des frameworks avant de choisir les versions. Définir `engines.node` dans le projet créé selon les dépendances retenues et choisir une version Node encore supportée. Pour Expo, choisir le SDK stable puis ses versions compatibles de React, React Native et des modules Expo ; ne pas installer indépendamment leur dernière version. Installer avec pnpm et conserver le `pnpm-lock.yaml` généré dans le projet. Aucun `versions.json` n'est nécessaire.

## 2. Installer le linter, le formatter et TypeScript

- Le modèle **Oxlint** sert uniquement à initialiser de nouveaux projets. À chaque création, vérifier la version stable publiée avec `pnpm view oxlint@latest version`, puis consulter sa documentation pour choisir le moteur d'analyse de types et les plugins compatibles avec le projet. Par exemple, activer une règle dans le profil web si elle y est utile, même si Expo ne la prend pas en charge.
- Charger uniquement le plugin `quality` de `@nkzw/oxlint-config` dans le socle commun pour conserver les réglages propres à chaque framework. Pour l'analyse de types, le modèle accepte la bêta de `tsrs` tant que la version compatible avec Oxlint est publiée en bêta.
- **Oxfmt** gère le formatage. `format:write` modifie les fichiers ; `format:check` vérifie sans écrire. Exemple : une indentation incorrecte est corrigée par `write` et signalée par `check`.
- **TypeScript** vérifie les types avec `tsc --noEmit`, sans produire de JavaScript.

Prendre `oxlint/` et le profil ci-dessous comme base minimale. Copier `oxlint/` dans `<projet>/.config/code-clean/oxlint/` et le profil à la racine dans `.oxlintrc.json`. Adapter les règles au framework. Si la version retenue change le format de configuration, adapter aussi les scripts `lint` et `lint:agent` pour viser le même fichier, avec une sortie compacte pour l'agent.

| Projet          | Configuration                     |
| --------------- | --------------------------------- |
| React web       | `frameworks/react-web.json`       |
| Next.js         | `frameworks/next.json`            |
| Expo            | `frameworks/expo.json`            |
| TanStack Router | `frameworks/tanstack-router.json` |
| TanStack Start  | `frameworks/tanstack-start.json`  |

Pour une API, créer `.oxlintrc.json` avec `extends: ["./.config/code-clean/oxlint/base.json"]` et `options: { "typeAware": true }`, puis exclure ses fichiers générés.

Copier `oxfmt.json` vers `<projet>/.oxfmtrc.json`. Fusionner les scripts `typecheck`, `lint`, `lint:agent`, `format:write` et `format:check` du package front dans le package concerné, également pour l'API. Installer en `devDependencies` les outils retenus pour le projet.

Pour TanStack Router/Start, ajouter `@tanstack/eslint-plugin-router`. Si React Query est utilisé, ajouter `@tanstack/eslint-plugin-query` et `./.config/code-clean/oxlint/tanstack-query.json` à `extends`. Vérifier également les dernières versions compatibles de ces plugins.

Conserver le `tsconfig` du framework, activer `strict` et installer les types nécessaires. Dans un monorepo, configurer les chemins relativement à chaque application et vérifier également les packages partagés concernés.

### Frontières d'import

Si le projet sépare le client et le serveur, traduire cette frontière en règle Oxlint dans la configuration du client. Par exemple, avec un package serveur `@app/server` et des types partagés dans `@app/contracts`, ajouter à `rules` :

```json
{
  "eslint/no-restricted-imports": ["error", { "patterns": ["@app/server", "@app/server/**"] }]
}
```

Adapter les motifs aux noms, aux alias et aux chemins relatifs utilisables dans le projet. Vérifier que le lint refuse un import de `@app/server/database` depuis le client et accepte un import de `@app/contracts`.

## 3. Brancher Tailwind ou Uniwind

Sur le web, configurer Tailwind et initialiser shadcn avec Hugeicons. Sur Expo, configurer Metro pour Uniwind et importer `tailwindcss` et `uniwind` dans l'entrée CSS.

Le plugin `@shadcn/lint` doit charger le thème du projet. Pour des composants hors `components/ui` ou `src/components/ui`, adapter `settings.shadcn.ui` et les chemins de l'override dans `oxlint/tailwind.json`. Avec des thèmes Uniwind personnalisés, générer leurs artefacts avant le lint avec les mêmes thèmes que Metro.

## 4. Configurer les tests unitaires et E2E

Fusionner les dépendances et scripts `test*` du modèle retenu. Conserver deux suites distinctes : unitaires/composants et E2E. Réutiliser les tests et configurations existants ; signaler un changement de runner nécessaire avant de migrer une suite.

| Projet                                           | Unitaires / composants                                  | E2E                |
| ------------------------------------------------ | ------------------------------------------------------- | ------------------ |
| React web, Next.js, TanStack Router/Start, admin | Vitest + React Testing Library                          | Playwright         |
| API NestJS                                       | Vitest + `@nestjs/testing` + SWC                        | Vitest + Supertest |
| Expo                                             | Vitest + `vitest-native` + React Native Testing Library | Maestro            |

Les scripts supposent des configurations à créer ou adapter dans chaque application. Le `package.json` seul ne rend pas les tests exécutables. Lire ses scripts comme source de vérité pour les commandes. Pour les agents, utiliser des exécutions ponctuelles qui se terminent avec un code de sortie : par exemple `pnpm test:unit` lance la suite une fois puis rend la main.

- **Commun** : créer `vitest.config.ts` pour les unitaires/composants, en excluant les fichiers E2E et en configurant les alias. Garder `vitest` et `@vitest/coverage-v8` à la même version et respecter `engines.node`, également en CI.
- **Web** : configurer le plugin React, `jsdom` et un setup qui importe `@testing-library/jest-dom/vitest` ; ces assertions n'imposent pas Jest. Créer `playwright.config.ts` avec `testDir`, `baseURL` et `webServer` adaptés. Installer les navigateurs nécessaires avec `pnpm exec playwright install --with-deps chromium`. Tester les composants serveur Next.js `async` et les parcours SSR de TanStack Start via l'application démarrée. Voir les guides [Next.js](https://nextjs.org/docs/app/guides/testing/vitest) et [TanStack Router](https://tanstack.com/router/latest/docs/how-to/setup-testing).
- **API NestJS** : configurer les décorateurs et leurs métadonnées avec SWC, conserver `reflect-metadata` et aligner `@nestjs/testing` sur Nest. Créer `vitest.e2e.config.ts` avec une sélection E2E exclusive. Supertest appelle l'application initialisée, avec une base isolée si nécessaire. Exemple : créer un compte par HTTP puis vérifier sa persistance. Fermer l'application et ses connexions après la suite. Suivre la [configuration Nest/Vitest](https://docs.nestjs.com/recipes/swc#vitest). Pour une autre API, adapter les dépendances à son framework.
- **Expo** : configurer `reactNative({ engine: "native", hotRuntime: false })` depuis `vitest-native` dans Vitest, avec l'environnement Node. Conserver Metro et Babel pour l'application. Aligner `@react-native/babel-preset` sur React Native, Babel sur Expo, et `test-renderer` / `react-reconciler` sur le React du SDK. Valider les interactions avec les modules utilisés, notamment Expo Router et Uniwind. `hotRuntime` reste désactivé : il est expérimental et peut conserver de l'état entre fichiers. Consulter les [limites de vitest-native](https://github.com/danfry1/vitest-native) avant d'ajouter des mocks.
- **E2E Expo** : installer le [CLI Maestro](https://docs.maestro.dev/maestro-cli/how-to-install-maestro-cli) et Java 17+, puis configurer le build et le simulateur/émulateur. Maestro n'est pas une dépendance npm. Le script `test:e2e` exécute les flows de `.maestro/` ; adapter leur `appId` et leurs données au projet. Suivre le [guide Expo/Maestro](https://docs.expo.dev/eas/workflows/examples/e2e-tests/). Pour iOS, prévoir un hôte macOS ; un VPS Linux seul ne fournit pas de simulateur iOS.

Configurer la couverture Vitest avec le provider V8 et les reporters `text`, `html` et `json-summary`. Inclure explicitement les sources applicatives non exercées et exclure les tests et fichiers générés. Utiliser `coverage/unit/` pour les unitaires et `coverage/e2e/` pour les E2E de l'API. Garder ces sorties hors Git et préserver les seuils déjà mesurés. La couverture E2E web/mobile nécessite une collecte distincte dans l'application : ajouter `test:e2e:coverage` seulement quand elle produit un vrai rapport, sinon indiquer "non configurée". Des scénarios tous réussis ne signifient pas 100 % de lignes couvertes.

Installation terminée lorsque les commandes correspondent aux configurations présentes et que les suites existantes s'exécutent en propageant leurs échecs. Si le projet ne contient aucun test, le signaler explicitement ; conserver l'échec pour une suite vide au lieu d'utiliser `passWithNoTests`.

Pour une app Expo, proposer en plus des testeurs IA exploratoires en CI : [`../ci-agent-testers/README.md`](../ci-agent-testers/README.md).

## 5. Installer les règles de l'agent

Copier `AGENTS.md` à la racine du futur dépôt, ou fusionner ses règles avec le fichier existant. Il fixe notamment les contrôles de fin de tâche :

```bash
pnpm format:write && pnpm typecheck && pnpm lint:agent && pnpm format:check
```

Vérifier que ces scripts existent là où ils seront exécutés. Dans un monorepo, utiliser des scripts racine qui couvrent les applications/packages concernés, ou lancer les contrôles dans chacun. Pour les contrôles automatiques en CI, utiliser le mode de formatage `check` et configurer explicitement leur exécution.

## 6. Installer Docker et le lancement tmux

Le dossier `dev/` fournit PostgreSQL et Mailpit (`compose.yaml`), un lanceur tmux (`scripts/dev.sh`) et sa configuration (`dev.config.sh`). Vérifier que tmux, pnpm et, si le projet a une infra, Docker avec Compose sont disponibles.

**Emplacement** : le dossier depuis lequel on lance toute la stack, celui qui contient toutes les applications qu'elle démarre.

| Projet                                         | Emplacement                                                            | `dev.config.sh`                                                                                                                                                                              |
| ---------------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Une application seule (une app Expo, un front) | le dossier de l'application, scripts fusionnés dans son `package.json` | `DEV_DOCKER=0`, `DEV_APPS=("mobile\|8081\|pnpm exec expo start --dev-client")` ; ni `compose.yaml` ni `.env.dev*`                                                                            |
| Monorepo avec API (Expo + NestJS...)           | la racine du monorepo, scripts dans son `package.json`                 | `DEV_APPS=("api\|3010\|pnpm --filter api start:dev" "mobile\|8081\|EXPO_PUBLIC_API_URL=http://$DEV_LAN_IP:3010 pnpm --filter mobile exec expo start --dev-client")`, `DEV_DOCKER_APPS=(api)` |

Si les applications ne sont pas des workspaces pnpm, remplacer `pnpm --filter <app>` par `cd <dossier> && pnpm ...`.

1. Copier `scripts/dev.sh`, `dev.config.sh` et, si une infra est nécessaire, `compose.yaml` et `.env.dev.example`. Fusionner `package.json` (ses scripts) et `.gitignore`.
2. Créer `.env.dev` depuis l'exemple, avec des ports PostgreSQL et Mailpit distincts des autres projets lancés en même temps (`lsof -iTCP -sTCP:LISTEN` liste les ports pris). Ce fichier est local, ignoré par Git et lu uniquement par Docker Compose.
3. Reporter ces réglages dans les variables habituelles des applications : `DATABASE_URL=postgresql://app:app_dev@127.0.0.1:<POSTGRES_PORT>/app`, SMTP `127.0.0.1:<MAILPIT_SMTP_PORT>` sans TLS ni authentification. Mailpit reçoit les emails envoyés à ce SMTP et les affiche sur `http://127.0.0.1:<MAILPIT_HTTP_PORT>`.
4. Dans `dev.config.sh`, une entrée `nom|port|commande` par application. Le port déclaré est vérifié libre avant le lancement, puis attendu ; laisser le port vide pour une application qui n'en écoute aucun. Les commandes démarrent l'application directement, sans rappeler `dev:tmux`. `DEV_DOCKER_APPS` limite Docker aux applications qui en ont besoin. `dev_prepare` reçoit les applications démarrées et accueille migrations, générations et builds : le modèle n'impose aucun ORM et ne lance aucun seed.
5. Pour Expo : `--dev-client` dès que le projet a un build natif, sinon la touche `i` ouvre Expo Go. Une URL d'API construite avec `$DEV_LAN_IP` atteint aussi un téléphone physique, pas `localhost`. Les variables de l'appelant dont le nom correspond à `DEV_PASS_ENV` (par défaut `EXPO_PUBLIC_*`) sont transmises aux applications : `EXPO_PUBLIC_RESET_ONBOARDING=1 pnpm dev:tmux mobile`.
6. Fusionner `dev/AGENTS.dev.md` dans l'`AGENTS.md` du projet, avec la session, le dossier et les applications réels : les agents lisent alors les logs et relancent dans la session au lieu de lancer leurs propres serveurs.

| Commande                       | Comportement                                                                                            |
| ------------------------------ | ------------------------------------------------------------------------------------------------------- |
| `pnpm dev:tmux [app...]`       | Démarre les applications (toutes par défaut), Docker et `dev_prepare` si besoin, puis ouvre tmux.       |
| `pnpm dev:all [app...]`        | Même lancement, sans attacher le terminal.                                                              |
| `pnpm dev:stop [app...]`       | Arrête ces applications ; sans nom, la session et les conteneurs, en conservant les données PostgreSQL. |
| `pnpm dev:restart <app>`       | Relance l'application dans sa fenêtre.                                                                  |
| `pnpm dev:logs <app> [lignes]` | Affiche la fin de ses logs (200 lignes par défaut).                                                     |
| `pnpm dev:status`              | Applications lancées, arrêtées, et ports qui répondent.                                                 |

La session porte le nom du dossier (ou `DEV_SESSION`) : `tmux attach -t <nom>`, puis `Ctrl-b`, `d` pour la quitter sans rien arrêter. Elle tourne sur le serveur tmux de l'utilisateur, avec sa configuration. Une application déjà lancée est laissée telle quelle, donc `dev:tmux mobile` ajoute sa fenêtre à une session ouverte. Une fenêtre reste ouverte si son application plante : ses logs restent lisibles et `dev:restart` la relance.

Un port déjà occupé est signalé avec le processus qui le tient, jamais tué. Les services Docker écoutent seulement sur `127.0.0.1`. Sur macOS, Docker Desktop est ouvert s'il est fermé. Le volume PostgreSQL suit le montage de l'[image officielle](https://hub.docker.com/_/postgres) ; vérifier le montage et prévoir une migration avant tout changement de version majeure sur une base existante.

## 7. Vérifier l'intégration

Exécuter les contrôles de code et les tests pertinents. Vérifier qu'une violation temporaire est détectée par le lint, puis la retirer. Lancer le projet et vérifier la réponse réelle de chaque application : une fenêtre tmux ouverte ne prouve pas que le service fonctionne. Si Docker est utilisé, vérifier une connexion à PostgreSQL, un email de test dans Mailpit et la conservation des données après arrêt/redémarrage. Vérifier aussi `dev:logs` et `dev:restart` sur une application. Signaler les contrôles qui n'ont pas pu être exécutés.
