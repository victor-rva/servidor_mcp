import sqlite3

# Nome do arquivo do banco de dados
DB_FILE = "agenda.sql"

# Conecta ao banco de dados (cria o arquivo se não existir)
conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# Cria a tabela de eventos (se ela não existir)
cursor.execute("""
CREATE TABLE IF NOT EXISTS eventos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data DATE NOT NULL,
    horario TIME NOT NULL,
    titulo TEXT NOT NULL,
    descricao TEXT
);
""")

print("Tabela 'eventos' criada com sucesso.")

# Limpa a tabela antes de inserir novos dados para evitar duplicatas
cursor.execute("DELETE FROM eventos;")

# Insere alguns dados de exemplo
eventos_exemplo = [
    ('2025-09-29', '09:00', 'Reunião Kick-off', 'Início do Projeto Phoenix.'),
    ('2025-09-29', '14:00', 'Café com o time', 'Integração da equipe.'),
    ('2025-09-30', '10:00', 'Apresentação para Cliente', 'Demonstração do protótipo.'),
    ('2025-09-30', '16:00', 'Consulta Médica', 'Check-up anual.')
]

cursor.executemany("INSERT INTO eventos (data, horario, titulo, descricao) VALUES (?, ?, ?, ?)", eventos_exemplo)

print(f"{cursor.rowcount} registros inseridos na tabela 'eventos'.")

# Salva as alterações e fecha a conexão
conn.commit()
conn.close()

print(f"Banco de dados '{DB_FILE}' configurado com sucesso!")