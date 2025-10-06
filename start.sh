#!/bin/bash

echo "🚀 Iniciando Sistema de Intranet Universitario"
echo "=============================================="

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker no está instalado"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose no está instalado"
    exit 1
fi

echo "✅ Docker detectado"

# Levantar servicios
echo "🐳 Levantando microservicios..."
docker-compose up -d

echo "⏳ Esperando que los servicios estén listos..."
sleep 30

# Verificar servicios
echo "🔍 Verificando servicios..."
services=("ms1-usuarios:8001" "ms2-cursos:8002" "ms3-biblioteca:8003" "ms4-orquestador:8004" "ms5-analytics:8005")

for service in "${services[@]}"; do
    name=$(echo $service | cut -d: -f1)
    port=$(echo $service | cut -d: -f2)
    
    if curl -f -s "http://localhost:$port/health" > /dev/null; then
        echo "✅ $name está corriendo en puerto $port"
    else
        echo "⚠️  $name puede no estar listo en puerto $port"
    fi
done

echo ""
echo "🌐 URLs disponibles:"
echo "================================"
echo "📊 MS1 (Usuarios):     http://localhost:8001/docs"
echo "📚 MS2 (Cursos):       http://localhost:8002/swagger-ui.html"
echo "📖 MS3 (Biblioteca):   http://localhost:8003/api-docs"
echo "🔄 MS4 (Orquestador):  http://localhost:8004/docs"
echo "📈 MS5 (Analytics):    http://localhost:8005/docs"
echo ""
echo "🎨 Frontend:"
echo "Ejecuta: cd frontend && npm install && npm run dev"
echo "URL: http://localhost:5173"
echo ""
echo "🎉 ¡Sistema listo para usar!"