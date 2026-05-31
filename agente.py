#!/usr/bin/env python3
"""
Agente Autônomo para Desenvolvimento de Projetos (Ralph Loop)
Utiliza DeepSeek-Coder via Ollama para gerar, testar e corrigir código automaticamente.
Executa dentro de um contêiner Docker (AI Jail) com acesso ao diretório do projeto.
"""

import os
import sys
import time
import json
import re
import subprocess
import traceback
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any

import requests

# =============================================================================
# CONFIGURAÇÕES
# =============================================================================

# Arquivos de estado
STATE_FILE = "PROGRESS.md"
REFERENCE_FILE = "PROJECT_REFERENCE.md"
REPORTS_DIR = "reports"
LOGS_DIR = "logs"

# Configurações do Ollama
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "deepseek-coder:latest")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "600"))

# Configurações do loop
ITERATIONS_BEFORE_REPORT = int(os.getenv("ITERATIONS_BEFORE_REPORT", "5"))
MAX_ITERATIONS = int(os.getenv("MAX_ITERATIONS", "100"))
PAUSE_ON_REPORT = os.getenv("PAUSE_ON_REPORT", "false").lower() == "true"
SLEEP_BETWEEN_ACTIONS = float(os.getenv("SLEEP_BETWEEN_ACTIONS", "2.0"))

# Diretório de trabalho (dentro do contêiner)
WORKSPACE = Path.cwd()

# Tokens de conclusão
COMPLETION_TOKEN = "<promise>COMPLETE</promise>"

DEBUG_MODE = os.getenv("DEBUG", "false").lower() == "true"

# =============================================================================
# UTILITÁRIOS
# =============================================================================

def setup_dirs():
    """Cria diretórios necessários se não existirem."""
    (WORKSPACE / REPORTS_DIR).mkdir(exist_ok=True)
    (WORKSPACE / LOGS_DIR).mkdir(exist_ok=True)

def log_message(msg: str, level: str = "INFO", console: bool = True):
    """Registra mensagem em arquivo de log e imprime no console."""
    timestamp = datetime.now().isoformat()
    log_entry = f"[{timestamp}] [{level}] {msg}"
    if console:
        print(log_entry)
    log_file = WORKSPACE / LOGS_DIR / f"agent_{datetime.now().strftime('%Y%m%d')}.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(log_entry + "\n")

def ansi(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m"

def emoji_for_action(action: str) -> str:
    return {
        "criar_arquivo": "📝",
        "editar_arquivo": "✏️",
        "executar_comando": "⚡",
        "verificar_arquivo": "🔎",
        "concluido": "✅",
    }.get(action, "ℹ️")

def emoji_for_status(status: str) -> str:
    return {
        "OK": "✅",
        "FIM": "🏁",
        "ERRO": "❌",
        "WARNING": "⚠️",
        "INFO": "ℹ️",
    }.get(status, "ℹ️")

def debug_print(msg: str):
    if DEBUG_MODE:
        debug_line = ansi(f"[DEBUG] {msg}", "36")
        print(debug_line)
        log_message(f"[DEBUG] {msg}", level="DEBUG")

def visual_log(iteration: int, total: int, action_type: str, status: str, summary: str, error: str = ""):
    bar = ansi(f"[{iteration}/{total}]", "94")
    action_icon = emoji_for_action(action_type)
    status_icon = emoji_for_status(status)
    status_color = "32" if status == "OK" else "33" if status == "WARNING" else "31" if status == "ERRO" else "36"
    message = f"{bar} {action_icon} {ansi(action_type, status_color)} {status_icon} {summary}"
    if error:
        error_snippet = ansi(error.replace('\n', ' ')[:200], "31")
        message += f" | {error_snippet}"
    print(message)
    log_message(message, console=False)

def read_file(path: Path) -> str:
    """Lê conteúdo de um arquivo, retorna string vazia se não existir."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""
    except Exception as e:
        log_message(f"Erro ao ler {path}: {e}", "ERROR")
        return ""

def write_file(path: Path, content: str):
    """Escreve conteúdo em um arquivo, criando diretórios se necessário."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    log_message(f"Arquivo escrito: {path}")

def run_command(cmd: str, cwd: Path = WORKSPACE, timeout: int = 30) -> Tuple[int, str, str]:
    """
    Executa um comando no shell.
    Retorna (código de saída, stdout, stderr).
    """
    log_message(f"Executando comando: {cmd}")
    try:
        proc = subprocess.run(
            cmd,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired:
        return -1, "", f"Comando excedeu o tempo limite de {timeout}s"
    except Exception as e:
        return -1, "", str(e)

# =============================================================================
# COMUNICAÇÃO COM OLLAMA
# =============================================================================

class OllamaClient:
    """Cliente para comunicação com a API do Ollama."""

    def __init__(self, base_url: str, model: str, timeout: int):
        self.base_url = base_url
        self.model = model
        self.timeout = timeout
        self.session = requests.Session()
        self.metrics = {
            "total_calls": 0,
            "total_tokens": 0,
            "total_time": 0.0
        }

    def check_availability(self) -> bool:
        """Verifica se o servidor Ollama está disponível."""
        try:
            # Tentar uma requisição simples para verificar conectividade
            resp = self.session.get(self.base_url.replace("/api/generate", "/api/tags"), timeout=10)
            return resp.status_code == 200
        except Exception:
            return False

    def generate(self, prompt: str, system: str = None, temperature: float = 0.2,
                 max_tokens: int = 1024) -> Optional[str]:
        """
        Envia prompt para o modelo e retorna a resposta.
        Inclui medição de tempo e estatísticas.
        Com retry em caso de falha.
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        if system:
            payload["system"] = system

        for attempt in range(3):  # Retry up to 3 times
            start_time = time.time()
            try:
                debug_print(f"Ollama payload: {json.dumps(payload, ensure_ascii=False)}")
                log_message(f"[OLLAMA CALL] Enviando prompt para {self.model} (tentativa {attempt+1}/3)...", "INFO")
                resp = self.session.post(
                    self.base_url,
                    json=payload,
                    timeout=self.timeout
                )
                resp.raise_for_status()
                data = resp.json()
                debug_print(f"Ollama raw response: {json.dumps(data, ensure_ascii=False)[:1000]}")
                elapsed = time.time() - start_time

                # Extrair informações (depende da versão do Ollama)
                response_text = data.get("response", "")
                tokens = data.get("eval_count", 0)

                self.metrics["total_calls"] += 1
                self.metrics["total_tokens"] += tokens
                self.metrics["total_time"] += elapsed

                log_message(f"[OLLAMA RESPONSE] {tokens} tokens em {elapsed:.2f}s (chamada #{self.metrics['total_calls']})", "INFO")
                return response_text

            except Exception as e:
                log_message(f"Erro na chamada Ollama (tentativa {attempt+1}/3): {e}", "ERROR")
                if attempt < 2:
                    time.sleep(5)  # Wait 5 seconds before retry
                else:
                    return None

    def get_metrics(self) -> Dict:
        """Retorna métricas acumuladas."""
        return self.metrics

# =============================================================================
# GERENCIAMENTO DE ESTADO (PROGRESS.MD)
# =============================================================================

class StateManager:
    """Gerencia o arquivo PROGRESS.md."""

    def __init__(self, state_path: Path, reference_path: Path):
        self.state_path = state_path
        self.reference_path = reference_path
        self.ensure_initial_state()

    def ensure_initial_state(self):
        """Cria o arquivo de estado inicial se não existir."""
        if not self.state_path.exists():
            reference = read_file(self.reference_path)
            if not reference:
                reference = "# Projeto não especificado. Defina o objetivo em PROJECT_REFERENCE.md"
            header = f"""# Progresso do Projeto
Gerado em: {datetime.now().isoformat()}

## Objetivo
{reference}

## Histórico de Ações
| Iteração | Timestamp | Ação | Resultado | Erros |
|----------|-----------|------|-----------|-------|
"""
            write_file(self.state_path, header)
            log_message("Arquivo de estado inicial criado.")

    def read(self) -> str:
        """Retorna o conteúdo atual do estado."""
        return read_file(self.state_path)

    def append_action(self, iteration: int, action: str, result: str, errors: str = ""):
        """Adiciona uma linha ao histórico de ações."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # Escape de pipes no conteúdo para não quebrar a tabela
        action_escaped = action.replace("|", "\\|")[:50] + "..." if len(action) > 50 else action
        result_escaped = result.replace("|", "\\|")[:50] + "..." if len(result) > 50 else result
        errors_escaped = errors.replace("|", "\\|")[:50] + "..." if len(errors) > 50 else errors
        line = f"\n| {iteration} | {timestamp} | {action_escaped} | {result_escaped} | {errors_escaped} |"
        with open(self.state_path, "a", encoding="utf-8") as f:
            f.write(line)

    def add_completion_token(self):
        """Insere o token de conclusão no arquivo de estado."""
        content = self.read()
        if COMPLETION_TOKEN not in content:
            with open(self.state_path, "a", encoding="utf-8") as f:
                f.write(f"\n\n{COMPLETION_TOKEN}\n")

    def check_completion(self) -> bool:
        """Verifica se o token de conclusão está presente no estado."""
        content = self.read()
        return COMPLETION_TOKEN in content

    def add_note(self, note: str):
        """Adiciona uma nota/anotação ao final do arquivo (para orientações humanas)."""
        with open(self.state_path, "a", encoding="utf-8") as f:
            f.write(f"\n\n### Nota ({datetime.now().isoformat()})\n{note}\n")

# =============================================================================
# DECISÃO DE AÇÃO (PROMPT ENGINEERING)
# =============================================================================

class ActionDecider:
    """Responsável por formular prompts e interpretar respostas do modelo."""

    def __init__(self, ollama: OllamaClient):
        self.ollama = ollama

    def decide_next_action(self, state: str, reference: str) -> Optional[Dict]:
        """
        Consulta o modelo para decidir a próxima ação.
        Retorna um dicionário com tipo e parâmetros, ou None se falhar.
        """
        system_prompt = """Você é um engenheiro de software autônomo. 
Seu trabalho é analisar o estado atual de um projeto e decidir a próxima ação para avançar em direção à conclusão.
As ações possíveis são:
- criar_arquivo: criar um novo arquivo com conteúdo.
- editar_arquivo: modificar um arquivo existente (substituir ou adicionar).
- executar_comando: rodar um comando no terminal.
- verificar_arquivo: checar se um arquivo existe e contém determinado texto.
- concluido: se a tarefa estiver finalizada (quando o token <promise>COMPLETE</promise> estiver presente).

Você deve responder EXATAMENTE no formato JSON:
{"acao": "tipo", "detalhes": {"param1": "valor1", "param2": "valor2"}}

Exemplos:
{"acao": "criar_arquivo", "detalhes": {"caminho": "src/main.py", "conteudo": "print('hello')"}}
{"acao": "executar_comando", "detalhes": {"comando": "python src/main.py"}}
{"acao": "verificar_arquivo", "detalhes": {"caminho": "requirements.txt", "deve_conter": "flask"}}
{"acao": "concluido", "detalhes": {}}
"""

        # Truncar para evitar prompts muito longos
        max_length = 2000
        truncated_state = state[-max_length:] if len(state) > max_length else state
        truncated_reference = reference[-max_length:] if len(reference) > max_length else reference

        user_prompt = f"""Estado atual do projeto (resumido):
{truncated_state}

Objetivo do projeto (resumido):
{truncated_reference}

Com base nisso, qual a próxima ação? Responda apenas com o JSON."""
        resposta = self.ollama.generate(user_prompt, system=system_prompt, temperature=0.1, max_tokens=300)
        if not resposta:
            return None

        # Tentar extrair JSON da resposta (pode vir com markdown ou texto extra)
        json_match = re.search(r'\{.*\}', resposta, re.DOTALL)
        if not json_match:
            log_message(f"Não foi possível extrair JSON da resposta: {resposta}", "ERROR")
            debug_print(f"Resposta completa do modelo: {resposta}")
            return None

        try:
            dados = json.loads(json_match.group())
            debug_print(f"JSON extraído do modelo: {json.dumps(dados, ensure_ascii=False)}")
            # Validar estrutura mínima
            if "acao" not in dados:
                return None
            if "detalhes" not in dados:
                dados["detalhes"] = {}
            return dados
        except json.JSONDecodeError as e:
            log_message(f"Erro ao decodificar JSON: {e}", "ERROR")
            return None

    def evaluate_result(self, action: Dict, result: str, errors: str) -> Optional[str]:
        """
        Pede ao modelo para avaliar o resultado de uma ação e sugerir correções se necessário.
        Retorna None se está tudo bem, ou uma sugestão de correção (ex.: novo conteúdo de arquivo).
        """
        # Se a ação foi executar_comando e houve erro, pedir análise
        if action.get("acao") == "executar_comando" and errors:
            prompt = f"""O comando "{action['detalhes'].get('comando')}" foi executado e resultou em erro:
{errors}

Analise o erro e sugira uma correção. Se for erro de sintaxe em um arquivo, indique o arquivo e a correção.
Se for necessário instalar dependências, indique o comando.
Responda de forma concisa, em português."""
            return self.ollama.generate(prompt, temperature=0.3, max_tokens=500)
        return None

# =============================================================================
# EXECUÇÃO DE AÇÕES
# =============================================================================

class ActionExecutor:
    """Executa as ações decididas no ambiente."""

    @staticmethod
    def criar_arquivo(detalhes: Dict) -> Tuple[str, str]:
        caminho = detalhes.get("caminho", "")
        conteudo = detalhes.get("conteudo", "")
        if not caminho:
            return "ERRO", "Caminho não especificado"
        full_path = WORKSPACE / caminho
        write_file(full_path, conteudo)
        return "OK", f"Arquivo {caminho} criado/editado."

    @staticmethod
    def editar_arquivo(detalhes: Dict) -> Tuple[str, str]:
        # Similar a criar_arquivo, mas pode ter semântica diferente
        caminho = detalhes.get("caminho", "")
        conteudo = detalhes.get("conteudo", "")
        if not caminho:
            return "ERRO", "Caminho não especificado"
        full_path = WORKSPACE / caminho
        write_file(full_path, conteudo)
        return "OK", f"Arquivo {caminho} atualizado."

    @staticmethod
    def executar_comando(detalhes: Dict) -> Tuple[str, str]:
        comando = detalhes.get("comando", "")
        if not comando:
            return "ERRO", "Comando não especificado"
        code, stdout, stderr = run_command(comando)
        if code == 0:
            return "OK", stdout.strip() if stdout else "Comando executado com sucesso (sem saída)."
        else:
            erro = stderr.strip() if stderr else f"Código de saída {code}"
            return "ERRO", erro

    @staticmethod
    def verificar_arquivo(detalhes: Dict) -> Tuple[str, str]:
        caminho = detalhes.get("caminho", "")
        deve_conter = detalhes.get("deve_conter", "")
        if not caminho:
            return "ERRO", "Caminho não especificado"
        full_path = WORKSPACE / caminho
        if not full_path.exists():
            return "ERRO", f"Arquivo {caminho} não encontrado."
        conteudo = read_file(full_path)
        if deve_conter and deve_conter not in conteudo:
            return "ERRO", f"Arquivo {caminho} não contém o texto esperado."
        return "OK", f"Arquivo {caminho} verificado."

    @classmethod
    def execute(cls, action: Dict) -> Tuple[str, str]:
        """Executa a ação baseada no tipo."""
        acao = action.get("acao")
        detalhes = action.get("detalhes", {})
        if acao == "criar_arquivo":
            return cls.criar_arquivo(detalhes)
        elif acao == "editar_arquivo":
            return cls.editar_arquivo(detalhes)
        elif acao == "executar_comando":
            return cls.executar_comando(detalhes)
        elif acao == "verificar_arquivo":
            return cls.verificar_arquivo(detalhes)
        elif acao == "concluido":
            return "FIM", "Ação de conclusão."
        else:
            return "ERRO", f"Ação desconhecida: {acao}"

# =============================================================================
# GERADOR DE RELATÓRIOS
# =============================================================================

class ReportGenerator:
    """Gera relatórios periódicos com análise do modelo."""

    def __init__(self, ollama: OllamaClient):
        self.ollama = ollama

    def generate(self, iteration: int, state: str, reference: str) -> Path:
        """Gera um relatório e salva em reports/REPORT_XXX.md."""
        prompt = f"""Com base no estado atual do projeto e no histórico de ações, gere um relatório conciso para um supervisor humano.

## Estado Atual (PROGRESS.md):
{state}

## Objetivo do Projeto (PROJECT_REFERENCE.md):
{reference}

Por favor, forneça:
1. O que já foi realizado até agora?
2. Quais são os próximos passos planejados?
3. Há algum problema ou bloqueio identificado?
4. Sugestões para o supervisor (caso necessário).

Seja claro e direto, em português."""
        resumo = self.ollama.generate(prompt, temperature=0.3, max_tokens=800)
        if not resumo:
            resumo = "Falha ao gerar resumo automaticamente."

        # Imprimir resumo direto no terminal para feedback rápido
        print(ansi("\n--- Resumo do relatório ---", "96"))
        for line in resumo.strip().splitlines()[:8]:
            print(line)
        print(ansi("--- Fim do resumo ---\n", "96"))

        relatorio = f"""# Relatório de Progresso - Iteração {iteration}
Gerado em: {datetime.now().isoformat()}

## Resumo do Agente Local
{resumo}

## Métricas do Ollama
- Total de chamadas: {self.ollama.metrics['total_calls']}
- Total de tokens gerados: {self.ollama.metrics['total_tokens']}
- Tempo total gasto em inferência: {self.ollama.metrics['total_time']:.2f}s
- Tempo médio por chamada: {self.ollama.metrics['total_time']/max(1, self.ollama.metrics['total_calls']):.2f}s

## Histórico das Últimas Ações
(Consulte o arquivo PROGRESS.md para detalhes completos)

---
*Este relatório foi gerado automaticamente pelo agente local. Você pode agora consultar o supervisor humano (Claude) para obter orientações.*
"""
        nome_arquivo = WORKSPACE / REPORTS_DIR / f"REPORT_{iteration:03d}.md"
        write_file(nome_arquivo, relatorio)
        log_message(f"Relatório gerado: {nome_arquivo}")
        return nome_arquivo

# =============================================================================
# LOOP PRINCIPAL (RALPH LOOP)
# =============================================================================

class RalphLoop:
    """Implementa o loop principal do agente."""

    def __init__(self):
        self.ollama = OllamaClient(OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT)
        if not self.ollama.check_availability():
            log_message("ERRO: Servidor Ollama não está disponível em " + OLLAMA_URL, "ERROR")
            log_message("Soluções:", "ERROR")
            log_message("1. Instale Ollama: curl -fsSL https://ollama.ai/install.sh | sh", "ERROR")
            log_message("2. Inicie o servidor: ollama serve", "ERROR")
            log_message("3. Baixe o modelo: ollama pull " + OLLAMA_MODEL, "ERROR")
            raise RuntimeError("Ollama não disponível")
        self.state_mgr = StateManager(WORKSPACE / STATE_FILE, WORKSPACE / REFERENCE_FILE)
        self.decider = ActionDecider(self.ollama)
        self.executor = ActionExecutor()
        self.reporter = ReportGenerator(self.ollama)
        self.iteration = 0
        self.start_time = time.time()
        self.metrics = {
            "iterations": 0,
            "actions_succeeded": 0,
            "actions_failed": 0,
            "corrections_applied": 0
        }

    def estimate_completion_time(self) -> str:
        """Estima tempo restante baseado em métricas."""
        if self.iteration == 0:
            return "desconhecido"
        elapsed = time.time() - self.start_time
        avg_time_per_iter = elapsed / self.iteration
        remaining = (MAX_ITERATIONS - self.iteration) * avg_time_per_iter
        # Formatar
        hours = int(remaining // 3600)
        minutes = int((remaining % 3600) // 60)
        seconds = int(remaining % 60)
        if hours > 0:
            return f"{hours}h {minutes}m"
        elif minutes > 0:
            return f"{minutes}m {seconds}s"
        else:
            return f"{seconds}s"

    def print_status(self):
        """Exibe status atual e estimativas."""
        elapsed = time.time() - self.start_time
        print("\n" + "="*60)
        print(f"ITERAÇÃO: {self.iteration}/{MAX_ITERATIONS}")
        print(f"TEMPO DECORRIDO: {elapsed:.1f}s")
        print(f"TEMPO ESTIMADO RESTANTE: {self.estimate_completion_time()}")
        print(f"AÇÕES BEM-SUCEDIDAS: {self.metrics['actions_succeeded']}")
        print(f"AÇÕES COM ERRO: {self.metrics['actions_failed']}")
        print(f"CORREÇÕES APLICADAS: {self.metrics['corrections_applied']}")
        print("="*60)

    def run(self):
        log_message("[START FROM USER] Iniciando Ralph Loop...")
        setup_dirs()

        while self.iteration < MAX_ITERATIONS:
            self.iteration += 1
            self.print_status()

            # Ler estado atual
            state = self.state_mgr.read()
            reference = read_file(WORKSPACE / REFERENCE_FILE)

            if not reference.strip():
                visual_log(self.iteration, MAX_ITERATIONS, "verificar_referencia", "ERRO",
                           "PROJECT_REFERENCE.md está ausente ou vazio. Defina o objetivo do projeto.",
                           error="O agente precisa do objetivo para continuar.")
                raise RuntimeError("PROJECT_REFERENCE.md ausente ou vazio")

            # Verificar conclusão
            if self.state_mgr.check_completion():
                log_message("Token de conclusão encontrado. Encerrando loop.")
                break

            # Decidir próxima ação
            action = self.decider.decide_next_action(state, reference)
            if not action:
                log_message("Falha ao decidir ação. Aguardando e tentando novamente...", "WARNING")
                time.sleep(SLEEP_BETWEEN_ACTIONS)
                continue

            visual_log(self.iteration, MAX_ITERATIONS, action.get("acao", "desconhecido"), "INFO",
                       f"Ação decidida: {json.dumps(action, ensure_ascii=False)}")

            if DEBUG_MODE:
                debug_print(f"Ação completa decidida: {json.dumps(action, ensure_ascii=False)}")

            # Se ação for concluído, sair
            if action.get("acao") == "concluido":
                log_message("Ação de conclusão recebida.")
                self.state_mgr.append_action(self.iteration, "concluido", "Projeto finalizado", "")
                self.state_mgr.add_completion_token()
                break

            # Executar ação
            status, result = self.executor.execute(action)
            errors = "" if status == "OK" else result

            # Registrar no estado
            self.state_mgr.append_action(self.iteration, action.get("acao", ""), result, errors)

            visual_log(self.iteration, MAX_ITERATIONS, action.get("acao", ""), status,
                       result if status == "OK" else "Falha na execução.", error=errors)

            # Atualizar métricas
            if status == "OK":
                self.metrics["actions_succeeded"] += 1
            else:
                self.metrics["actions_failed"] += 1

            # Se houve erro, pedir avaliação e possível correção
            if errors:
                log_message(f"Erro na execução: {errors[:200]}...")
                correcao = self.decider.evaluate_result(action, result, errors)
                if correcao:
                    log_message(f"Sugestão de correção do modelo: {correcao[:200]}...")
                    # Podemos registrar a sugestão no estado para futura referência
                    self.state_mgr.add_note(f"Sugestão de correção (iteração {self.iteration}): {correcao}")
                    self.metrics["corrections_applied"] += 1
                    # Aqui poderíamos tentar aplicar a correção imediatamente, mas por segurança apenas registramos

            # Gerar relatório periódico
            if self.iteration % ITERATIONS_BEFORE_REPORT == 0:
                relatorio_path = self.reporter.generate(self.iteration, state, reference)
                if PAUSE_ON_REPORT:
                    input(f"Relatório gerado em {relatorio_path}. Pressione Enter para continuar...")

            time.sleep(SLEEP_BETWEEN_ACTIONS)

        # Fim do loop
        elapsed_total = time.time() - self.start_time
        log_message(f"Loop encerrado após {self.iteration} iterações em {elapsed_total:.1f}s.")
        # Gerar relatório final
        final_state = self.state_mgr.read()
        final_ref = read_file(WORKSPACE / REFERENCE_FILE)
        self.reporter.generate(self.iteration, final_state, final_ref)

# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    log_message("[START FROM USER] Agente iniciado pelo usuário", "INFO")
    try:
        agent = RalphLoop()
        agent.run()
    except KeyboardInterrupt:
        log_message("Interrompido pelo usuário.", "WARNING")
        sys.exit(0)
    except Exception as e:
        log_message(f"Erro fatal: {traceback.format_exc()}", "ERROR")
        sys.exit(1)