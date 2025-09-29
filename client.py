import os
import requests
import operator
from typing import TypedDict, Annotated, Sequence, List

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

# --- Carregamento da API Key ---
load_dotenv()
if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("A chave GOOGLE_API_KEY não foi encontrada. Verifique seu arquivo .env")

# --- Ferramentas LangChain (Nova Abordagem) ---

# Com as versões mais recentes, é mais fácil e robusto
# definir as ferramentas diretamente com o decorador @tool.

@tool
def consultar_horarios_disponiveis(data: str) -> List[str]:
    """Verifica os horários livres em uma data específica, em formato YYYY-MM-DD."""
    print(f"  📞 Executando ferramenta 'consultar_horarios_disponiveis' para data: {data}")
    response = requests.post(
        "http://localhost:8000/mcp/invoke",
        json={"function_name": "consultar_horarios_disponiveis", "parameters": {"data": data}}
    )
    response.raise_for_status()
    result = response.json().get("result")
    print(f"  📦 Resultado recebido: {result}")
    return result

@tool
def criar_evento(data: str, horario: str, titulo: str) -> dict:
    """Cria um novo evento com data, horário e título."""
    params = {"data": data, "horario": horario, "titulo": titulo}
    print(f"  📞 Executando ferramenta 'criar_evento' com params: {params}")
    response = requests.post(
        "http://localhost:8000/mcp/invoke",
        json={"function_name": "criar_evento", "parameters": params}
    )
    response.raise_for_status()
    result = response.json().get("result")
    print(f"  📦 Resultado recebido: {result}")
    return result

tools = [consultar_horarios_disponiveis, criar_evento]
print("✅ 2 ferramentas LangChain criadas com sucesso!")

# --- Definição do Grafo com LangGraph ---

class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], operator.add]

def call_model(state: AgentState):
    """Nó que invoca o LLM. É o "cérebro" do agente."""
    print("\n---CÉREBRO DO AGENTE (PENSANDO)---")
    response = model.invoke(state["messages"])
    return {"messages": [response]}

def should_continue(state: AgentState) -> str:
    """Decide o próximo passo: chamar uma ferramenta ou finalizar."""
    if not state["messages"][-1].tool_calls:
        return END
    return "action"

# --- Execução Principal ---

if __name__ == "__main__":
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)
    model = llm.bind_tools(tools)

    # --- CONSTRUÇÃO CORRETA E FINAL DO GRAFO ---
    workflow = StateGraph(AgentState)

    workflow.add_node("agent", call_model)
    # ToolNode é a forma moderna de criar um nó que executa ferramentas
    workflow.add_node("action", ToolNode(tools))

    workflow.set_entry_point("agent")

    workflow.add_conditional_edges(
        "agent", should_continue, { "action": "action", END: END }
    )
    
    workflow.add_edge("action", "agent")

    app = workflow.compile()
    print("\n✅ Grafo do agente compilado com sucesso!")

    prompts = [
        "Estou livre na manhã de 29 de setembro de 2025? Por favor, veja os horários.",
        "Pode agendar uma 'Revisão de Projeto' para mim no dia 29/09/2025 às 11:00?",
        "Preciso marcar um 'Café com o time' no mesmo dia, 29/09/2025, às 14:00."
    ]
    
    for prompt in prompts:
        print("\n" + "="*60)
        print(f"💬 Iniciando novo fluxo com o prompt: '{prompt}'")
        print("="*60)
        
        inputs = {"messages": [HumanMessage(content=prompt)]}
        
        # for output in app.stream(inputs, config={"configurable": {"thread_id": "thread-1"}}):
        #     (node_name, node_state), = output.items()
        #     print(f"Executou o nó: '{node_name}'")
        # final_answer = output[node_name]["messages"][-1].content
        
        result = app.invoke(inputs, config={"recursion_limit": 5})
        final_answer = result["messages"][-1].content
        print("\n" + "-"*60)
        print(f"✅ Resposta Final do Agente: {final_answer}")
        print("-" * 60)