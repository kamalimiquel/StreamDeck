#!/usr/bin/env bash
# Limpieza reversible de la tablet SM-T110 (Fase A).
#
# NO hace nada por si solo: por defecto solo LISTA. Hay que pedir el grupo.
# Cada paquete desactivado se apunta en docs/inventario/ para poder revertirlo.
#
#   scripts/limpieza-tablet.sh listar
#   scripts/limpieza-tablet.sh desactivar grupo1
#   scripts/limpieza-tablet.sh desactivar grupo2
#   scripts/limpieza-tablet.sh revertir
#
set -u

RAIZ="$(cd "$(dirname "$0")/.." && pwd)"
LISTA="$RAIZ/config/limpieza.txt"
REGISTRO="$RAIZ/docs/inventario/desactivados-$(date +%Y-%m-%d).txt"
ADB="${ADB:-adb}"

uso() {
  sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
}

paquetes_de() {  # paquetes_de grupo1 | grupo2
  awk -v g="$1" '
    /^#/ { seccion = $2; next }
    NF && seccion == g { print $1 }
  ' "$LISTA"
}

comprobar() {
  "$ADB" get-state >/dev/null 2>&1 || { echo "ERROR: no hay tablet conectada por adb" >&2; exit 2; }
  [ -f "$LISTA" ] || { echo "ERROR: falta $LISTA" >&2; exit 2; }
}

listar() {
  for g in grupo1 grupo2 dudoso; do
    echo "== $g: $(paquetes_de "$g" | wc -l) paquetes"
    paquetes_de "$g" | sed 's/^/   /'
  done
}

desactivar() {
  local grupo="$1" pkg total=0 fallos=0
  comprobar
  mkdir -p "$(dirname "$REGISTRO")"
  touch "$REGISTRO"
  while read -r pkg; do
    [ -z "$pkg" ] && continue
    total=$((total + 1))
    if "$ADB" shell pm disable-user --user 0 "$pkg" >/dev/null 2>&1; then
      echo "ok        $pkg" | tee -a "$REGISTRO"
    else
      echo "FALLO     $pkg" | tee -a "$REGISTRO"
      fallos=$((fallos + 1))
    fi
  done < <(paquetes_de "$grupo")
  echo "--- $grupo: $total paquetes, $fallos fallos. Registro: $REGISTRO"
  echo "--- revertir: scripts/limpieza-tablet.sh revertir"
}

revertir() {
  local n=0
  comprobar
  [ -f "$REGISTRO" ] || { echo "No hay registro de hoy ($REGISTRO)"; exit 0; }
  while read -r estado pkg; do
    [ "$estado" = "ok" ] || continue
    if "$ADB" shell pm enable "$pkg" >/dev/null 2>&1; then
      echo "activado  $pkg"
      n=$((n + 1))
    else
      echo "FALLO al activar $pkg"
    fi
  done < "$REGISTRO"
  echo "--- $n paquetes reactivados"
}

case "${1:-}" in
  listar)    listar ;;
  desactivar) [ $# -eq 2 ] || uso; desactivar "$2" ;;
  revertir)  revertir ;;
  *)         uso ;;
esac
