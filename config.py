#!/usr/bin/env python3
"""
Configuração e inicialização do AI Jail v2.0.
Otimizado para baixa memória e operações assíncronas.
Consulte PROJECT_REFERENCE.md para detalhes completos.
"""

import os
from pathlib import Path

# ============================================================================
# VARIÁVEIS DE CONFIGURAÇÃO DO PROJETO
# ============================================================================

# Ambiente
PROJECT_ROOT = Path(__file__).parent
PROJECT_NAME = "AI Jail"
PROJECT_VERSION = "2.0.0"
PYTHON_VERSION = "3.13+"

# Caminhos
VENV_PATH = PROJECT_ROOT / "venv"
APP_DATA_PATH = PROJECT_ROOT / "app-data"
APP_OUTPUT_PATH = PROJECT_ROOT / "app-output"
REPORTS_DIR = PROJECT_ROOT / "reports"
LOGS_DIR = PROJECT_ROOT / "logs"

# Configurações Docker
DOCKER_IMAGE_NAME = "ai-jail"
DOCKER_CONTAINER_NAME = "ai-jail-container"
DOCKER_NETWORK = "ai-jail-network"

# Recursos (limits)
DOCKER_CPU_LIMIT = "2"
DOCKER_MEMORY_LIMIT = "1G"
DOCKER_MEMORY_RESERVATION = "512M"

# ============================================================================
# CONFIGURAÇÕES DO OLLAMA (v2.0 - Async)
# ============================================================================

# Endpoint do Ollama (usando /api/chat, não /api/generate)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat")
OLLAMA_MODEL_MAIN = os.getenv("OLLAMA_MODEL_MAIN", "deepseek-coder:latest")
OLLAMA_MODEL_HEAVY = os.getenv("OLLAMA_MODEL_HEAVY", "deepseek-coder:6.7b")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "180"))
OLLAMA_NUM_CTX_MAIN = 2048
OLLAMA_NUM_CTX_HEAVY = 4096

# ============================================================================
# CONFIGURAÇÕES DO LOOP (v2.0)
# ============================================================================

MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "100"))
SLEEP_BETWEEN_ACTIONS = float(os.getenv("SLEEP_BETWEEN_ACTIONS", "1.0"))

# Scheduler (executar durante horário específico)
SCHEDULER_ENABLED = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"
SCHEDULER_START_HOUR = int(os.getenv("SCHEDULER_START_HOUR", "2"))
SCHEDULER_END_HOUR = int(os.getenv("SCHEDULER_END_HOUR", "6"))

# FastAPI
FASTAPI_HOST = os.getenv("FASTAPI_HOST", "0.0.0.0")
FASTAPI_PORT = int(os.getenv("FASTAPI_PORT", "8000"))
FASTAPI_RELOAD = os.getenv("FASTAPI_RELOAD", "false").lower() == "true"

# ============================================================================
# PADRÕES DO PROJETO
# ============================================================================

PYTHON_ENCODING = "utf-8"
STYLE_GUIDE = "PEP 8"

# Documentação obrigatória
REQUIRED_DOCS = [
    "PROJECT_REFERENCE.md",      # Referência principal (OBRIGATÓRIO)
    "DOCKER_SETUP.md",           # Setup Docker
]

# Arquivos Python obrigatórios
REQUIRED_PYTHON_FILES = [
    "agente.py",                 # Agente principal
    "manage.py",                 # Gerenciador
]

# ============================================================================
# INFORMAÇÕES DO PROJETO
# ============================================================================

PROJECT_INFO = {
    "nome": PROJECT_NAME,
    "versão": PROJECT_VERSION,
    "data_criação": "5 de março de 2026",
    "linguagem_backend": "Python 3.13+",
    "linguagem_frontend": "N/A",
    "infraestrutura": "Docker + Docker Compose",
    "responsável": "GitHub Copilot (Agente)",
}

# ============================================================================
# SEGURANÇA (AI JAIL)
# ============================================================================

SECURITY_FEATURES = {
    "filesystem_isolation": True,
    "network_isolation": True,
    "read_only_filesystem": True,
    "resource_limits": True,
    "capabilities_dropped": True,
    "no_tty_access": True,
    "no_stdin_access": True,
}

# ============================================================================
# COMANDOS DISPONÍVEIS
# ============================================================================

COMMANDS = {
    "docker:build": "Build da imagem Docker",
    "docker:up": "Inicia container isolado",
    "docker:logs": "Mostra logs do container",
    "docker:down": "Para o container",
    "local:run": "Executa agente localmente",
    "local:install": "Instala dependências (venv)",
    "status": "Mostra status do projeto",
    "help": "Mostra mensagem de ajuda",
}

# ============================================================================
# VERIFICAÇÕES
# ============================================================================

def verify_project_structure() -> bool:
    """Verifica se a estrutura do projeto está correta."""
    print("🔍 Verificando estrutura do projeto...")
    
    # Verificar documentação
    missing_docs = []
    for doc in REQUIRED_DOCS:
        if not (PROJECT_ROOT / doc).exists():
            missing_docs.append(doc)
    
    if missing_docs:
        print(f"⚠️  Documentação faltante: {', '.join(missing_docs)}")
        return False
    
    # Verificar arquivos Python
    missing_py = []
    for py_file in REQUIRED_PYTHON_FILES:
        if not (PROJECT_ROOT / py_file).exists():
            missing_py.append(py_file)
    
    if missing_py:
        print(f"⚠️  Arquivos Python faltando: {', '.join(missing_py)}")
        return False
    
    # Verificar diretórios
    for dir_path in [APP_DATA_PATH, APP_OUTPUT_PATH]:
        if not dir_path.exists():
            print(f"📁 Criando diretório: {dir_path.name}")
            dir_path.mkdir(parents=True, exist_ok=True)
    
    print("✅ Estrutura do projeto verificada com sucesso!")
    return True


def print_welcome():
    """Imprime mensagem de boas-vindas."""
    welcome = f"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║                     AI JAIL - v{PROJECT_VERSION}                       ║
║                   Ambiente de Agente Isolado                    ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝

📋 Referência Principal: PROJECT_REFERENCE.md

🚀 Próximos Passos:

1️⃣  Ler PROJECT_REFERENCE.md (OBRIGATÓRIO)
2️⃣  Instalar Docker (se não tiver)
   → Consulte DOCKER_SETUP.md

3️⃣  Executar comando de sua escolha:
   - Local:    python manage.py local:run
   - Docker:   python manage.py docker:up

ℹ️  Mais informações: python manage.py help

    """
    print(welcome)


if __name__ == "__main__":
    verify_project_structure()
    print_welcome()
