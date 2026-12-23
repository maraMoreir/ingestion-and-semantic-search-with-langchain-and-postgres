import sys

from search import describe_error, search_prompt


def main() -> None:
    chain = search_prompt()

    if not chain:
        sys.exit("Não foi possível iniciar o chat. Verifique os erros de inicialização.")

    print("Faça sua pergunta ou digite 'sair' para encerrar.")
    print("Cada pergunta é independente: o chat não lembra das anteriores.\n")

    while True:
        question = input("PERGUNTA: ").strip()
        if not question:
            continue
        if question.lower() == "sair":
            break

        try:
            print(f"RESPOSTA: {chain.invoke(question)}")
        except Exception as error:
            print("Não foi possível responder:", describe_error(error))
        print("\n---\n")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
