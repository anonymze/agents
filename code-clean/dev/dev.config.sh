# Configuration de scripts/dev.sh, à adapter au projet.

# Session tmux (tmux attach -t <nom>) et projet Docker ; vide : le nom du dossier.
DEV_SESSION=""

# 1 : démarre l'infra de compose.yaml (ports dans .env.dev) avant les applications ; 0 : pas de Docker.
DEV_DOCKER=1

# Une entrée "nom|port|commande" par application, lancée depuis le dossier du kit.
# Le port sert à vérifier qu'il est libre, puis que l'application répond ; vide si elle n'écoute aucun port.
# $DEV_LAN_IP vaut l'IP locale de la machine : un téléphone physique l'atteint, pas localhost.
# Exemples : "api|3010|pnpm --filter api start:dev"
#            "mobile|8081|EXPO_PUBLIC_API_URL=http://$DEV_LAN_IP:3010 pnpm --filter mobile exec expo start --dev-client"
DEV_APPS=(
  "app|3000|pnpm dev"
)

# Applications qui ont besoin de Docker ; vide : toutes.
# Exemple : DEV_DOCKER_APPS=(api), pour que l'app mobile démarrée seule ne lance pas Docker.
DEV_DOCKER_APPS=()

# Variables de l'appelant transmises aux applications (expression régulière sur leur nom).
# Exemple : EXPO_PUBLIC_RESET_ONBOARDING=1 pnpm dev:tmux mobile
DEV_PASS_ENV='^EXPO_PUBLIC_'

# Préparation après Docker, avant les applications : génération de clients, migrations, builds.
# Reçoit les noms des applications démarrées. Exemple :
#   dev_prepare() {
#     [[ " $* " == *" api "* ]] || return 0
#     pnpm --filter api exec prisma migrate deploy
#   }
dev_prepare() {
  :
}
