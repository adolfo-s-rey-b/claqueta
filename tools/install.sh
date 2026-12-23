#!/usr/bin/env bash
# Instala Claqueta en tu carpeta personal, sin permisos de administrador.
#
#   install.sh [--model turbo|small|none] [--no-skill]
#   install.sh --uninstall
#
# Programa y modelo de voz: ~/.local/share/claqueta. Acceso: ~/.local/bin/claqueta.
# Guia para agentes: ~/.claude/skills y ~/.agents/skills (Codex), si usas esos agentes.
set -euo pipefail

main() {
  version=@VERSION@
  sum=@SHA256@
  url=https://github.com/adolfo-s-rey-b/claqueta/releases/download/v$version/claqueta-$version-linux-x86_64.tar.gz
  home=${HOME:?}/.local/share/claqueta
  bin=${HOME:?}/.local/bin
  model=turbo
  skill=1
  while [ $# -gt 0 ]; do
    case "$1" in
      --model) model=${2:-}; shift; [ $# -eq 0 ] || shift ;;
      --no-skill) skill=0; shift ;;
      --uninstall) uninstall; return ;;
      *) stop "no conozco la opcion $1" ;;
    esac
  done
  case "$model" in turbo | small | none) ;; *) stop "--model es turbo, small o none" ;; esac

  [ "$(uname -s)-$(uname -m)" = Linux-x86_64 ] || stop "solo funciona en Linux x86-64"
  grep -qw avx2 /proc/cpuinfo || stop "tu procesador no tiene AVX2"
  for need in curl tar sha256sum ffmpeg ffprobe; do
    command -v "$need" > /dev/null || stop "falta $need. Instalalo con el gestor de paquetes de tu sistema (ffprobe viene con ffmpeg)"
  done
  # Con grep -q, ffmpeg se queda sin quien lo lea y pipefail lo toma como error.
  [ "$(ffmpeg -hide_banner -encoders 2> /dev/null | grep -c libx264)" -gt 0 ] || stop "tu ffmpeg no trae libx264"
  [ "$(ffmpeg -hide_banner -h filter=alimiter 2> /dev/null | grep -c latency)" -gt 0 ] || stop "tu ffmpeg es muy viejo. Hace falta el 5.1 o posterior"

  work=$(mktemp -d)
  trap 'rm -rf "${work:?}"' EXIT
  if [ -n "${CLAQUETA_ARCHIVE:-}" ]; then
    cp "$CLAQUETA_ARCHIVE" "$work/claqueta.tar.gz"
  else
    echo "Descargando Claqueta $version..."
    curl -fL --retry 3 --progress-bar -o "$work/claqueta.tar.gz" "$url"
  fi
  echo "$sum  $work/claqueta.tar.gz" | sha256sum -c --status || stop "la descarga no coincide con la huella publicada"
  mkdir "$work/new"
  tar -xzf "$work/claqueta.tar.gz" -C "$work/new" --no-same-owner
  "$work/new/bin/claqueta" version > /dev/null || stop "el programa no arranca en este sistema. Necesita glibc 2.35 o posterior"

  mkdir -p "$home" "$bin"
  rm -rf "${home:?}/bin" "${home:?}/skill" "${home:?}/licenses"
  mv "$work/new/bin" "$work/new/skill" "$work/new/licenses" "$home/"
  mv "$work/new/models.sh" "$home/models.sh"
  ln -sfn "$home/bin/claqueta" "$bin/claqueta"
  [ "$model" = none ] || { echo "Modelo de voz ($model)..."; bash "$home/models.sh" "$model" "$home/models" > /dev/null; }

  if [ "$skill" = 1 ]; then
    if [ -d "$HOME/.claude" ]; then place "$HOME/.claude/skills"; fi
    if [ -d "$HOME/.agents" ] || [ -d "$HOME/.codex" ]; then place "$HOME/.agents/skills"; fi
  fi
  echo "Listo: Claqueta $version en $bin/claqueta"
  case ":$PATH:" in *":$bin:"*) ;; *) echo "Agrega $bin a tu PATH para que los agentes la encuentren." ;; esac
}

stop() { echo "install: $1" >&2; exit 1; }

# Un enlace, para que la guia se actualice con el programa. No pisa una carpeta que no sea nuestra.
place() {
  if [ -e "$1/claqueta" ] && [ ! -L "$1/claqueta" ]; then
    echo "Ya hay otra guia en $1/claqueta; no la toco."
    return
  fi
  mkdir -p "$1"
  ln -sfn "$home/skill" "$1/claqueta"
  echo "Guia para agentes: $1/claqueta"
}

uninstall() {
  for link in "$bin/claqueta" "$HOME/.claude/skills/claqueta" "$HOME/.agents/skills/claqueta"; do
    if [ -L "$link" ]; then case "$(readlink "$link")" in "$home"/*) rm "$link" ;; esac; fi
  done
  rm -rf "${HOME:?}/.local/share/claqueta"
  echo "Claqueta desinstalada. Tus proyectos siguen donde estaban."
}

main "$@"
