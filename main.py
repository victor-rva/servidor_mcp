import uvicorn
from fastapi import FastAPI, Request, Response
from pydantic import BaseModel, Field
from typing import List, Dict, Any

# Inicializa a aplicação FastAPI
app = FastAPI(
    title="Servidor MCP de Calendário",
    description="Um exemplo de implementação de um servidor MCP para um serviço de calendário."
)

# --- Lógica de Negócio do Calendário (Simulação) ---
# Em um cenário real, isso se conectaria a um Google Calendar, Outlook, etc.
db_calendario = {
    "2025-10-15": ["10:00", "14:00", "16:00"] # Horários já ocupados
}

def _consultar_horarios_disponiveis(data: str) -> List[str]:
    """Consulta os horários livres em uma data específica."""
    todos_horarios = [f"{h:02d}:00" for h in range(9, 18)] # Horário comercial
    horarios_ocupados = db_calendario.get(data, [])
    return [h for h in todos_horarios if h not in horarios_ocupados]

def _criar_evento(data: str, horario: str, titulo: str) -> Dict[str, Any]:
    """Cria um novo evento no calendário."""
    if data not in db_calendario:
        db_calendario[data] = []
    
    if horario in db_calendario[data]:
        return {"status": "falha", "motivo": "Horário já ocupado."}
        
    db_calendario[data].append(horario)
    return {"status": "sucesso", "evento_id": f"evt_{data}_{horario}"}


# --- Endpoints do Protocolo MCP ---

# 1. O Manifesto: Ponto de entrada para descoberta do serviço
@app.get("/.well-known/mcp.json")
def get_manifest():
    """
    O manifesto informa ao cliente MCP onde encontrar as definições das funções.
    """
    return {
        "mcp_version": "0.1",
        "name_for_human": "Assistente de Calendário",
        "name_for_model": "calendar_assistant",
        "description_for_human": "Ajuda a gerenciar sua agenda.",
        "description_for_model": "Tool to manage a user's calendar. Can check for free slots and create new events.",
        "functions_url": "http://localhost:8000/mcp/functions", # URL absoluta
        "auth": {"type": "none"} # Em um caso real, usaria "oauth", "bearer", etc.
    }

# 2. A Lista de Funções: Descreve o que a ferramenta pode fazer
@app.get("/mcp/functions")
def get_functions():
    """
    Descreve cada função, seus parâmetros e o que ela retorna,
    usando um formato similar ao JSON Schema.
    """
    return {
        "functions": [
            {
                "name": "consultar_horarios_disponiveis",
                "description": "Verifica os horários livres em uma data específica, em formato YYYY-MM-DD.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "data": {"type": "string", "description": "A data para consulta no formato YYYY-MM-DD."}
                    },
                    "required": ["data"]
                },
                "returns": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            {
                "name": "criar_evento",
                "description": "Cria um novo evento com data, horário e título.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "data": {"type": "string", "description": "A data do evento no formato YYYY-MM-DD."},
                        "horario": {"type": "string", "description": "O horário do evento no formato HH:MM."},
                        "titulo": {"type": "string", "description": "O título do evento."}
                    },
                    "required": ["data", "horario", "titulo"]
                },
                "returns": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string"},
                        "motivo": {"type": "string"},
                        "evento_id": {"type": "string"}
                    }
                }
            }
        ]
    }

# 3. O Ponto de Invocação: Executa a função solicitada
class InvocationRequest(BaseModel):
    function_name: str = Field(..., description="O nome da função a ser invocada.")
    parameters: Dict[str, Any] = Field(..., description="Os parâmetros para a função.")

@app.post("/mcp/invoke")
def invoke_function(request: InvocationRequest):
    """
    Recebe o nome de uma função e seus parâmetros, executa a lógica
    correspondente e retorna o resultado.
    """
    func_name = request.function_name
    params = request.parameters

    if func_name == "consultar_horarios_disponiveis":
        result = _consultar_horarios_disponiveis(params.get("data"))
    elif func_name == "criar_evento":
        result = _criar_evento(
            params.get("data"),
            params.get("horario"),
            params.get("titulo")
        )
    else:
        return Response(status_code=404, content={"error": "Função não encontrada."})

    return {"result": result}

# --- Ponto de Entrada para Rodar o Servidor ---
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)