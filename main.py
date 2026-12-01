import uvicorn
import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

DB_FILE = "agenda.db"

# --- Funções de Lógica que Acessam o DB ---
# Estas funções vivem DENTRO do servidor

def _consultar_horarios_disponiveis(data: str) -> List[str]:
    """Consulta o banco de dados local para verificar os horários livres."""
    try:
        todos_horarios = [f"{h:02d}:00" for h in range(9, 18)]
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT horario FROM eventos WHERE data = ?", (data,))
            resultados = cursor.fetchall()
        horarios_ocupados = [row[0] for row in resultados]
        return [h for h in todos_horarios if h not in horarios_ocupados]
    except sqlite3.Error as e:
        return [f"Erro de DB: {e}"]

def _criar_evento(data: str, horario: str, titulo: str, descricao: str | None = None) -> dict:
    """Cria um novo evento no banco de dados local."""
    horarios_disponiveis = _consultar_horarios_disponiveis(data)
    if horario not in horarios_disponiveis:
        return {"status": "falha", "motivo": f"O horário {horario} já está ocupado."}
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO eventos (data, horario, titulo, descricao) VALUES (?, ?, ?, ?)", 
                (data, horario, titulo, descricao)
            )
            new_id = cursor.lastrowid
            conn.commit()
            return {"status": "sucesso", "evento_id": new_id}
    except sqlite3.Error as e:
        return {"status": "falha", "erro": str(e)}

def _listar_tabelas() -> List[str]:
    """Lista as tabelas do DB."""
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            return [row[0] for row in cursor.fetchall()]
    except sqlite3.Error as e:
        return [f"Erro de DB: {e}"]

def _descrever_esquema_tabela(nome_tabela: str) -> str:
    """Descreve o esquema de uma tabela validada."""
    tables = _listar_tabelas()
    if nome_tabela not in tables:
        return f"Erro: Tabela '{nome_tabela}' não existe. Disponíveis: {tables}"
    try:
        with sqlite3.connect(DB_FILE) as conn:
            cursor = conn.cursor()
            cursor.execute(f"PRAGMA table_info('{nome_tabela}');")
            schema = cursor.fetchall()
        return f"Esquema da tabela '{nome_tabela}':\n" + "\n".join([f"- Coluna '{c[1]}' tipo '{c[2]}'" for c in schema])
    except sqlite3.Error as e:
        return f"Erro de DB: {e}"

def _executar_query_sql(query: str) -> str:
    """Executa uma query SELECT segura em modo somente leitura."""
    cleaned = query.strip().rstrip(";")
    if not cleaned.upper().startswith("SELECT") or ";" in cleaned:
        return "Erro de segurança: Apenas uma única query 'SELECT' é permitida."
    try:
        with sqlite3.connect(f"file:{DB_FILE}?mode=ro", uri=True) as conn:
            cursor = conn.cursor()
            cursor.execute(cleaned)
            return str(cursor.fetchall())
    except sqlite3.Error as e:
        return f"Erro de DB: {e}"


# --- Endpoints do Protocolo MCP ---
app = FastAPI(title="Servidor MCP com Banco de Dados")

class InvocationRequest(BaseModel):
    function_name: str
    parameters: Dict[str, Any]

@app.get("/.well-known/mcp.json")
def get_manifest():
    return {
        "mcp_version": "0.1",
        "name_for_human": "Assistente de Agenda com DB",
        "name_for_model": "database_calendar_assistant",
        "functions_url": "http://localhost:8000/mcp/functions",
    }

@app.get("/mcp/functions")
def get_functions():
    # O servidor anuncia todas as ferramentas que ele oferece
    return {
        "functions": [
            {"name": "consultar_horarios_disponiveis", "description": "[DB] Consulta o banco de dados local para verificar os horários livres.", "parameters": {"type": "object", "properties": {"data": {"type": "string"}}, "required": ["data"]}},
            {"name": "criar_evento", "description": "[DB] Cria um novo evento no banco de dados local.", "parameters": {"type": "object", "properties": {"data": {"type": "string"}, "horario": {"type": "string"}, "titulo": {"type": "string"}, "descricao": {"type": "string"}}, "required": ["data", "horario", "titulo"]}},
            {"name": "listar_tabelas", "description": "[DB] Lista todas as tabelas no banco de dados.", "parameters": {"type": "object", "properties": {}}},
            {"name": "descrever_esquema_tabela", "description": "[DB] Retorna o esquema (colunas e tipos) de uma tabela.", "parameters": {"type": "object", "properties": {"nome_tabela": {"type": "string"}}, "required": ["nome_tabela"]}},
            {"name": "executar_query_sql", "description": "[DB] Executa uma query SQL de LEITURA (SELECT) no banco de dados.", "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
        ]
    }

@app.post("/mcp/invoke")
def invoke_function(request: InvocationRequest):
    # O invoke atua como um roteador, chamando a função interna correspondente
    func_name = request.function_name
    params = request.parameters
    result = None

    if func_name == "consultar_horarios_disponiveis":
        result = _consultar_horarios_disponiveis(**params)
    elif func_name == "criar_evento":
        result = _criar_evento(**params)
    elif func_name == "listar_tabelas":
        result = _listar_tabelas(**params)
    elif func_name == "descrever_esquema_tabela":
        result = _descrever_esquema_tabela(**params)
    elif func_name == "executar_query_sql":
        result = _executar_query_sql(**params)
    else:
        raise HTTPException(status_code=404, detail="Função não encontrada.")

    return {"result": result}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)