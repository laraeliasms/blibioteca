# API REST de Gerenciamento de Biblioteca

**Autora:** Lara Geovana

API REST desenvolvida em **Python**, **Flask** e **SQLite** com modularização via **Blueprints** para o gerenciamento de autores, livros (com relacionamento e consultas usando `JOIN`), autenticação **JWT** e controle de acesso por perfil (`usuario` e `administrador`).

## Estrutura do Projeto

```text
blibioteca/
├── app.py
├── database.py
├── biblioteca.db
├── requirements.txt
├── README.md
├── testes
└── routes/
    ├── __init__.py
    ├── autores.py
    ├── livros.py
    └── auth.py
Requisitos e Instalação
Clone o repositório:

Bash
git clone [https://github.com/laraeliasms/blibioteca.git](https://github.com/laraeliasms/blibioteca.git)
cd blibioteca
Crie e ative um ambiente virtual (opcional, recomendado):

Bash
python -m venv venv
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Linux / macOS:
source venv/bin/activate
Instale as dependências:

Bash
pip install -r requirements.txt
Como Executar a API
Inicie a aplicação Flask a partir da raiz do projeto:

Bash
python app.py
A API será executada por padrão em http://127.0.0.1:5000.

Testes no Postman e Evidencias
Todos os testes da API foram realizados no Postman, contemplando cenários de sucesso e de erro para os 16 cenários obrigatórios.

Os registros, coleções/respostas e capturas de tela dos testes ficam armazenados na pasta Testes dentro deste repositório.
