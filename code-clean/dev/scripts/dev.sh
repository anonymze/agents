#!/usr/bin/env bash
#
# Lanceur de la stack de dev : l'infra Docker, puis une fenêtre tmux par application de dev.config.sh.
#
#   bash scripts/dev.sh [start] [app...] [--no-attach]  démarre les applications (toutes par défaut), puis ouvre tmux
#   bash scripts/dev.sh stop [app...]                   arrête ces applications ; sans nom : la session et Docker (données conservées)
#   bash scripts/dev.sh restart <app>                   relance une application dans sa fenêtre
#   bash scripts/dev.sh logs <app> [lignes]             fin de ses logs, 200 lignes par défaut
#   bash scripts/dev.sh status                          applications ouvertes et ports qui répondent
#
# Une application déjà lancée est laissée telle quelle : `start mobile` ajoute sa fenêtre à une session ouverte.
# Une fenêtre reste ouverte si son application s'arrête : ses logs restent lisibles et `restart` la relance.
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"

ok() { printf '  \033[0;32mok\033[0m %s\n' "$*"; }
warn() { printf '  \033[0;33m!\033[0m %s\n' "$*"; }
fail() {
  printf '  \033[0;31mx\033[0m %s\n' "$*" >&2
  exit 1
}
need() { command -v "$1" > /dev/null 2>&1 || fail "commande requise : $1"; }

lan_ip() {
  local ip=""
  if [ "$(uname)" = Darwin ]; then
    ip="$(ipconfig getifaddr en0 2> /dev/null || ipconfig getifaddr en1 2> /dev/null || true)"
  else
    ip="$(hostname -I 2> /dev/null | awk '{print $1}' || true)"
  fi
  printf '%s' "${ip:-127.0.0.1}"
}

# lue par dev.config.sh, avant son chargement
DEV_LAN_IP="$(lan_ip)"
export DEV_LAN_IP

cd "$ROOT"
[ -f dev.config.sh ] || fail "dev.config.sh absent de $ROOT"
# shellcheck source=/dev/null
source "$ROOT/dev.config.sh"
[[ "${DEV_DOCKER:-0}" =~ ^[01]$ ]] || fail "DEV_DOCKER doit valoir 0 ou 1"

# session tmux et projet Docker : minuscules, chiffres, - et _
SESSION="$(printf '%s' "${DEV_SESSION:-$(basename "$ROOT")}" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9_-]/-/g')"
COMPOSE=(docker compose --project-name "$SESSION" --project-directory "$ROOT" --env-file "$ROOT/.env.dev" -f "$ROOT/compose.yaml")

APP_NAMES=()
APP_PORTS=()
APP_CMDS=()
for entry in "${DEV_APPS[@]}"; do
  IFS='|' read -r name port command <<< "$entry"
  [[ "$name" =~ ^[a-zA-Z0-9_-]+$ && "$port" =~ ^[0-9]*$ && -n "$command" ]] || fail "entrée DEV_APPS invalide : $entry"
  [ "$name" != shell ] || fail "le nom shell est réservé à la fenêtre de commandes"
  APP_NAMES+=("$name")
  APP_PORTS+=("$port")
  APP_CMDS+=("$command")
done
[ "${#APP_NAMES[@]}" -gt 0 ] || fail "ajouter une application dans DEV_APPS"

app_index() {
  local i
  for i in "${!APP_NAMES[@]}"; do
    [ "${APP_NAMES[$i]}" = "$1" ] && printf '%s' "$i" && return 0
  done
  fail "application inconnue : $1 (dans DEV_APPS : ${APP_NAMES[*]})"
}

has_session() { tmux has-session -t "=$SESSION" 2> /dev/null; }
has_window() { has_session && tmux list-windows -t "=$SESSION" -F '#W' | grep -qx "$1"; }
port_pid() { lsof -tiTCP:"$1" -sTCP:LISTEN 2> /dev/null | head -1 || true; }

wait_port() {
  local i
  for ((i = 0; i < $2; i++)); do
    [ -n "$(port_pid "$1")" ] && return 0
    sleep 1
  done
  return 1
}

docker_up() {
  need docker
  [ -f "$ROOT/.env.dev" ] || fail "créer .env.dev depuis .env.dev.example et choisir les ports du projet"
  if ! docker info > /dev/null 2>&1; then
    [ "$(uname)" = Darwin ] || fail "Docker inaccessible : le démarrer, puis vérifier docker info"
    open -a Docker
    local i
    for ((i = 0; i < 90; i++)); do
      docker info > /dev/null 2>&1 && break
      sleep 1
    done
    docker info > /dev/null 2>&1 || fail "Docker Desktop n'a pas démarré"
  fi
  local out
  out="$("${COMPOSE[@]}" up -d --wait --wait-timeout 90 2>&1)" || {
    printf '%s\n' "$out" >&2
    fail "l'infra Docker n'a pas démarré"
  }
  ok "infra Docker prête (projet $SESSION)"
}

# (re)lance une application dans sa fenêtre, avec les variables transmises de l'appelant
run_app() {
  local i env_args=() var
  i="$(app_index "$1")"
  env_args+=(-e "DEV_LAN_IP=$DEV_LAN_IP")
  while IFS= read -r var; do
    [ -n "$var" ] && env_args+=(-e "$var")
  done < <(env | grep -E '^[A-Za-z_][A-Za-z0-9_]*=' | grep -E "${DEV_PASS_ENV:-^$}" || true)
  if ! has_window "$1"; then
    tmux new-window -d -t "=$SESSION:" -n "$1" -c "$ROOT"
    tmux set-option -w -t "=$SESSION:$1" remain-on-exit on
  fi
  tmux respawn-pane -k "${env_args[@]}" -t "=$SESSION:$1" "${APP_CMDS[$i]}"
}

attach() {
  [ "$1" = 1 ] && [ -t 0 ] && [ -t 1 ] || return 0
  if [ -n "${TMUX:-}" ]; then
    tmux switch-client -t "=$SESSION"
  else
    exec tmux attach-session -t "=$SESSION"
  fi
}

hints() {
  printf '\n  session : tmux attach -t %s   (Ctrl-b puis d : la quitter sans rien arrêter)\n' "$SESSION"
  printf '  logs : pnpm dev:logs <app>   relance : pnpm dev:restart <app>   arrêt : pnpm dev:stop\n'
}

start() {
  local attach_flag=1 targets=() to_start=() needs_docker=0 name i port pid
  for arg in "$@"; do
    case "$arg" in
      --no-attach) attach_flag=0 ;;
      *) targets+=("$arg") ;;
    esac
  done
  [ "${#targets[@]}" -gt 0 ] || targets=("${APP_NAMES[@]}")

  for name in "${targets[@]}"; do
    i="$(app_index "$name")"
    if has_window "$name"; then
      ok "$name déjà lancée"
      continue
    fi
    port="${APP_PORTS[$i]}"
    if [ -n "$port" ]; then
      pid="$(port_pid "$port")"
      [ -z "$pid" ] || fail "port $port de $name déjà pris par : $(ps -o command= -p "$pid" | cut -c1-80) (pid $pid)"
    fi
    to_start+=("$name")
  done

  if [ "${#to_start[@]}" -gt 0 ]; then
    if [ "${DEV_DOCKER:-0}" = 1 ]; then
      if [ "${#DEV_DOCKER_APPS[@]}" -eq 0 ]; then
        needs_docker=1
      else
        for name in "${to_start[@]}"; do
          [[ " ${DEV_DOCKER_APPS[*]} " == *" $name "* ]] && needs_docker=1
        done
      fi
    fi
    [ "$needs_docker" = 0 ] || docker_up
    dev_prepare "${to_start[@]}"

    if ! has_session; then
      tmux new-session -d -s "$SESSION" -n shell -c "$ROOT"
      # lignes gardées par fenêtre pour dev:logs (2000 par défaut), appliqué aux fenêtres créées ensuite
      tmux set-option -t "$SESSION" history-limit 15000
    fi
    for name in "${to_start[@]}"; do
      run_app "$name"
    done

    for name in "${to_start[@]}"; do
      port="${APP_PORTS[$(app_index "$name")]}"
      if [ -z "$port" ]; then
        ok "$name lancée"
      elif wait_port "$port" 120; then
        ok "$name répond sur http://localhost:$port (réseau local : http://$DEV_LAN_IP:$port)"
      else
        warn "$name n'écoute pas sur $port : voir pnpm dev:logs $name"
      fi
    done
  fi

  hints
  attach "$attach_flag"
}

stop() {
  local name
  if [ "$#" -gt 0 ]; then
    for name in "$@"; do
      app_index "$name" > /dev/null
      if has_window "$name"; then
        tmux kill-window -t "=$SESSION:$name"
        ok "$name arrêtée"
      else
        ok "$name n'était pas lancée"
      fi
    done
    return 0
  fi
  if has_session; then
    tmux kill-session -t "=$SESSION"
    ok "session $SESSION arrêtée"
  else
    ok "aucune session $SESSION ouverte"
  fi
  if [ "${DEV_DOCKER:-0}" = 1 ] && command -v docker > /dev/null && docker info > /dev/null 2>&1; then
    "${COMPOSE[@]}" stop > /dev/null 2>&1
    ok "infra Docker arrêtée, données conservées"
  fi
}

restart() {
  [ "$#" -eq 1 ] || fail "usage : restart <app>"
  has_session || fail "aucune session $SESSION ouverte : pnpm dev:tmux $1"
  run_app "$1"
  ok "$1 relancée"
}

logs() {
  [ "$#" -ge 1 ] || fail "usage : logs <app> [lignes]"
  app_index "$1" > /dev/null
  has_window "$1" || fail "$1 n'est pas lancée"
  tmux capture-pane -p -J -t "=$SESSION:$1" -S "-${2:-200}"
}

status() {
  local i name port state
  has_session || {
    ok "aucune session $SESSION ouverte"
    return 0
  }
  for i in "${!APP_NAMES[@]}"; do
    name="${APP_NAMES[$i]}"
    port="${APP_PORTS[$i]}"
    if ! has_window "$name"; then
      state="non lancée"
    elif [ "$(tmux display-message -p -t "=$SESSION:$name" '#{pane_dead}')" = 1 ]; then
      state="arrêtée (voir pnpm dev:logs $name)"
    elif [ -n "$port" ] && [ -z "$(port_pid "$port")" ]; then
      state="lancée, n'écoute pas sur $port"
    else
      state="lancée${port:+, port $port}"
    fi
    printf '  %-12s %s\n' "$name" "$state"
  done
}

need tmux
ACTION=start
case "${1:-}" in
  start | stop | restart | logs | status)
    ACTION="$1"
    shift
    ;;
  -h | --help)
    awk 'NR>1 && !/^#/ {exit} NR>1 {sub(/^# ?/, ""); print}' "${BASH_SOURCE[0]}"
    exit 0
    ;;
esac
"$ACTION" "$@"
