# Teste técnico para a Vobys

Script Python que consome a API pública do IBGE (países) e persiste os dados em um banco PostgreSQL, demonstrando operações de `CREATE TABLE`, `INSERT`, `SELECT` e `DELETE`.

## Pré-requisitos

- Python 3.11
- PostgreSQL (local ou remoto)

## Configuração

Crie um arquivo `.env` na raiz do projeto com a variável:

```env
DATABASE_URL=postgres://usuario:senha@host:porta/database
```
```

## Instalação das dependências

```bash
pip install requests pg8000 python-dotenv
```

## Como executar

```bash
py -3.11 script.py
```
## Deploy
- Render
- https://render.com/

## Notebook Google Colab
[teste_vobys (1).ipynb](https://github.com/user-attachments/files/26066481/teste_vobys.1.ipynb)
