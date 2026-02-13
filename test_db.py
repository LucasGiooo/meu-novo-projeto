import sqlite3
import os

# Define o nome do banco de dados
db_name = "database.sqlite"

print(f"Tentando conectar ao banco de dados: {db_name}...")

try:
    # Conecta ao banco de dados (o cria se não existir)
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Cria uma tabela de teste
    print("Criando tabela de teste 'usuarios'...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT
        )
    ''')
    
    # Insere um dado de teste
    print("Inserindo usuário de teste...")
    cursor.execute("INSERT INTO usuarios (nome, email) VALUES ('Teste', 'teste@exemplo.com')")
    conn.commit()
    
    # Lê os dados de volta
    print("Lendo dados...")
    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()
    
    print("\nSucesso! Usuários no banco:")
    for u in usuarios:
        print(u)
        
    conn.close()
    print("\nConexão fechada e arquivo verificado.")

except Exception as e:
    print(f"\nErro ao manipular o banco de dados: {e}")
