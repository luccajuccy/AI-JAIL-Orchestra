#!/bin/bash
# Script para executar o Mini Agente e visualizar resultados

set -e

PROJECT_DIR="/home/morpho/Documentos/Hypercoding"
cd "$PROJECT_DIR"

echo "╔════════════════════════════════════════════════════════════════╗"
echo "║           🤖 MINI AGENTE - SCRIPT DE EXECUÇÃO                 ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Cores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Opção 1: Executar mini agente
if [ "$1" == "run" ] || [ -z "$1" ]; then
    echo -e "${BLUE}▶ Limpando saída anterior...${NC}"
    rm -rf miniagente-output/
    
    echo -e "${BLUE}▶ Executando Mini Agente...${NC}"
    python3 miniagente.py
    
    echo -e "${GREEN}✓ Execução concluída!${NC}"
    echo ""
fi

# Opção 2: Visualizar relatório
if [ "$1" == "report" ] || [ "$1" == "all" ]; then
    echo -e "${BLUE}▶ Relatório de Resultado:${NC}"
    cat MINIAGENTE_RESULT.md
    echo ""
fi

# Opção 3: Visualizar sumário
if [ "$1" == "summary" ] || [ "$1" == "all" ]; then
    echo -e "${BLUE}▶ Sumário Visual:${NC}"
    cat MINIAGENTE_SUMMARY.txt
    echo ""
fi

# Opção 4: Visualizar arquivo de progresso
if [ "$1" == "progress" ] || [ "$1" == "all" ]; then
    if [ -f "miniagente-output/mini_progress.md" ]; then
        echo -e "${BLUE}▶ Progresso do Teste:${NC}"
        cat miniagente-output/mini_progress.md
        echo ""
    fi
fi

# Opção 5: Listar arquivos criados
if [ "$1" == "files" ] || [ "$1" == "all" ]; then
    echo -e "${BLUE}▶ Arquivos Criados:${NC}"
    if [ -d "miniagente-output" ]; then
        find miniagente-output -type f ! -path "*/logs/*" -exec ls -lh {} \; | awk '{print "   " $9 " (" $5 ")"}'
    fi
    echo ""
fi

# Opção 6: Executar arquivos Python criados
if [ "$1" == "test" ]; then
    echo -e "${BLUE}▶ Testando Arquivos Python Criados:${NC}"
    if [ -f "miniagente-output/hello.py" ]; then
        echo -e "${YELLOW}  Executando hello.py:${NC}"
        python3 miniagente-output/hello.py
        echo ""
    fi
    if [ -f "miniagente-output/app.py" ]; then
        echo -e "${YELLOW}  Executando app.py:${NC}"
        python3 miniagente-output/app.py
        echo ""
    fi
fi

# Opção 7: Mostrar ajuda
if [ "$1" == "help" ] || [ "$1" == "-h" ] || [ "$1" == "--help" ]; then
    echo "Uso: bash run_miniagente.sh [opcao]"
    echo ""
    echo "Opções:"
    echo "  run       - Executar mini agente (padrão)"
    echo "  report    - Mostrar relatório detalhado"
    echo "  summary   - Mostrar sumário visual"
    echo "  progress  - Mostrar arquivo de progresso"
    echo "  files     - Listar arquivos criados"
    echo "  test      - Testar arquivos Python criados"
    echo "  all       - Executar tudo (report + summary + progress + files)"
    echo "  help      - Mostrar esta mensagem"
    echo ""
    exit 0
fi

echo -e "${GREEN}✓ Pronto! Use 'bash run_miniagente.sh help' para mais opções${NC}"
