# ADR-006: Só dependências diretas, com versões fixas

- Status: Aceito
- Data: 22/12/2026

## Contexto

O `requirements.txt` do template fixa 75 pacotes de agosto de 2025, com LangChain 0.3. Ele não instala no Windows com Python 3.14: nove desses pacotes não têm versão compilada para essa combinação, e um deles, `psycopg-binary` 3.2.9, nem publica o código-fonte para compilar.

O LangChain 1.x instala nesse mesmo Python.

## Decisão

O `requirements.txt` lista só os pacotes que o projeto usa diretamente, cada um com a versão fixa:

```
google-genai==3.12.0
langchain-community==0.4.2
langchain-core==1.9.6
langchain-google-genai==4.6.1
langchain-postgres==0.0.19
langchain-text-splitters==1.2.0
psycopg[binary]==3.3.10
pypdf==7.4.2
python-dotenv==1.2.4
```

O `google-genai` já viria junto com o `langchain-google-genai`. Ele está na lista porque o código o importa para definir o tempo limite dos embeddings (ver [LANGCHAIN_GOOGLE_GENAI.md](../libs/LANGCHAIN_GOOGLE_GENAI.md)).

## Alternativas

- **Manter o template e exigir um Python mais antigo**: obriga quem corrige a ter essa versão e prende o projeto ao LangChain 0.3.
- **`pip freeze` completo**: repete a instalação exata, mas só no mesmo sistema e Python em que foi gerado. É a causa do problema do template.

## Consequências

- Exige Python 3.11 ou mais novo, por causa do `langchain-core`.
- Os pacotes indiretos podem variar entre instalações.
- O `langchain-community` está sendo descontinuado e mostra um `DeprecationWarning` quando `ingest.py` começa. É esperado: o enunciado recomenda o `PyPDFLoader` desse pacote.
- Um pacote novo só entra se o código o usar, e este ADR muda junto.

## Verificação

Em 22/12/2026, a lista foi instalada e usada no Windows com Python 3.14. Para Windows (3.11 e 3.12), Linux (3.12) e macOS ARM (3.13), foi conferida só com `pip install --dry-run`.
