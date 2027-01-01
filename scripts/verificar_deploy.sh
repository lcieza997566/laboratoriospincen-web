#!/bin/bash
# Script de verificación del sitio en Vercel y la API en Railway
# Uso: ./scripts/verificar_deploy.sh [URL_BASE]
# Ejemplo: ./scripts/verificar_deploy.sh https://institucional.laboratoriospincen.com.ar

set -e

URL_BASE="${1:-https://institucional.laboratoriospincen.com.ar}"
API_BASE_URL="${API_BASE_URL:-https://diptokill-api-production.up.railway.app}"
API_KEY="${PUBLIC_APP_API_KEY:-}"

check_url() {
    local path="$1"
    local label="$2"
    local http_code

    http_code=$(curl -s -o /dev/null -w "%{http_code}" "$URL_BASE$path")
    if [ "$http_code" = "200" ]; then
        echo "  OK $label (HTTP 200)"
    else
        echo "  FALLO $label (HTTP $http_code)"
    fi
}

echo "========================================"
echo "  VERIFICACIÓN DE DESPLIEGUE"
echo "========================================"
echo ""
echo "URL base: $URL_BASE"
echo ""

echo "[1/4] Sitio y páginas principales..."
check_url "/" "Inicio"
check_url "/diptokill-bt/" "DiptoKill-BT"
check_url "/ventas/" "Tienda"
check_url "/checkout/" "Checkout"
check_url "/pedido/" "Seguimiento de pedidos"
check_url "/pago/exito/" "Retorno de pago"

echo ""
echo "[2/4] Health check de la API Railway..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$API_BASE_URL/health")
if [ "$HTTP_CODE" = "200" ]; then
    echo "  OK API /health (HTTP 200)"
else
    echo "  FALLO API /health (HTTP $HTTP_CODE)"
fi

echo ""
echo "[3/4] Catálogo..."
if [ -z "$API_KEY" ]; then
    echo "  OMITIDO: definí PUBLIC_APP_API_KEY en el entorno para probar este endpoint."
else
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -H "X-API-Key: $API_KEY" "$API_BASE_URL/v1/catalog")
    if [ "$HTTP_CODE" = "200" ]; then
        echo "  OK API /v1/catalog (HTTP 200)"
    else
        echo "  FALLO API /v1/catalog (HTTP $HTTP_CODE)"
    fi
fi

echo ""
echo "[4/4] Páginas legales de la API..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$API_BASE_URL/privacidad")
[ "$HTTP_CODE" = "200" ] && echo "  OK Privacidad (HTTP 200)" || echo "  FALLO Privacidad (HTTP $HTTP_CODE)"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$API_BASE_URL/eliminar-datos")
[ "$HTTP_CODE" = "200" ] && echo "  OK Eliminación de datos (HTTP 200)" || echo "  FALLO Eliminación de datos (HTTP $HTTP_CODE)"

echo ""
echo "========================================"
echo "  VERIFICACIÓN COMPLETADA"
echo "========================================"