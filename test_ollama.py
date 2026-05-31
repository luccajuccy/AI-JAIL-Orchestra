#!/usr/bin/env python3
import requests
import json
import time

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "deepseek-coder:latest"

def test_ollama():
    system_prompt = """Você é um engenheiro de software autônomo.
Seu trabalho é analisar o estado atual de um projeto e decidir a próxima ação.
As ações possíveis são:
- criar_arquivo: criar um novo arquivo.
- editar_arquivo: modificar um arquivo.
- executar_comando: rodar um comando.
- verificar_arquivo: checar um arquivo.
- concluido: se finalizado.

Responda EXATAMENTE no formato JSON:
{"acao": "tipo", "detalhes": {"param1": "valor1"}}

Exemplo:
{"acao": "criar_arquivo", "detalhes": {"caminho": "hello.py", "conteudo": "print('hello')"}}
"""

    user_prompt = """Estado atual: Projeto AI Jail em Python.

Objetivo: Criar aplicação FastAPI para controlar agente.

Próxima ação? Responda JSON."""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": user_prompt,
        "system": system_prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_predict": 300
        }
    }

    print("Enviando prompt para Ollama...")
    start = time.time()
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=600)
        end = time.time()
        print(f"Resposta recebida em {end - start:.2f} segundos")
        if resp.status_code == 200:
            data = resp.json()
            print("Resposta:", data.get('response', 'Nenhuma resposta'))
        else:
            print(f"Erro HTTP: {resp.status_code}")
    except Exception as e:
        print(f"Erro: {e}")

if __name__ == "__main__":
    test_ollama()