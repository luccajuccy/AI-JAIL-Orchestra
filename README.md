# AI-JAIL-Orchestra

O **AI-JAIL-Orchestra** é um protótipo local para a coordenação de agentes de Inteligência Artificial especializados. Ele gerencia o fluxo de trabalho completo de um projeto, garantindo a segurança através do isolamento e simulação, além de aplicar ciclos contínuos de qualidade.

Este projeto é desenvolvido com **Flask (Async)**, fornecendo uma base robusta para processamento em background (utilizando `asyncio`) e manipulação simultânea de rotas assíncronas.

## 🚀 Como Funciona

A orquestração segue um fluxo de trabalho (workflow) seguro, dividindo grandes projetos em tarefas menores que são executadas por agentes específicos.

1. **Submissão via Markdown**: Um projeto é submetido em formato Markdown através da interface web.
2. **Decomposição Automática de Tarefas**: O orquestrador analisa o Markdown, separando-o em tarefas menores baseadas em cabeçalhos (headings) e listas pontuadas (bullets).
3. **Atribuição de Especialistas**: As tarefas são distribuídas automaticamente para agentes especializados. Os agentes são pré-configurados com modelos específicos, níveis de permissão, comandos autorizados (ex: `pytest`, `npm test`) e uma base de conhecimento.
4. **Ciclo de Qualidade (Ralph Loop)**:
    Cada tarefa roda em uma sandbox isolada e passa por etapas rigorosas:
    *   **Implement (Implementação)**: Geração de artefatos no ambiente efêmero.
    *   **Test (Testes)**: Execução de verificações unitárias e correção de falhas locais.
    *   **Review (Revisão)**: Validação das saídas da tarefa em relação às habilidades exigidas do especialista.
    *   **Security (Segurança)**: Checagem minuciosa dos comandos na lista de permitidos (allowlist) e validação dos limites do sandbox.
    *   **Integrate (Integração)**: Artefato aprovado é promovido e integrado ao repositório ou projeto final.
5. **Relatórios Finais**: Ao término de todas as tarefas de uma *run*, o orquestrador gera um relatório final contendo detalhes sobre a conclusão das tarefas, artefatos criados e status de segurança do projeto.

> **Nota**: Neste protótipo, a sandbox (ambiente isolado de execução) é intencionalmente *simulada*. A camada de serviços foi arquitetada para que, no futuro, seja substituída facilmente por um runner real (como Docker ou VMs efêmeras) sem necessidade de alterar as interfaces ou a comunicação com a UI.

## 🛠️ Tecnologias e Funcionalidades

*   **Backend Assíncrono**: Rotas Flask e *background jobs* executados via `asyncio`.
*   **Armazenamento de Estado**: Os dados (estado das *runs*, tarefas, métricas e eventos) são salvos de forma persistente em disco num arquivo JSON em `data/orchestra_state.json`.
*   **Registro de Agentes (Agent Registry)**: Plataforma para registrar agentes onde são definidos seu papel (role), limites e permissões, além de um conjunto específico de *skills* (conhecimento MoE - Mixture of Experts).
*   **Interface (UI)**: Múltiplas telas desenvolvidas com templates Jinja (Dashboard, Agents, Loop, Sandbox/Logs e Reports) para visibilidade completa por parte dos operadores.
*   **Segurança (Sandbox)**: Simulação de ambientes descartáveis e registros de tentativas de escape.

## ⚙️ Como Rodar o Projeto

### Pré-requisitos
O código base já é compatível com bibliotecas padrão, porém são necessários:
- Python 3.6 ou superior
- Flask 2.0.3 (com suporte a `async`)
- `asgiref`

### Instalação e Execução

1. Abra o terminal e navegue até a pasta do projeto:
```powershell
cd K:\Phyra\MyProjects\Orchestra
```

2. (Opcional, mas recomendado) Instale as dependências. Se estiver num ambiente novo:
```powershell
pip install -e .[dev]
```

3. Inicie a aplicação:
```powershell
python app.py
```

4. Acesse a aplicação no seu navegador:
[http://127.0.0.1:5000](http://127.0.0.1:5000)

## 🗂 Estrutura do Código Principal

*   `app.py`: Ponto de entrada que inicializa a aplicação utilizando a API Assíncrona do Flask.
*   `pyproject.toml`: Configuração e dependências do projeto.
*   `orchestra/models.py`: Modelos de estrutura de dados (Agent, Task, ProjectRun).
*   `orchestra/services.py`: O coração do sistema. Contém `OrchestraService`, responsável por gerenciar as *jobs* em background, o ciclo do simulador de agentes (*Ralph Loop*), decomposição do texto em Markdown, geração dos relatórios de projetos e a injeção inicial (*seed*) de agentes.
*   `orchestra/routes.py`: Endpoints e controladoras. Tanto para retornar o HTML da UI, quanto endpoints via API (JSON) consumíveis no frontend de forma limpa.
*   `orchestra/storage.py`: Serviço encarregado de lidar com o estado no arquivo json (`data/orchestra_state.json`), serializando e deserializando os dados assincronamente.
