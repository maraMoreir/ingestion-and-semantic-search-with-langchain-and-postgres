# ADR-005: Cada pergunta é independente, sem histórico

- Status: Aceito
- Data: 22/12/2026

## Contexto

O enunciado pede um script que "simule um chat no terminal". O LangChain permite guardar o histórico e limitá-lo com sliding window, mantendo só as últimas mensagens. O prompt obrigatório, porém, só tem dois espaços: CONTEXTO e PERGUNTA DO USUÁRIO.

## Decisão

Não guardar histórico. Cada pergunta faz a própria busca e não sabe das anteriores.

## Por quê

- O texto do prompt não pode mudar, e nele não há lugar para mensagens anteriores.
- O histórico seria uma segunda fonte de informação além do PDF: uma resposta errada viraria contexto da próxima.
- Só o histórico não resolveria "e o ano dela?". A busca vetorial também precisaria da pergunta reescrita com o nome da empresa, o que custa mais uma chamada ao modelo.
- A sliding window existe para conter o crescimento do prompt. Aqui ele não cresce: são sempre 10 trechos de até 1000 caracteres.

## Alternativas

- **Sliding window com `trim_messages`**: se conversa encadeada virar requisito, seria preciso reescrever a pergunta antes da busca e manter as últimas trocas, com um prompt diferente do atual.

## Consequências

- A pessoa precisa citar o nome da empresa em toda pergunta. Ao abrir, o chat avisa que não lembra das anteriores.
- Não há estado de sessão para guardar, limpar ou testar.
