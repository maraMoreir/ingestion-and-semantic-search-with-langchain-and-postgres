# Tarefas

As cinco tarefas que levaram do template ao programa pronto. Uma mudança nova entra aqui no mesmo formato: o que ler, os passos e como saber que terminou.

## T1. Ambiente

Ler: [ADR-001](adrs/ADR-001-modelos-gemini.md), [ADR-006](adrs/ADR-006-dependencias.md) e as variáveis em [tecnico.md](contexto/tecnico.md)

- [x] Trocar o `requirements.txt` pela lista do ADR-006.
- [x] Reescrever o `.env.example` com as seis variáveis de `tecnico.md`, deixando `GOOGLE_API_KEY` vazia.
- [x] Criar o `venv` e instalar as dependências.
- [ ] A pessoa copia `.env.example` para `.env` e preenche a chave. O agente não faz isso.
- [x] Subir o banco. No teste, o mesmo `docker-compose.yml` rodou com outro nome e outra porta, porque a máquina já tinha um container `postgres_rag`.

**Pronto quando:** `docker compose ps` mostra o `postgres_rag` como `healthy` e este comando termina sem erro:

```bash
python -c "import langchain_postgres, langchain_google_genai, langchain_community, pypdf"
```

## T2. Ingestão

Ler: [ADR-002](adrs/ADR-002-pgvector.md), [ADR-003](adrs/ADR-003-recriar-colecao.md) e [LANGCHAIN_POSTGRES.md](libs/LANGCHAIN_POSTGRES.md)

- [x] Conferir as variáveis do `.env`. Se faltar alguma, dizer qual e sair com código 1.
- [x] Resolver `PDF_PATH` a partir da raiz do projeto, não da pasta em que o comando foi rodado.
- [x] Carregar com `PyPDFLoader`, dividir em 1000/150 e remover os metadados vazios.
- [x] Se o PDF não existir ou não tiver texto, avisar e sair com código 1.
- [x] Gerar todos os vetores antes de mexer no banco, em lotes, esperando quando a cota da API acabar.
- [x] Recriar a coleção e gravar sem `ids`, com o modelo de embedding nos metadados.
- [x] Imprimir quantos chunks foram gravados.

**Pronto quando:** `python src/ingest.py` roda duas vezes seguidas e a consulta de contagem de `LANGCHAIN_POSTGRES.md` mostra 67 nas duas.

## T3. Busca

Ler: [ADR-004](adrs/ADR-004-chain-fixa.md), a descrição da chain em [tecnico.md](contexto/tecnico.md) e [LANGCHAIN_GOOGLE_GENAI.md](libs/LANGCHAIN_GOOGLE_GENAI.md)

- [x] Implementar `search_prompt()` devolvendo a chain, com `k=10` e filtro pelo modelo de embedding.
- [x] Remover o parâmetro `question=None` do template: a pergunta chega por `chain.invoke(...)`.
- [x] Não alterar o `PROMPT_TEMPLATE`.
- [x] Se faltar variável ou o banco estiver fora do ar, imprimir o motivo e devolver `None`.
- [x] Se a busca não trouxer nada, gerar erro pedindo para rodar a ingestão.
- [x] Definir tempo limite nas chamadas à API.

**Pronto quando:** este comando responde R$ 10.000.000,00, e com o banco parado mostra uma mensagem clara:

```bash
python -c "import sys; sys.path.insert(0, 'src'); from search import search_prompt; c = search_prompt(); print(c and c.invoke('Qual o faturamento da Empresa SuperTechIABrazil?'))"
```

## T4. Chat

Ler: [ADR-005](adrs/ADR-005-sem-historico.md) e os critérios em [produto.md](contexto/produto.md)

- [x] Ao abrir, explicar como sair e avisar que o chat não lembra das perguntas anteriores.
- [x] Ler perguntas em laço, mostrando `PERGUNTA:` e `RESPOSTA:` como no enunciado.
- [x] Pergunta vazia volta para o início, sem chamar a API.
- [x] `sair`, Ctrl+C e fim da entrada encerram sem mostrar erro.
- [x] Se uma pergunta falhar, como num 429, mostrar o motivo e continuar no laço.

**Pronto quando:** três perguntas, uma linha vazia e `sair` funcionam na mesma execução.

## T5. Validação e entrega

Ler: [produto.md](contexto/produto.md) e o [enunciado](contexto/desafio.md)

- [x] Rodar os sete critérios de aceite com o Gemini real.
- [x] Conferir a pergunta 6, a do ano de fundação. Foi respondida, então os chunks ficaram como o split os gera.
- [x] Atualizar o README com uma saída real e o limite das perguntas sobre a lista inteira.
- [x] Marcar os ADRs como aceitos ou substituídos.
- [x] Seguir o README do zero, em uma cópia limpa dos arquivos.
- [x] Depois do push, clonar do GitHub e conferir com `git ls-files` que `.env` e `.history/` não foram junto.
- [ ] Enviar a URL do repositório público na plataforma.

**Pronto quando:** o clone novo responde aos critérios de aceite seguindo só o README.
