#!/bin/bash
# Script para iniciar o agente com aguarde de modelo Ollama

echo "[$(date)] Aguardando disponibilidade de modelo Ollama..."

max_attempts=60
attempt=0

while [ $attempt -lt $max_attempts ]; do
    response=$(curl -s -X POST http://localhost:11434/api/generate \
        -d '{"model":"deepseek-coder:6.7b","prompt":"test","stream":false}' 2>&1)
    
    if echo "$response" | grep -q '"response"'; then
        echo "[$(date)] ✓ Modelo disponível! Iniciando agente..."
        python3 agente.py
        exit 0
    fi
    
    echo "[$(date)] Tentativa $((attempt+1))/$max_attempts - Modelo ainda não disponível..."
    sleep 10
    attempt=$((attempt+1))
done

echo "[$(date)] ✗ Timeout aguardando modelo. Por favor execute em outro terminal:"
echo "    ollama pull deepseek-coder:6.7b"
exit 1
