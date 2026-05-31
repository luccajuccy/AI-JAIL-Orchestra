# Progresso do Projeto
Gerado em: 2026-03-05T17:53:43.596378

## Objetivo
# AI Jail - Projeto Principal

## 📋 Informações Essenciais do Projeto

### Identificação
- **Nome do Projeto**: AI Jail
- **Data de Criação**: 5 de março de 2026
- **Versão Atual**: 1.0.0
- **Linguagem Única do Backend**: Python (3.13+)

### Princípios Fundamentais
1. **Isolamento**: Todo código executa em container Docker isolado
2. **Segurança**: Sem acesso a arquivos pessoais ou externos ao container
3. **Python Only**: 100% backend em Python
4. **Modularidade**: Código organizado e reutilizável

---

## 🐍 Stack Técnico

### Linguagens
- **Backend**: Python 3.13+
- **Frontend** (se aplicável): N/A (foco em backend)
- **Infrastructure**: Docker + Docker Compose

### Dependências Base
- Python 3.13-slim (imagem Docker)
- pip (gerenciador de pacotes)

---

## 📁 Estrutura do Projeto

```
/home/morpho/Documentos/Hypercoding/
├── venv/                          # Virtual Environment (local)
├── Dockerfile                      # Configuração Docker
├── docker-compose.yml              # Orquestração de containers
├── .dockerignore                   # Arquivos ignorados no build
├── requirements.txt                # Dependências Python
├── agente.py                       # Agente principal
├── create_and_format.py            # Utilitários
├── app-data/                       # Dados isolados (entrada)
├── app-output/                     # Saída isolada
├── PROJECT_REFERENCE.md            # ESTE ARQUIVO (Referência Central)
└── DOCKER_SETUP.md                 # Guia de setup
```

---

## 🚀 Execução do Projeto

### Modo Desenvolvimento (Local)
```bash
# Ativar venv
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Executar agente
python agente.py
```

### Modo Produção (Docker - AI Jail)
```bash
# Build da imagem
docker compose build

# Iniciar container
docker compose up -d

# Ver logs
docker compose logs -f ai-jail

# Parar container
docker compose down
```

---

## 🔒 Segurança - AI Jail Configuration

### Isolamento de Filesistema
- ✅ Container tem filesystem **read-only**
- ✅ Acesso apenas a: `/app-data/` e `/app-output/`
- ✅ Sem acesso a arquivos pessoais
- ✅ Sem acesso a sistema de arquivos externo

### Isolamento de Rede
- ✅ Network bridge isolada
- ✅ Sem acesso direto à rede do host (por padrão)

### Limites de Recursos
- ✅ CPU: Máximo 2 cores
- ✅ Memória: Máximo 1GB
- ✅ Swap: Limitado

### Capacidades do Sistema
- ✅ Dropadas: `ALL`
- ✅ Habilitadas: Apenas `NET_BIND_SERVICE`

---

## 📝 Padrões de Desenvolvimento

### Convensões Python
- **Encoding**: UTF-8
- **Style Guide**: PEP 8
- **Linting**: Pylint (quando aplicável)
- **Type Hints**: Fortemente recomendado

### Estrutura de Código
```python
#!/usr/bin/env python3
"""
Descrição do módulo.
"""

def main():
    """Função principal do módulo."""
    pass

if __name__ == "__main__":
    main()
```

### Organização de Arquivos
- Código reutilizável → módulos separados
- Utilidades → `create_and_format.py`
- Entrada/Saída → diretórios `app-data/` e `app-output/`

---

## 📦 Dependências (requirements.txt)

```
# Base - Adicione conforme necessidade
# claude-sdk==X.X.X (quando integrar Claude)
# requests>=2.31.0
# python-dotenv>=1.0.0
```

**Nota**: Atualize `requirements.txt` sempre que adicionar novas dependências.

---

## 🎯 Objetivos do Projeto

1. ✅ Criar ambiente isolado seguro para IA (AI Jail)
2. ⏳ Integrar Claude como agente principal
3. ⏳ Implementar funcionalidades específicas do projeto
4. ⏳ Manter código 100% Python

---

## 🛠️ Responsabilidades do Agente (GitHub Copilot)

Como agente responsável pelo desenvolvimento:

- ✅ Criar e manter código Python do projeto
- ✅ Gerenciar estrutura de arquivos
- ✅ Atualizar `requirements.txt` com novas dependências
- ✅ Seguir padrões PEP 8 e boas práticas
- ✅ Manter este arquivo atualizado com mudanças estruturais
- ✅ Consultar este arquivo como **referência obrigatória**

---

## 📊 Estado Atual do Projeto

| Aspecto | Status | Notas |
|---------|--------|-------|
| Venv | ✅ Criado | Python 3.13.9 |
| Docker Setup | ✅ Configurado | Pronto para build |
| Segurança | ✅ Implementada | AI Jail ativo |
| Estrutura Base | ✅ Pronta | Pronto para desenvolvimento |
| Claude Integração | ⏳ Pendente | Próxima fase |
| Funcionalidades | ⏳ A definir | Aguardando requisitos |

---

## 📞 Notas Importantes

- **Este é um documento vivo**: Atualize sempre que há mudanças estruturais
- **Referência Obrigatória**: Sempre consulte antes de fazer alterações maiores
- **Python Only**: Não use outras linguagens no backend
- **Isolamento**: Respeite os limites do container Docker
- **Segurança em Primeiro**: Não exponha a máquina host ao container

---

**Última Atualização**: 5 de março de 2026  
**Responsável**: GitHub Copilot (Agente do AI Jail)


## Histórico de Ações
| Iteração | Timestamp | Ação | Resultado | Erros |
|----------|-----------|------|-----------|-------|




| 1 | 2026-05-07 22:40:57 | criar_fastapi | Ação desconhecida: criar_fastapi | Ação desconhecida: criar_fastapi |
| 6 | 2026-05-08 00:48:44 | criar_fastapi | Ação desconhecida: criar_fastapi | Ação desconhecida: criar_fastapi |
| 11 | 2026-05-08 01:34:18 | criar_fastapi | Ação desconhecida: criar_fastapi | Ação desconhecida: criar_fastapi |
| 45 | 2026-05-08 05:13:34 | criar_fastapi | Ação desconhecida: criar_fastapi | Ação desconhecida: criar_fastapi |