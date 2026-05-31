#!/usr/bin/env python3
"""
Script de gerenciamento do AI Jail.

Gerencia build, execução e configuração do ambiente.
Referência: PROJECT_REFERENCE.md
"""

import sys
import subprocess
from pathlib import Path


class AIJailManager:
    """Gerenciador do ambiente AI Jail."""

    def __init__(self):
        """Inicializa o gerenciador."""
        self.project_root = Path(__file__).parent
        self.venv_path = self.project_root / "venv"

    def run_command(self, cmd: list, description: str = "") -> int:
        """Executa um comando do shell."""
        if description:
            print(f"\n▶ {description}")
        print(f"  $ {' '.join(cmd)}\n")
        return subprocess.call(cmd, cwd=self.project_root)

    def check_venv(self) -> bool:
        """Verifica se venv existe."""
        return (self.venv_path / "bin" / "python").exists()

    def check_docker(self) -> bool:
        """Verifica se Docker está instalado."""
        try:
            return subprocess.call(
                ["docker", "--version"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            ) == 0
        except FileNotFoundError:
            return False

    def build_docker(self) -> int:
        """Build da imagem Docker."""
        if not self.check_docker():
            print("❌ Docker não está instalado!")
            print("📖 Consulte DOCKER_SETUP.md para instruções")
            return 1
        
        return self.run_command(
            ["docker", "compose", "build"],
            "Buildando imagem Docker..."
        )

    def up_docker(self) -> int:
        """Inicia container Docker."""
        if not self.check_docker():
            print("❌ Docker não está instalado!")
            return 1
        
        return self.run_command(
            ["docker", "compose", "up", "-d"],
            "Iniciando container Docker..."
        )

    def logs_docker(self) -> int:
        """Mostra logs do container."""
        if not self.check_docker():
            print("❌ Docker não está instalado!")
            return 1
        
        return self.run_command(
            ["docker", "compose", "logs", "-f", "ai-jail"],
            "Mostrando logs do container..."
        )

    def down_docker(self) -> int:
        """Para o container Docker."""
        if not self.check_docker():
            print("❌ Docker não está instalado!")
            return 1
        
        return self.run_command(
            ["docker", "compose", "down"],
            "Parando container Docker..."
        )

    def run_local(self) -> int:
        """Executa agente localmente (desenvolvimento)."""
        if not self.check_venv():
            print("❌ Virtual environment não encontrado!")
            print("Execute: python3 -m venv venv")
            return 1
        
        python_cmd = self.venv_path / "bin" / "python"
        return self.run_command(
            [str(python_cmd), "agente.py"],
            "Executando agente localmente..."
        )

    def install_deps(self) -> int:
        """Instala dependências no venv."""
        if not self.check_venv():
            print("❌ Virtual environment não encontrado!")
            return 1
        
        pip_cmd = self.venv_path / "bin" / "pip"
        return self.run_command(
            [str(pip_cmd), "install", "-r", "requirements.txt"],
            "Instalando dependências..."
        )

    def show_status(self) -> None:
        """Mostra status do projeto."""
        print("\n" + "=" * 60)
        print("📊 Status do AI Jail")
        print("=" * 60)
        
        status = {
            "Virtual Environment": "✅" if self.check_venv() else "❌",
            "Docker": "✅" if self.check_docker() else "❌",
            "requirements.txt": "✅" if (self.project_root / "requirements.txt").exists() else "❌",
            "PROJECT_REFERENCE.md": "✅" if (self.project_root / "PROJECT_REFERENCE.md").exists() else "❌",
        }
        
        for item, status_icon in status.items():
            print(f"  {status_icon} {item}")
        
        print("=" * 60 + "\n")

    def show_help(self) -> None:
        """Mostra mensagem de ajuda."""
        help_text = """
╔════════════════════════════════════════════════════════════════╗
║                   AI Jail - Gerenciador                       ║
╚════════════════════════════════════════════════════════════════╝

Uso: python manage.py <comando>

COMANDOS DOCKER:
  docker:build      - Build da imagem Docker
  docker:up         - Inicia container isolado
  docker:logs       - Mostra logs do container
  docker:down       - Para o container

COMANDOS DESENVOLVIMENTO:
  local:run         - Executa agente localmente
  local:install     - Instala dependências (venv)

UTILITÁRIOS:
  status            - Mostra status do projeto
  help              - Mostra esta mensagem

REFERÊNCIA:
  📄 PROJECT_REFERENCE.md   - Documentação principal
  🐳 DOCKER_SETUP.md         - Setup do Docker

EXEMPLO:
  python manage.py docker:up
  python manage.py docker:logs
  python manage.py local:run
        """
        print(help_text)

    def run(self, command: str) -> int:
        """Executa comando."""
        self.show_status()
        
        if command == "docker:build":
            return self.build_docker()
        elif command == "docker:up":
            return self.up_docker()
        elif command == "docker:logs":
            return self.logs_docker()
        elif command == "docker:down":
            return self.down_docker()
        elif command == "local:run":
            return self.run_local()
        elif command == "local:install":
            return self.install_deps()
        elif command == "status":
            return 0
        elif command == "help":
            self.show_help()
            return 0
        else:
            print(f"❌ Comando desconhecido: {command}")
            print("Use 'python manage.py help' para ver os comandos disponíveis")
            return 1


def main():
    """Função principal."""
    if len(sys.argv) < 2:
        print("Uso: python manage.py <comando>")
        print("Use 'python manage.py help' para ver os comandos disponíveis")
        sys.exit(1)
    
    manager = AIJailManager()
    exit_code = manager.run(sys.argv[1])
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
