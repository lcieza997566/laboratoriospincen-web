#!/bin/bash
# Script de verificación del despliegue en Vercel
# Uso: ./scripts/verificar_deploy.sh [URL_BASE]
# Ejemplo: ./scripts/verificar_deploy.sh https://institucional.laboratoriospincen.com.ar

set -e

URL_BASE="${1:-https://laboratoriospincen.vercel.app}"
API_KEY="e4a6868bd5bebf4fdfec501058b645162c7b840a6d7b3a5d9fafbddf8a3286bf"

echo "========================================"
echo "  VERIFICACIÓN DE DESPLIEGUE VERCEL"
echo "========================================"
echo ""
echo "URL base: $URL_BASE"
echo ""

# 1. Sitio principal
echo "[1/5] Verificando sitio principal..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$URL_BASE/")
if [ "$HTTP_CODE" = "200" ]; then
    echo "  ✅ Sitio principal: OK (HTTP 200)"
else
    echo "  ❌ Sitio principal: FALLO (HTTP $HTTP_CODE)"
fi

# 2. Health check de la API
echo ""
echo "[2/5] Verificando health check de la API..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$URL_BASE/api/health")
if [ "$HTTP_CODE" = "200" ]; then
    echo "  ✅ API /api/health: OK (HTTP 200)"
    echo "     Respuesta: $(curl -s "$URL_BASE/api/health")"
else
    echo "  ❌ API /api/health: FALLO (HTTP $HTTP_CODE)"
fi

# 3. Catálogo de productos
echo ""
echo "[3/5] Verificando catálogo de productos..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -H "X-API-Key: $API_KEY" "$URL_BASE/api/catalog")
if [ "$HTTP_CODE" = "200" ]; then
    echo "  ✅ API /api/catalog: OK (HTTP 200)"
    PRODUCTOS=$(curl -s -H "X-API-Key: $API_KEY" "$URL_BASE/api/catalog" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f'{len(d.get(\"products\",[]))} productos')" 2>/dev/null || echo "N/A")
    echo "     Productos: $PRODUCTOS"
else
    echo "  ❌ API /api/catalog: FALLO (HTTP $HTTP_CODE)"
fi

# 4. Página de privacidad
echo ""
echo "[4/5] Verificando página de privacidad..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$URL_BASE/api/privacidad")
if [ "$HTTP_CODE" = "200" ]; then
    echo "  ✅ Página de privacidad: OK (HTTP 200)"
else
    echo "  ❌ Página de privacidad: FALLO (HTTP $HTTP_CODE)"
fi

# 5. Página de eliminación de datos
echo ""
echo "[5/5] Verificando página de eliminación de datos..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "$URL_BASE/api/eliminar-datos")
if [ "$HTTP_CODE" = "200" ]; then
    echo "  ✅ Página de eliminación de datos: OK (HTTP 200)"
else
    echo "  ❌ Página de eliminación de datos: FALLO (HTTP $HTTP_CODE)"
fi

echo ""
echo "========================================"
echo "  VERIFICACIÓN COMPLETADA"
echo "========================================"