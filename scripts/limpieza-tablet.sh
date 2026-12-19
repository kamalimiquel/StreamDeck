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
  # En la SM-T110 (Samsung 4.2.2) el shell NO puede cambiar el estado de los
  # paquetes: `pm disable/enable` responde con un volcado de estado de 39 s y deja
  # todo igual. Se comprueba antes de intentarlo con la lista entera.
  local salida
  salida=$("$ADB" shell pm enable com.android.dreams.basic </dev/null 2>&1 | head -20)
  if echo "$salida" | grep -q "dumpstate"; then
    cat >&2 <<'MSG'
ERROR: este firmware no deja desactivar paquetes desde el shell.
       `pm enable/disable` en la SM-T110 responde con un bugreport (dumpstate) y no
       cambia nada: hace falta root, que la especificación descarta.
       Vía alternativa sin root: Ajustes -> Administrador de aplicaciones -> la app
       -> "Desactivar" (reversible desde la misma pantalla).
MSG
    exit 3
  fi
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
    # </dev/null: si no, adb se come la lista por stdin y solo procesa el primero.
    if "$ADB" shell pm disable-user "$pkg" </dev/null >/dev/null 2>&1; then
      if "$ADB" shell pm list packages -d </dev/null 2>/dev/null | grep -q "^package:$pkg$"; then
        echo "ok        $pkg" | tee -a "$REGISTRO"
      else
        echo "FALLO     $pkg (pm respondio ok pero no quedo desactivado)" | tee -a "$REGISTRO"
        fallos=$((fallos + 1))
      fi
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
