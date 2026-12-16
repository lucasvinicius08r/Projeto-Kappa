import re
import sqlite3
import sys
from pathlib import Path

# Permite rodar este menu de dentro da pasta banco_de_dados.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models.banco import criar_tabela
from models.usuario import (
    cadastrar_usuario,
    listar_usuarios,
    buscar_por_id,
    buscar_por_nome,
    atualizar_usuario,
    excluir_usuario,
)


def ler_texto(mensagem):
    """Impede que campos obrigatórios fiquem vazios."""
    while True:
        valor = input(mensagem).strip()

        if valor:
            return valor

        print("Este campo não pode ficar vazio.")


def ler_email():
    while True:
        email = ler_texto("E-mail: ").lower()

        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return email

        print("Digite um e-mail válido.")


def ler_telefone():
    while True:
        telefone = ler_texto("Telefone: ")
        digitos = re.sub(r"\D", "", telefone)

        if 8 <= len(digitos) <= 15:
            return telefone

        print("Informe um telefone com 8 a 15 dígitos.")


def ler_id():
    while True:
        valor = input("ID do usuário: ").strip()

        try:
            usuario_id = int(valor)

            if usuario_id > 0:
                return usuario_id

        except ValueError:
            pass

        print("Digite um ID numérico positivo.")


def mostrar_usuario(usuario):
    print("-" * 45)
    print(f"ID: {usuario['id']}")
    print(f"Nome: {usuario['nome']}")
    print(f"E-mail: {usuario['email']}")
    print(f"Telefone: {usuario['telefone']}")
    print(f"Data do cadastro: {usuario['data_cadastro']}")


def cadastrar():
    print("\n--- CADASTRAR USUÁRIO ---")
    nome = ler_texto("Nome: ")
    email = ler_email()
    telefone = ler_telefone()

    try:
        usuario_id = cadastrar_usuario(nome, email, telefone)
        print(f"Usuário cadastrado! ID: {usuario_id}")

    except sqlite3.IntegrityError:
        print("Não foi possível cadastrar: esse e-mail ou telefone já existe.")


def listar():
    print("\n--- USUÁRIOS CADASTRADOS ---")
    usuarios = listar_usuarios()

    if not usuarios:
        print("Nenhum usuário cadastrado.")
        return

    for usuario in usuarios:
        mostrar_usuario(usuario)


def pesquisar():
    print("\n--- PESQUISAR USUÁRIO ---")
    print("1 - Pesquisar por ID")
    print("2 - Pesquisar por nome")

    opcao = input("Escolha: ").strip()

    if opcao == "1":
        usuario = buscar_por_id(ler_id())

        if usuario:
            mostrar_usuario(usuario)
        else:
            print("Usuário não encontrado.")

    elif opcao == "2":
        nome = ler_texto("Digite o nome ou parte dele: ")
        usuarios = buscar_por_nome(nome)

        if usuarios:
            for usuario in usuarios:
                mostrar_usuario(usuario)
        else:
            print("Nenhum usuário encontrado.")

    else:
        print("Opção inválida.")


def editar():
    print("\n--- EDITAR USUÁRIO ---")
    usuario_id = ler_id()
    usuario = buscar_por_id(usuario_id)

    if not usuario:
        print("Usuário não encontrado.")
        return

    mostrar_usuario(usuario)
    print("Digite os novos dados.")

    nome = ler_texto("Novo nome: ")
    email = ler_email()
    telefone = ler_telefone()

    try:
        atualizado = atualizar_usuario(
            usuario_id, nome, email, telefone
        )

        if atualizado:
            print("Usuário atualizado com sucesso.")
        else:
            print("Não foi possível atualizar o usuário.")

    except sqlite3.IntegrityError:
        print("Não foi possível atualizar: esse e-mail ou telefone já existe.")


def excluir():
    print("\n--- EXCLUIR USUÁRIO ---")
    usuario_id = ler_id()
    usuario = buscar_por_id(usuario_id)

    if not usuario:
        print("Usuário não encontrado.")
        return

    mostrar_usuario(usuario)
    confirmacao = input(
        "Tem certeza que deseja excluir? (s/n): "
    ).strip().lower()

    if confirmacao == "s":
        if excluir_usuario(usuario_id):
            print("Usuário excluído com sucesso.")
        else:
            print("Não foi possível excluir o usuário.")
    else:
        print("Exclusão cancelada.")


def menu():
    criar_tabela()

    while True:
        print("\n" + "=" * 35)
        print(" SISTEMA DE CADASTRO DE USUÁRIOS")
        print("=" * 35)
        print("1 - Cadastrar usuário")
        print("2 - Listar usuários")
        print("3 - Pesquisar usuário")
        print("4 - Editar usuário")
        print("5 - Excluir usuário")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ").strip()

        try:
            if opcao == "1":
                cadastrar()
            elif opcao == "2":
                listar()
            elif opcao == "3":
                pesquisar()
            elif opcao == "4":
                editar()
            elif opcao == "5":
                excluir()
            elif opcao == "0":
                print("Sistema encerrado.")
                break
            else:
                print("Opção inválida. Tente novamente.")

        except sqlite3.Error as erro:
            print(f"Erro no banco de dados: {erro}")


if __name__ == "__main__":
    menu()