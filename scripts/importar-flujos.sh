#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

: "${TELEGRAM_BOT_TOKEN:?Exporta TELEGRAM_BOT_TOKEN con el token del bot de produccion}"

NS=etsiibot
CRED_ID=E3S5y8cFDtGBfyAd
ORDEN="leer-calendario entregas resumen estado ayuda carga estres avisos-entregas receptor"
POD=$(kubectl get pod -n "$NS" -l app=n8n-main -o jsonpath='{.items[0].metadata.name}')

n8n() {
  kubectl exec -n "$NS" "$POD" -- n8n "$@" 2>&1 | grep -v -e "Postgres 16" -e "license SDK" -e "migration lock" || true
}

echo "Importando la credencial de Telegram"
printf '[{"id":"%s","name":"Telegram ETSIIBot","type":"telegramApi","data":{"accessToken":"%s"}}]' "$CRED_ID" "$TELEGRAM_BOT_TOKEN" \
  | kubectl exec -i -n "$NS" "$POD" -- sh -c 'cat > /tmp/cred.json'
n8n import:credentials --input=/tmp/cred.json
kubectl exec -n "$NS" "$POD" -- rm -f /tmp/cred.json

echo "Copiando los flujos"
kubectl exec -n "$NS" "$POD" -- sh -c 'rm -rf /tmp/flujos && mkdir -p /tmp/flujos'
for f in n8n/flujos/*.json; do
  kubectl exec -i -n "$NS" "$POD" -- sh -c "cat > /tmp/flujos/$(basename "$f")" < "$f"
done

echo "Importando los flujos"
n8n import:workflow --separate --input=/tmp/flujos/

echo "Publicando los flujos"
for nombre in $ORDEN; do
  id=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['id'])" "n8n/flujos/$nombre.json")
  echo "- $nombre ($id)"
  n8n publish:workflow --id="$id"
done

echo "Listo"