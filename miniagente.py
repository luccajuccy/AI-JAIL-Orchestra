#!/usr/bin/env python3
"""
Mini Agente - Teste de Lógica do Ralph Loop
Cria arquivos .py e .html de forma autônoma
"""

import os
import json
import time
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional, Tuple

# =============================================================================
# CONFIGURAÇÕES
# =============================================================================

WORKSPACE = Path.cwd()
OUTPUT_DIR = WORKSPACE / "miniagente-output"
STATE_FILE = OUTPUT_DIR / "mini_progress.md"
LOGS_DIR = OUTPUT_DIR / "logs"

# Simular um "modelo" com respostas pré-definidas
MOCK_RESPONSES = {
    0: '{"acao": "criar_arquivo", "detalhes": {"caminho": "miniagente-output/hello.py", "conteudo": "#!/usr/bin/env python3\\n# Teste do Mini Agente\\nprint(\'Olá, Mini Agente!\')\\nprint(\'Teste bem-sucedido!\')"}}',
    1: '{"acao": "criar_arquivo", "detalhes": {"caminho": "miniagente-output/index.html", "conteudo": "<!DOCTYPE html>\\n<html>\\n<head>\\n  <title>Mini Agente Test</title>\\n  <style>body { font-family: Arial; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 50px; text-align: center; }\\n  .container { background: rgba(0,0,0,0.3); padding: 40px; border-radius: 10px; }\\n  h1 { margin: 0; }\\n  </style>\\n</head>\\n<body>\\n  <div class=\'container\'>\\n    <h1>Mini Agente em Acao</h1>\\n    <p>Este arquivo HTML foi criado automaticamente!</p>\\n    <p>O agente funcionou corretamente.</p>\\n  </div>\\n</body>\\n</html>"}}',
    2: '{"acao": "criar_arquivo", "detalhes": {"caminho": "miniagente-output/app.py", "conteudo": "#!/usr/bin/env python3\\nclass MinApp:\\n    def __init__(self):\\n        self.name = \'Mini Agente App\'\\n        self.version = \'1.0\'\\n    def run(self):\\n        print(f\'{self.name} v{self.version}\')\\n        print(\'Sistema funcionando!\')\\n        return True\\nif __name__ == \'__main__\':\\n    app = MinApp()\\n    app.run()"}}',
    3: '{"acao": "criar_arquivo", "detalhes": {"caminho": "miniagente-output/style.html", "conteudo": "<!DOCTYPE html>\\n<html>\\n<head>\\n  <title>Stylesheet Showcase</title>\\n  <style>* { margin: 0; padding: 0; }\\n    body { font-family: Arial; background: linear-gradient(to right, #1e3c72, #2a5298); min-height: 100vh; display: flex; justify-content: center; align-items: center; }\\n    .grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; max-width: 600px; }\\n    .card { background: white; padding: 20px; border-radius: 8px; transition: transform 0.3s; }\\n    .card:hover { transform: translateY(-5px); }\\n    .card h2 { color: #1e3c72; margin-bottom: 10px; }\\n  </style>\\n</head>\\n<body>\\n  <div class=\'grid\'>\\n    <div class=\'card\'><h2>Teste 1</h2><p>Sucesso!</p></div>\\n    <div class=\'card\'><h2>Objetivo</h2><p>Validar execucao.</p></div>\\n    <div class=\'card\'><h2>Status</h2><p>Funcional.</p></div>\\n    <div class=\'card\'><h2>Resultado</h2><p>Passou!</p></div>\\n  </div>\\n</body>\\n</html>"}}',
    4: '{"acao": "concluido", "detalhes": {}}'
}

# =============================================================================
# UTILITÁRIOS
# =============================================================================

def setup_dirs():
    """Cria diretórios necessários."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    LOGS_DIR.mkdir(exist_ok=True)

def log_message(msg: str, level: str = "INFO"):
    """Log com timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [{level}] {msg}"
    print(log_entry)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / f"miniagente_{datetime.now().strftime('%Y%m%d')}.log"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_entry + "\n")

def write_file(path: Path, content: str):
    """Escreve arquivo com criação de diretórios."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    log_message(f"✓ Arquivo criado: {path.relative_to(WORKSPACE)}")

def read_file(path: Path) -> str:
    """Lê arquivo."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""

# =============================================================================
# SIMULADOR DO MODELO (MOCK)
# =============================================================================

class MockModel:
    """Simula respostas do modelo Ollama."""

    def __init__(self):
        self.call_count = 0

    def generate(self, prompt: str) -> Optional[str]:
        """Retorna resposta pré-definida baseada no número de chamada."""
        response = MOCK_RESPONSES.get(self.call_count)
        self.call_count += 1
        if response:
            log_message(f"Modelo retornou: {response[:60]}...")
            return response
        return None

# =============================================================================
# EXECUTOR DE AÇÕES (Do agente principal)
# =============================================================================

class ActionExecutor:
    """Executa ações de criação de arquivo."""

    @staticmethod
    def criar_arquivo(detalhes: Dict) -> Tuple[str, str]:
        """Cria um arquivo."""
        caminho = detalhes.get("caminho", "")
        conteudo = detalhes.get("conteudo", "")
        
        if not caminho:
            return "ERRO", "Caminho não especificado"
        
        try:
            full_path = WORKSPACE / caminho
            write_file(full_path, conteudo)
            return "OK", f"Arquivo criado: {caminho}"
        except Exception as e:
            return "ERRO", str(e)

    @staticmethod
    def concluido() -> Tuple[str, str]:
        """Marca como concluído."""
        return "FIM", "Projeto finalizado com sucesso!"

    @classmethod
    def execute(cls, action: Dict) -> Tuple[str, str]:
        """Executa ação baseada no tipo."""
        acao = action.get("acao")
        detalhes = action.get("detalhes", {})
        
        if acao == "criar_arquivo":
            return cls.criar_arquivo(detalhes)
        elif acao == "concluido":
            return cls.concluido()
        else:
            return "ERRO", f"Ação desconhecida: {acao}"

# =============================================================================
# GERENCIADOR DE ESTADO
# =============================================================================

class StateManager:
    """Gerencia o arquivo de progresso do mini agente."""

    def __init__(self, state_path: Path):
        self.state_path = state_path
        self.ensure_initial_state()

    def ensure_initial_state(self):
        """Cria arquivo de estado inicial."""
        if not self.state_path.exists():
            header = f"""# Progresso do Mini Agente
Iniciado em: {datetime.now().isoformat()}

## Objetivo
Validar lógica de criação de arquivos .py e .html automaticamente

## Histórico de Ações
| Iteração | Timestamp | Ação | Resultado | Status |
|----------|-----------|------|-----------|--------|
"""
            write_file(self.state_path, header)
            log_message("Arquivo de estado inicial criado")

    def append_action(self, iteration: int, action: str, result: str, status: str = "OK"):
        """Adiciona ação ao histórico."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        action_esc = action.replace("|", "\\|")[:40]
        result_esc = result.replace("|", "\\|")[:40]
        line = f"\n| {iteration} | {timestamp} | {action_esc} | {result_esc} | {status} |"
        with open(self.state_path, "a", encoding="utf-8") as f:
            f.write(line)

# =============================================================================
# MINI AGENTE PRINCIPAL
# =============================================================================

class MiniAgente:
    """Mini agente autônomo para teste de lógica."""

    def __init__(self):
        self.model = MockModel()
        self.executor = ActionExecutor()
        self.state_mgr = StateManager(STATE_FILE)
        self.iteration = 0
        self.metrics = {
            "arquivos_criados": 0,
            "erros": 0,
            "tempo_total": 0
        }

    def print_banner(self):
        """Exibe banner."""
        print("\n" + "="*70)
        print("🤖 MINI AGENTE - TESTE DE LÓGICA DO RALPH LOOP")
        print("="*70)
        print("Objetivo: Criar arquivos .py e .html automaticamente")
        print("Modelo: Mock (respostas pré-definidas)")
        print("="*70 + "\n")

    def print_iteration_info(self):
        """Exibe info da iteração."""
        print(f"\n{'─'*70}")
        print(f"Iteração {self.iteration}")
        print(f"{'─'*70}")

    def print_summary(self):
        """Exibe sumário final."""
        print("\n" + "="*70)
        print("📊 RESUMO FINAL DO MINI AGENTE")
        print("="*70)
        print(f"✓ Iterações realizadas: {self.iteration}")
        print(f"✓ Arquivos criados: {self.metrics['arquivos_criados']}")
        print(f"✓ Erros encontrados: {self.metrics['erros']}")
        print(f"✓ Tempo total: {self.metrics['tempo_total']:.2f}s")
        print("="*70 + "\n")

    def run(self):
        """Executa o mini agente."""
        start_time = time.time()
        self.print_banner()
        setup_dirs()

        while True:
            self.iteration += 1
            self.print_iteration_info()

            # Obter resposta do modelo (simulado)
            resposta = self.model.generate("")
            if not resposta:
                log_message("Sem mais ações. Encerrando.", "INFO")
                break

            # Extrair JSON
            json_match = re.search(r'\{.*\}', resposta, re.DOTALL)
            if not json_match:
                log_message("Não foi possível extrair JSON", "ERROR")
                self.metrics["erros"] += 1
                continue

            try:
                action = json.loads(json_match.group())
                log_message(f"Ação decodificada: {action.get('acao')}")
                print(f"\n  → Ação: {action.get('acao')}")
                
                if action.get('acao') == 'criar_arquivo':
                    detalhes = action.get('detalhes', {})
                    print(f"  → Arquivo: {detalhes.get('caminho')}")
                    print(f"  → Tamanho do conteúdo: {len(detalhes.get('conteudo', ''))} bytes")

                # Executar ação
                status, result = self.executor.execute(action)
                print(f"  → Status: {status}")
                print(f"  → Resultado: {result}")

                # Registrar no estado
                self.state_mgr.append_action(
                    self.iteration,
                    action.get('acao', 'desconhecido'),
                    result,
                    status
                )

                # Atualizar métricas
                if status == "OK":
                    self.metrics["arquivos_criados"] += 1
                elif status == "ERRO":
                    self.metrics["erros"] += 1
                elif status == "FIM":
                    log_message("Conclusão detectada. Encerrando loop.", "INFO")
                    break

                time.sleep(0.5)  # Pequena pausa entre iterações

            except json.JSONDecodeError as e:
                log_message(f"Erro ao decodificar JSON: {e}", "ERROR")
                self.metrics["erros"] += 1

        # Finalizar
        self.metrics["tempo_total"] = time.time() - start_time
        self.print_summary()
        
        # Exibir arquivos criados
        print("📁 Arquivos criados:")
        for arquivo in sorted(OUTPUT_DIR.glob("**/*")):
            if arquivo.is_file():
                tamanho = arquivo.stat().st_size
                print(f"   ✓ {arquivo.relative_to(WORKSPACE)} ({tamanho} bytes)")

# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    agente = MiniAgente()
    agente.run()
    print("\n✅ Mini Agente finalizou com sucesso!")
    print(f"📂 Saída em: {OUTPUT_DIR}")
