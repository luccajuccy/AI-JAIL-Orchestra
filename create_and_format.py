#!/usr/bin/env python3
"""
Script para criar a estrutura de diretórios e arquivos do projeto AI Jail.
Execute este script dentro da pasta Hypercoding (ou do diretório raiz do projeto).
"""

import os
import sys
from pathlib import Path

def main():
    project_root = Path.cwd()
    print(f"Criando estrutura do projeto em: {project_root}")

    # Criar pasta .devcontainer
    devcontainer_dir = project_root / ".devcontainer"
    devcontainer_dir.mkdir(exist_ok=True)
    print(f"Pasta criada: {devcontainer_dir}")

    # Conteúdo do devcontainer.json (usando Dockerfile)
    devcontainer_json_content = '''{
    "name": "AI Jail - Python Agent",
    
    // Usando Dockerfile para maior flexibilidade
    "build": {
        "dockerfile": "Dockerfile"
    },

    // Alternativa: usar imagem direta (descomente e comente a linha "build" acima se preferir)
    // "image": "python:3.11-slim",

    "overrideCommand": false,
    "workspaceFolder": "/workspace",

    "mounts": [
        "source=${localWorkspaceFolder},target=/workspace,type=bind,consistency=cached"
    ],

    "runArgs": [
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges:true",
        "--memory=2g",
        "--cpus=1.0"
    ],

    "customizations": {
        "vscode": {
            "extensions": [
                "ms-python.python",
                "ms-python.vscode-pylance"
            ]
        }
    },

    "postCreateCommand": "pip install --no-cache-dir -r requirements.txt",
    "remoteUser": "vscode"
}
'''

    # Escrever devcontainer.json
    devcontainer_json_path = devcontainer_dir / "devcontainer.json"
    with open(devcontainer_json_path, "w", encoding="utf-8") as f:
        f.write(devcontainer_json_content)
    print(f"Arquivo criado: {devcontainer_json_path}")

    # Conteúdo do Dockerfile
    dockerfile_content = '''FROM python:3.11-slim

# Instalar dependências de sistema (exemplo: git, curl)
RUN apt-get update && apt-get install -y --no-install-recommends \\
    git \\
    curl \\
    && rm -rf /var/lib/apt/lists/*

# Criar usuário não-root (se a imagem base não tiver)
RUN useradd -m -s /bin/bash vscode

# Definir diretório de trabalho
WORKDIR /workspace
'''

    dockerfile_path = devcontainer_dir / "Dockerfile"
    with open(dockerfile_path, "w", encoding="utf-8") as f:
        f.write(dockerfile_content)
    print(f"Arquivo criado: {dockerfile_path}")

    # Criar agente.py básico
    agent_py_content = '''#!/usr/bin/env python3
"""
Agente Python de exemplo executando dentro do AI Jail.
"""

def main():
    print("Olá do AI Jail! Agente em execução.")
    # Aqui viria o código do seu agente

if __name__ == "__main__":
    main()
'''

    agent_py_path = project_root / "agente.py"
    with open(agent_py_path, "w", encoding="utf-8") as f:
        f.write(agent_py_content)
    print(f"Arquivo criado: {agent_py_path}")

    # Criar requirements.txt vazio (ou com alguns pacotes)
    requirements_txt_path = project_root / "requirements.txt"
    with open(requirements_txt_path, "w", encoding="utf-8") as f:
        f.write("# Adicione aqui as dependências do seu agente\n")
    print(f"Arquivo criado: {requirements_txt_path}")

    print("\nEstrutura do projeto AI Jail criada com sucesso!")
    print("Próximos passos:")
    print("1. Abra o VS Code nesta pasta.")
    print("2. Pressione F1 e execute 'Remote-Containers: Reopen in Container'.")
    print("3. O ambiente será construído e você poderá executar agente.py dentro do contêiner.")

if __name__ == "__main__":
    main()