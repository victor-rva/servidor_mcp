# Arquivo: client.py (Versão Final e Robusta com @tool + MCP)
import os
import requests
import operator
from typing import TypedDict, Annotated, Sequence, List

from dotenv import load_dotenv

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

# --- Carregamento da API Key ---
load_dotenv()
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("A chave GOOGLE_API_KEY não foi encontrada.")

# --- Cliente MCP ---
# Este cliente só sabe como fazer chamadas de rede para o servidor.
class MCPClient:
    def __init__(self, base_url):
        self.base_url = base_url

    def call_tool(self, function_name: str, **kwargs):
        """Invoca uma função REMOTA no servidor MCP."""
        print(f"  📞 Enviando chamada MCP para '{function_name}' com params: {kwargs}")
        try:
            response = requests.post(
                f"{self.base_url}/mcp/invoke",
                json={"function_name": function_name, "parameters": kwargs}
            )
            response.raise_for_status()
            result = response.json().get("result")
            print(f"  📦 Resultado recebido do servidor: {result}")
            return result
        except requests.exceptions.RequestException as e:
            return f"Erro ao invocar função MCP: {e}"

# Instancia o cliente que será usado pelas ferramentas
mcp_client = MCPClient("http://localhost:8000")


# --- Ferramentas LangChain (Definidas com @tool, mas que chamam o MCP) ---
# Esta é a forma mais clara para o LLM entender as ferramentas.

@tool
def consultar_horarios_disponiveis(data: str) -> List[str]:
    """[MCP] Consulta o servidor para verificar os horários livres numa data específica (formato YYYY-MM-DD)."""
    return mcp_client.call_tool("consultar_horarios_disponiveis", data=data)

@tool
def criar_evento(data: str, horario: str, titulo: str, descricao: str | None = None) -> dict:
    """[MCP] Envia um pedido ao servidor para criar um novo evento no banco de dados."""
    return mcp_client.call_tool("criar_evento", data=data, horario=horario, titulo=titulo, descricao=descricao)

@tool
def listar_tabelas() -> List[str]:
    """[MCP] Pede ao servidor para listar todas as tabelas disponíveis no banco de dados."""
    return mcp_client.call_tool("listar_tabelas")

@tool
def descrever_esquema_tabela(nome_tabela: str) -> str:
    """[MCP] Pede ao servidor o esquema (colunas e tipos) de uma tabela específica."""
    return mcp_client.call_tool("descrever_esquema_tabela", nome_tabela=nome_tabela)

@tool
def executar_query_sql(query: str) -> str:
    """[MCP] Envia uma query SQL de LEITURA (SELECT) para ser executada pelo servidor no banco de dados."""
    return mcp_client.call_tool("executar_query_sql", query=query)

# A lista de ferramentas agora é estática e muito mais clara para o LangChain
tools = [
    consultar_horarios_disponiveis, 
    criar_evento, 
    listar_tabelas, 
    descrever_esquema_tabela, 
    executar_query_sql
]
print("✅ 5 ferramentas LangChain (MCP) criadas com sucesso!")


# --- Definição do Grafo com LangGraph (permanece o mesmo) ---
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]

def call_model(state: AgentState):
    print("\n---CÉREBRO DO AGENTE (PENSANDO)---")
    response = model.invoke(state["messages"])
    return {"messages": [response]}

def should_continue(state: AgentState) -> str:
    if not state["messages"][-1].tool_calls:
        return END
    return "action"

# --- Execução Principal Interativa (permanece a mesma) ---
if __name__ == "__main__":
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
    model = llm.bind_tools(tools)

    workflow = StateGraph(AgentState)
    workflow.add_node("agent", call_model)
    workflow.add_node("action", ToolNode(tools))
    workflow.set_entry_point("agent")
    workflow.add_conditional_edges("agent", should_continue, {"action": "action", END: END})
    workflow.add_edge("action", "agent")
    app = workflow.compile()
    print("\n✅ Agente interativo (MCP) pronto. Digite 'sair' para terminar.")
    
    system_message = SystemMessage(
        content="Você é um assistente prestativo. Você tem acesso a ferramentas remotas para interagir com um calendário e um banco de dados."
    )
    
    while True:
        prompt = input("\nVocê: ")
        if prompt.lower() in ["sair", "exit"]:
            print("Agente finalizado. Até mais!")
            break
        
        inputs = {"messages": [system_message, HumanMessage(content=prompt)]}
        
        for output in app.stream(inputs, {"recursion_limit": 10}):
            (node_name, node_state), = output.items()
            print(f"Executou o nó: '{node_name}'")
        
        final_answer = output[node_name]["messages"][-1].content
        print("\n" + "-"*60)
        print(f"🤖 Agente: {final_answer}")
        print("-" * 60)