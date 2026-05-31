**DIAGRAMA DE FUNCIONAMENTO DO AGENTE AUTÔNOMO**  
**Arquivo:** `docs/FLUXO_AGENTE.md` (ou na raiz do projeto)

```mermaid
graph TD
    A[Início] --> B[Carregar PROGRESS.md e PROJECT_REFERENCE.md]
    B --> C{Iteração atual}
    C -->|Loop contínuo| D[Consultar Ollama deepseek-coder para decidir próxima ação]
    D --> E[Executar ação no ambiente: criar/editar arquivo, rodar comando, etc.]
    E --> F[Registrar resultado em PROGRESS.md]
    F --> G{Número da iteração múltiplo de N?}
    G -->|Sim| H[Gerar relatório detalhado em /reports]
    H --> I[Exibir mensagem para supervisor humano: Relatório disponível para análise]
    I --> J{Aguardar intervenção?}
    J -->|Se configurado para pausar| K[Pausa até confirmação manual]
    K --> L[Supervisor consulta Claude com base no relatório]
    L --> M[Supervisor insere orientações em PROGRESS.md ou ajusta metas]
    M --> C
    J -->|Se não pausar| C
    G -->|Não| C
    C -->|Ação 'concluido' ou <promise>COMPLETE</promise> detectada| N[Fim do loop]
```

### Explicação do Fluxo

1. **Inicialização**: O agente carrega os arquivos de estado (`PROGRESS.md`) e de referência do projeto (`PROJECT_REFERENCE.md`), que contém a descrição macro e a frase de conclusão (`<promise>COMPLETE</promise>`).

2. **Decisão da Ação**: A cada iteração, o agente consulta o modelo local **Ollama** (ex.: `deepseek-coder:6.7b`) para decidir qual ação executar. O prompt inclui o estado atual do projeto e o histórico de ações.

3. **Execução**: A ação escolhida (criar/editar arquivo, rodar comando, verificar arquivo) é executada no ambiente confinado (contêiner Docker). O resultado é capturado.

4. **Registro**: O resultado é adicionado ao arquivo `PROGRESS.md` como uma nova linha na tabela de histórico.

5. **Verificação de Relatório**: A cada **N iterações** (configurável), o agente gera um relatório detalhado na pasta `/reports` com um resumo do progresso, problemas identificados e sugestões do próprio Ollama.

6. **Intervenção Humana (Opcional)**:
   - O agente pode ser configurado para pausar após gerar o relatório, aguardando que o supervisor leia e tome decisões.
   - O supervisor (você) analisa o relatório e, se desejar, consulta o **Claude** (ou outro especialista) para obter orientações estratégicas.
   - As orientações podem ser inseridas manualmente no `PROGRESS.md` (como comentários ou novas tarefas) ou usadas para ajustar o `PROJECT_REFERENCE.md`.

7. **Continuação ou Término**:
   - O loop continua até que a frase de conclusão (`<promise>COMPLETE</promise>`) seja detectada no estado ou a ação retornada pelo modelo seja "concluido".
   - Quando isso ocorre, o agente encerra sua execução.

### Observações Importantes

- O agente nunca chama a API do Claude automaticamente. A consulta ao Claude é **manual** e feita pelo supervisor humano, garantindo controle e evitando custos ou violações de política.
- O modelo local (Ollama) roda no **host** (Arch Linux) e é acessado pelo contêiner via rede (ex.: `--network=host` ou IP da interface docker0).
- O agente é completamente autônomo dentro do "AI Jail", podendo criar, modificar e executar código livremente no diretório do projeto.

---

**Próximos passos**:  
Agora que o fluxo está claro, podemos estruturar melhor o código em módulos (ex.: `actions.py`, `ollama_client.py`, `state_manager.py`) para facilitar a manutenção e evolução do agente. Quando quiser, podemos iniciar essa refatoração.