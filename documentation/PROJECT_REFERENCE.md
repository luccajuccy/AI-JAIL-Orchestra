# Aprimoramento do Agente Ralph Loop com FastAPI e Relatórios de Progresso

Este projeto consiste em evoluir o atual agente de desenvolvimento autônomo (Ralph Loop) em três frentes principais:

1. **Criar uma aplicação FastAPI** que sirva como camada de controle e monitoramento do agente, expondo endpoints para:
   - Iniciar/pausar/retomar o loop principal.
   - Consultar o status atual (iteração, métricas, última ação).
   - Obter o relatório de progresso mais recente.
   - Submeter um novo objetivo (sobrescrevendo `PROJECT_REFERENCE.md`).
   - Visualizar os logs em tempo real (via Server-Sent Events ou WebSocket).

2. **Melhorar a eficiência interna** do loop:
   - Reduzir o número de chamadas desnecessárias ao Ollama (por exemplo, não pedir nova decisão se a sugestão de correção já indica o comando exato).
   - Usar cache de contexto para evitar reenvio completo do histórico em cada prompt.
   - Ajustar dinamicamente o `max_tokens` conforme a complexidade da ação.
   - Executar verificações de arquivo de forma assíncrona quando possível.

3. **Gerar a cada ciclo (iteração) um parágrafo de resumo** em um arquivo Markdown separado (`reports/ciclo_XXXX.md`), contendo:
   - O que foi feito naquela iteração (ação e resultado resumido).
   - Se houve erro e qual a correção sugerida.
   - Próximo passo previsto.
   Esse relatório de ciclo deve ser conciso (1 parágrafo) e acumulativo para fácil leitura humana.

O objetivo final é um sistema mais transparente, controlável e que consuma menos recursos, mantendo a capacidade de auto‑programação.