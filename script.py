import urllib.parse
import pg8000
import requests

DATABASE_URL = "postgresql://ibge_paises_user:s35hsnvKNZwmkvlPw92Km0DpfSo8KOCn@dpg-d6solvfafjfc73f450m0-a.oregon-postgres.render.com/ibge_paises"

url = urllib.parse.urlparse(DATABASE_URL)

conn = pg8000.connect(
    host=url.hostname,
    port=url.port or 5432,
    database=url.path[1:],
    user=url.username,
    password=url.password
)
cur = conn.cursor()


#Cria as tabelas
cur.execute("""
    CREATE TABLE IF NOT EXISTS paises (
        id        SERIAL PRIMARY KEY,
        id_ibge   INTEGER UNIQUE NOT NULL,
        nome      TEXT NOT NULL
    );
""")
cur.execute("""
    CREATE TABLE IF NOT EXISTS estados (
        id        SERIAL PRIMARY KEY,
        id_ibge   INTEGER UNIQUE NOT NULL,
        sigla     TEXT NOT NULL,
        nome      TEXT NOT NULL,
        regiao    TEXT NOT NULL
    );
""")
conn.commit()
print("Tabelas criadas/verificadas.")

#API do IBGE
URL = "https://servicodados.ibge.gov.br/api/v1/localidades/paises"
response = requests.get(URL, timeout=10)
response.raise_for_status()
paises = response.json()
print(f"{len(paises)} paises recebidos da API.")

#Mostra os 10 primeiros
print("\nPrimeiros 10 paises da API:")
for p in paises[:10]:
    nome = p.get("nome", "")
    print(f"  {nome}")

#INSERT dos paises
inseridos = 0
for p in paises:
    id_ibge_raw = p.get("id")
    if isinstance(id_ibge_raw, dict):
        id_ibge = id_ibge_raw.get("M49")
    else:
        id_ibge = id_ibge_raw

    if not id_ibge:
        continue

    nome = p.get("nome", "")

    cur.execute("""
        INSERT INTO paises (id_ibge, nome)
        VALUES (%s, %s)
        ON CONFLICT (id_ibge) DO NOTHING;
    """, (id_ibge, nome))

    if cur.rowcount > 0:
        inseridos += 1

conn.commit()
print(f"\n{inseridos} paises inseridos da API.")

#INSERT país de teste
cur.execute("""
    INSERT INTO paises (id_ibge, nome)
    VALUES (9999, 'Groelândia')
    ON CONFLICT (id_ibge) DO NOTHING;
""")
conn.commit()

cur.execute("SELECT nome FROM paises WHERE id_ibge = 9999;")
row = cur.fetchone()
print(f"\nPais inserido: {row[0]}")

#DELETE país de teste
cur.execute("DELETE FROM paises WHERE id_ibge = 9999;")
conn.commit()
print("Pais de teste deletado.")

# SELECT total
cur.execute("SELECT COUNT(*) FROM paises;")
total = cur.fetchone()[0]
print(f"\nTotal de paises no banco: {total}")

# -- Busca estados via API do IBGE
print("\nBuscando estados brasileiros...")
resp_est = requests.get("https://servicodados.ibge.gov.br/api/v1/localidades/estados", timeout=10)
resp_est.raise_for_status()
estados = resp_est.json()
print(f"{len(estados)} estados recebidos da API.")

#INSERT estados
est_inseridos = 0
for e in estados:
    cur.execute("""
        INSERT INTO estados (id_ibge, sigla, nome, regiao)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (id_ibge) DO NOTHING;
    """, (e["id"], e["sigla"], e["nome"], e["regiao"]["nome"]))
    if cur.rowcount > 0:
        est_inseridos += 1

conn.commit()
print(f"{est_inseridos} estados inseridos.")

#SELECT total estados
cur.execute("SELECT COUNT(*) FROM estados;")
print(f"Total de estados no banco: {cur.fetchone()[0]}")

#Estados que começam com R
print("\nEstados que começam com a letra R:")
cur.execute("""
    SELECT sigla, nome, regiao
    FROM estados
    WHERE nome ILIKE 'R%'
    ORDER BY nome;
""")
for row in cur.fetchall():
    print(f"  {row[0]} - {row[1]} ({row[2]})")

cur.close()
conn.close()
print("Conexao encerrada.")