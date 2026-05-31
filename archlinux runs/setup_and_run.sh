#!/bin/bash
# Script para iniciar Ollama com modelo e agente

echo "=================================================="
echo "  🤖 HIPERCODING - Agent Setup"
echo "=================================================="
echo ""

# Verificar se ollama serve está rodando
echo "[1/4] Verificando Ollama server..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✓ Ollama server está rodando"
else
    echo "✗ Ollama server NÃO está rodando"
    echo ""
    echo "Para iniciar Ollama, abra outro terminal e execute:"
    echo "  ollama serve"
    echo ""
    read -p "Pressione Enter quando tiver iniciado ollama serve..."
fi

# Verificar e listar modelos disponíveis
echo ""
echo "[2/4] Verificando modelos disponíveis..."
models=$(curl -s http://localhost:11434/api/tags 2>/dev/null | grep -o '"name":"[^"]*"' | cut -d'"' -f4)

if [ -z "$models" ]; then
    echo "⚠️  Nenhum modelo disponível"
    echo ""
    echo "Para baixar o modelo deepseek-coder, abra outro terminal e execute:"
    echo "  ollama pull deepseek-coder:6.7b"
    echo ""
    echo "Ou para um modelo mais leve:"
    echo "  ollama pull mistral"
    echo "  ollama pull neural-chat"
    echo ""
    read -p "Pressione Enter quando tiver baixado um modelo..."
else
    echo "✓ Modelos disponíveis:"
    echo "$models" | sed 's/^/  - /'
fi

# Aguardar até que um modelo esteja disponível
echo ""
echo "[3/4] Aguardando modelo estar carregado..."
max_wait=300
waited=0

while [ $waited -lt $max_wait ]; do
    test_response=$(curl -s -X POST http://localhost:11434/api/generate \
        -d '{"model":"deepseek-coder:6.7b","prompt":"test","stream":false}' 2>&1)
    
    if echo "$test_response" | grep -q '"response"'; then
        echo "✓ Modelo deepseek-coder:6.7b está pronto!"
        break
    fi
    
    # Tentar outros modelos se disponível
    if echo "$test_response" | grep -q "mistral"; then
        echo "⚠️  deepseek-coder não encontrado, tentando mistral..."
        test_response=$(curl -s -X POST http://localhost:11434/api/generate \
            -d '{"model":"mistral","prompt":"test","stream":false}' 2>&1)
        
        if echo "$test_response" | grep -q '"response"'; then
            echo "✓ Modelo mistral está pronto!"
            break
        fi
    fi
    
    sleep 5
    waited=$((waited + 5))
    echo "  ... aguardando ($waited/$max_wait segundos)"
done

# Iniciar agente
echo ""
echo "[4/4] Iniciando agente Ralph Loop..."
cd "$(dirname "$0")"
python3 agente.py

