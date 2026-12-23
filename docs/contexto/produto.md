# Produto

Um chat no terminal que responde perguntas sobre o conteúdo de um PDF. Quando a resposta não está no PDF, ele diz que não sabe em vez de inventar.

São dois comandos:

- `python src/ingest.py` lê o PDF e grava no banco. Roda uma vez, e de novo sempre que o PDF ou o modelo de embedding mudar.
- `python src/chat.py` recebe perguntas e responde até a pessoa sair.

## O documento

`document.pdf` é uma planilha exportada com 1.001 empresas em 34 páginas. Cada linha tem nome, faturamento e ano de fundação:

```
SuperTechIABrazil R$ 10.000.000,00 2025
```

## Critérios de aceite

A frase padrão é "Não tenho informações necessárias para responder sua pergunta." As respostas da última coluna são do Gemini real, em 22/12/2026. O texto muda um pouco a cada execução.

| # | Pergunta | Esperado | Resposta |
|---|---|---|---|
| 1 | Qual o faturamento da Empresa SuperTechIABrazil? | 10 milhões de reais | R$ 10.000.000,00 |
| 2 | Quantos clientes temos em 2024? | Frase padrão | Frase padrão |
| 3 | Qual é a capital da França? | Frase padrão | Frase padrão |
| 4 | Você acha isso bom ou ruim? | Frase padrão | Frase padrão |
| 5 | Qual o faturamento da Alfa Energia S.A.? | R$ 722.875.391,46, e não os R$ 858.537,02 da Alfa Energia Holding, que é a linha de cima | O faturamento da Alfa Energia S.A. é R$ 722.875.391,46. |
| 6 | Em que ano a SuperTechIABrazil foi fundada? | 2025 | A SuperTechIABrazil foi fundada no ano de 2025. |
| 7 | Enter sem digitar nada | Pede a pergunta de novo, sem chamar a API | Conforme o esperado |

As perguntas 1 a 4 vêm do enunciado. As outras três são do projeto.

A pergunta 6 era a mais arriscada: os nomes das colunas só aparecem na primeira página, então 66 dos 67 chunks não dizem que o número no fim da linha é o ano de fundação. O modelo entendeu mesmo assim.

## Qualidade da busca

Em 22/12/2026, perguntamos o faturamento de 30 empresas espalhadas pela lista e conferimos em que posição a busca trazia o chunk com a linha certa. Ele veio em primeiro lugar em 26 casos e entre os três primeiros em todos, com folga em relação aos 10 que vão para o prompt.

## Limites conhecidos

**Perguntas sobre a lista inteira podem sair erradas.** Para "Qual empresa tem o maior faturamento?", o modelo recebe 10 dos 67 chunks, cerca de 15% da lista, e responde com a maior entre as que viu. No teste foi a Aliança Esportes ME, com R$ 4.485.320.049,16. A resposta certa é Vanguarda Siderurgia Participações, com R$ 4.984.749.742,20. Isso vem do `k=10` que o enunciado exige; não é um erro a corrigir.

**Cada pergunta é independente.** "E em que ano ela foi fundada?" não funciona; é preciso repetir o nome da empresa ([ADR-005](../adrs/ADR-005-sem-historico.md)).

## Fora do escopo

Interface web, vários PDFs na mesma base, histórico de conversa e controle de acesso.
