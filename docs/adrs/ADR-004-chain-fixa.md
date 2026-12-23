# ADR-004: Chain com passos fixos em vez de agente

- Status: Aceito
- Data: 22/12/2026

## Contexto

Há dois jeitos comuns de montar uma aplicação dessas com o LangChain. Na chain, os passos são sempre os mesmos. No agente ReAct, o modelo decide qual ferramenta usar e quando parar. Daria para transformar a busca no banco em uma `@tool` e deixar um agente chamá-la.

## Decisão

Usar uma chain com quatro passos fixos: buscar 10 trechos, montar o prompt, chamar o modelo e devolver o texto.

## Por quê

- O enunciado define a mesma sequência para toda pergunta, então não sobra decisão para o modelo tomar.
- Um agente pode responder sem buscar, o que quebra a regra "Responda somente com base no CONTEXTO".
- O prompt obrigatório não tem lugar para o formato `Thought`/`Action` do ReAct.
- A chain faz uma chamada ao modelo por pergunta. O agente faria pelo menos duas: uma para decidir buscar e outra para responder.

## Alternativas

- **Agente com a busca como ferramenta**: faria sentido com várias fontes, como PDF e API, ou com perguntas que exigissem mais de uma busca.

## Consequências

- Toda entrada dispara uma busca, até um "oi", que recebe a frase padrão.
- Perguntas sobre a lista inteira continuam fora do alcance (ver limites em [produto.md](../contexto/produto.md)).
