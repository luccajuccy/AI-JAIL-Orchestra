#!/bin/bash
# Script para baixar modelo Ollama e iniciar agente

echo "=================================================="
echo "  🤖 HYPERCODING - Ollama Model Setup"
echo "=================================================="
echo ""
echo "Ollama server está rodando ✓"
echo ""
echo "Escolha um modelo para baixar:"
echo ""
echo "1) deepseek-coder:6.7b  (Recomendado - especializado em código)"
echo "2) mistral              (Leve e rápido)"
echo "3) neural-chat          (Bom equilíbrio)"
echo "4) llama2               (Versátil)"
echo ""
read -p "Escolha [1-4] (padrão: 1): " choice
choice=${choice:-1}

case $choice in
    1) MODEL="deepseek-coder:6.7b" ;;
    2) MODEL="mistral" ;;
    3) MODEL="neural-chat" ;;
    4) MODEL="llama2" ;;
    *) MODEL="deepseek-coder:6.7b" ;;
esac

echo ""
echo "Baixando modelo: $MODEL"
echo "Isto pode levar vários minutos (depende do tamanho e conexão)..."
echo ""

ollama pull "$MODEL"

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Modelo $MODEL baixado com sucesso!"
    echo ""
    echo "Iniciando agente em 5 segundos..."
    sleep 5
    
    cd "$(dirname "$0")"
    # Atualizar a variável de modelo no agente se necessário
    export OLLAMA_MODEL="$MODEL"
    python3 agente.py
else
    echo ""
    echo "✗ Erro ao baixar modelo"
    exit 1
fi
