# Guidelines

## Código

- São três scripts simples. Não crie classes, camadas nem módulos extras: o enunciado fixa a estrutura.
- Nomes de funções e variáveis em inglês, como no template. Mensagens para o usuário em português. As chaves `contexto` e `pergunta` ficam como estão no `PROMPT_TEMPLATE`.
- Toda configuração vem do `.env`, sem valor padrão no código. Com um padrão em cada arquivo, a ingestão e a busca poderiam usar modelos diferentes sem ninguém perceber.
- `open_store()`, em `src/search.py`, confere as variáveis antes de tudo. Uma variável nova entra em `REQUIRED_ENV` e no `.env.example`.
- Toda chamada à API do Gemini tem tempo limite.
- Erro previsto (variável faltando, PDF inexistente, banco fora do ar, coleção vazia) vira mensagem em português dizendo o que fazer. Erro imprevisto aparece inteiro.
- Comente só o porquê, quando ele não for óbvio.

## Bibliotecas

- Antes de usar uma API nova, confira a documentação pelo MCP do Context7 ou o código do pacote instalado, na versão do ADR-006.
- Anote em `docs/libs/` o que descobrir, com versão e data.

## Segredos

- A chave fica só no `.env`, que o git ignora. No `.env.example`, `GOOGLE_API_KEY` fica sempre vazia.
- A pasta `.history/`, da extensão Local History do VS Code, guarda cópias do `.env`. Ela também está no `.gitignore`; não a adicione à força.
- Se uma chave for parar num commit, revogue-a no provedor. Apagar o arquivo não basta, porque ela continua no histórico.

## ADRs

- Mudou a decisão, muda o ADR antes do código. O antigo recebe o status `Substituído por ADR-00X`.
- Um ADR novo segue o formato dos existentes: contexto, decisão, alternativas e consequências.
