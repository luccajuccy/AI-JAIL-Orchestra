#!/bin/bash
# Script para baixar modelo e iniciar agente
# Execute este script em um terminal onde ollama está disponível

echo "Iniciando download do modelo deepseek-coder:6.7b..."
echo ""

# Se ollama não estiver no PATH, tente encontrá-lo
if ! command -v ollama &> /dev/null; then
    echo "❌ ollama não encontrado no PATH"
    echo "Mas você rodou 'ollama list' com sucesso, então está instalado."
    echo ""
    echo "Tente uma destas opções:"
    echo "1. Verifique sua configuração de shell/PATH"
    echo "2. Use a instalação local (pode estar em ~/.local/bin/ollama ou /opt/ollama)"
    echo ""
    exit 1
fi

echo "Modelo: deepseek-coder:6.7b"
echo "Tamanho: ~4.1GB"
echo "Tempo: 5-30 minutos (depende de sua conexão)"
echo ""

ollama pull deepseek-coder:6.7b

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Modelo baixado com sucesso!"
    echo ""
    echo "Aguardando agente iniciar..."
    sleep 3
else
    echo ""
    echo "❌ Erro ao baixar modelo"
    exit 1
fi
