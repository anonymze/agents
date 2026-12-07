## Stack de dev

La stack tourne dans la session tmux `<session>`, lancée avec `pnpm dev:tmux` depuis `<dossier du kit>` : une fenêtre par application (`<app>`, `<app>`), plus `shell`. Passer par cette session au lieu de lancer un serveur ou un Metro à soi, dont le port serait déjà pris :

- logs d'une application : `pnpm dev:logs <app>`
- la relancer quand un changement le demande : `pnpm dev:restart <app>`
- état des applications : `pnpm dev:status` ; aucune session ouverte : `pnpm dev:all <app>`, qui démarre sans attacher de terminal
