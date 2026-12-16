# Kappa

Aplicação web em formato de **bloco de notas digital** para você escrever e guardar suas histórias.
Projeto da disciplina Desenvolvimento de Sistemas Web IV (IFPE) – 2026.2.

## O que o sistema faz

* Cadastro de usuário (e-mail, telefone, nome de usuário de até 12 caracteres, senha e aceite dos termos)
* Login e logout, com senha protegida por criptografia (PBKDF2-SHA256)
* Mural pessoal: cada usuário vê apenas as suas próprias histórias, com busca e cartões coloridos
* Perfil: ao tocar na foto do mural abre o painel com e-mail, telefone e data de cadastro, e a troca do nome de usuário (uma única vez)
* Gerenciamento completo das histórias no banco de dados: criar, ver, editar, apagar, fixar e enviar/copiar

## Tecnologias usadas

HTML5, CSS3, JavaScript, Python 3, Flask (com templates Jinja) e SQLite.

## Arquitetura (Flask com MVC)

* **Model** (`models/`): dados e regras. Consultas SQL, validações, senhas e limite de tentativas
* **View** (`views/` e `static/`): páginas HTML (templates Jinja), CSS, JavaScript e imagens
* **Controller** (`controllers/`): rotas que recebem o pedido, usam os models e escolhem a view
* `app.py`: cria o aplicativo Flask e registra os controllers

O detalhamento, com diagrama, telas, segurança, acessibilidade e testes, está no relatório técnico em `documentacao/Relatorio_Tecnico_Kappa.docx`.

## Banco de dados
`banco_de_dados/usuarios.db` (SQLite, pode ser aberto no DB Browser).

## Como rodar o projeto

1. Instale o [Python 3](https://www.python.org/downloads/) no seu computador
2. Baixe o projeto do GitHub:
   ```bash
   git clone https://github.com/lucasvinicius08r/Projeto-Kappa.git
   cd Projeto-Kappa
   ```
3. Instale as dependências (Flask):
   ```bash
   pip install -r requirements.txt
   ```
4. Inicie o servidor (o banco de dados é criado automaticamente):
   ```bash
   python app.py
   ```
5. Abra o navegador e acesse o link mostrado no terminal (por exemplo, `http://localhost:8000`).

## Estrutura dos arquivos

```text
Kappa/
├── banco_de_dados/
│   ├── main.py
│   ├── usuarios.db
│   └── usuarios.sqbpro
├── controllers/
│   ├── __init__.py
│   ├── auth.py
│   ├── historias.py
│   ├── paginas.py
│   ├── respostas.py
│   └── sessao.py
├── models/
│   ├── __init__.py
│   ├── banco.py
│   ├── historia.py
│   ├── seguranca.py
│   └── usuario.py
├── static/
│   ├── css/
│   │   ├── historias.css
│   │   ├── inicio.css
│   │   ├── Kappa.css
│   │   └── mural.css
│   ├── img/
│   │   ├── fundo-pagode.svg
│   │   ├── fundo-torii.svg
│   │   └── kappa-logo.jpg
│   └── js/
│       ├── historias.js
│       ├── Kappa.js
│       └── perfil.js
├── views/
│   ├── base.html
│   ├── cadastro.html
│   ├── condicoes.html
│   ├── erro.html
│   ├── escrever.html
│   ├── inicio.html
│   ├── login.html
│   └── mural.html
├── .gitignore
├── app.py
├── README.md
└── requirements.txt
```

## Equipe

| Integrante | Função |
| :--- | :--- |
| Pablo Pimentel | Front-end (HTML/CSS/JS) e Back-end (Python) |
| Cauã Pimentel | Front-end (HTML/CSS/JS) e Back-end (Python) |
| Lucas Vinícius | Front-end (HTML/CSS/JS), banco de dados, testes documentação |
