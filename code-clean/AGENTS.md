# Règles du projet

- Lire le `package.json` et les configurations avant de modifier le code. Réutiliser les bibliothèques, helpers et conventions existants.
- Utiliser pnpm et les scripts du projet.
- Limiter les changements à la demande. Signaler les problèmes annexes sans les corriger silencieusement.

Après toute modification de code ou de configuration, lancer :

```bash
pnpm format:write && pnpm typecheck && pnpm lint:agent && pnpm format:check
```

- Dans un monorepo, exécuter les contrôles pour chaque application ou package concerné.
- Exécuter les tests existants pertinents pour le changement.
- Corriger les erreurs introduites et relancer les contrôles concernés jusqu'à réussite, sans désactiver les règles pour les faire passer.
- Signaler les échecs préexistants, les scripts manquants et les contrôles non exécutés. Annoncer uniquement les vérifications réellement réussies.
