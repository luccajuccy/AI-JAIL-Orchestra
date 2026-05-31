## Modular Monolith



|Critério|Monólito|Modular Monolith|Microservices|EDA|
|---|---|---|---|---|
|Complexidade de Desenvolvimento|✅ Baixa|✅ Média-Baixa|❌ Alta|❌ Muito Alta|
|Consumo de RAM (8GB limit)|✅ Baixo|✅ Baixo|❌ Alto (múltiplos processos)|❌ Alto|
|Manutenibilidade|⚠️ Degrada com tamanho|✅ Boa|✅ Excelente|✅ Excelente|
|Latência de Comunicação|✅ Zero|✅ Mínima (in-process)|⚠️ Rede|⚠️ Broker|
|Escalabilidade Futura|❌ Limitada|⚠️ Média|✅ Alta|✅ Excelente|
|Debugabilidade|✅ Fácil|✅ Fácil|❌ Difícil|❌ Muito Difícil|

O **Modular Monolith** organiza o código em módulos bem definidos com interfaces claras — como "microservices lógicos" — mas executa tudo em um único processo Python, compartilhando memória e evitando o overhead de comunicação de rede que seria proibitivo na sua máquina (8GB RAM)[](https://microsoft.github.io/multi-agent-reference-architecture/docs/design-options/Design-Options.html).

Cada módulo terá responsabilidades claramente delimitadas com contratos de interface (Protocols/ABCs em Python), permitindo que no futuro — quando recursos permitirem — qualquer módulo possa ser extraído para um microsserviço independente ou agente distribuído via MCP (Model Context Protocol).



## Multi Agent Reference Architecture 
https://microsoft.github.io/multi-agent-reference-architecture/docs/building-blocks/Building-Blocks.html


