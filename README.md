# AI Agent with MCP Architecture, LangGraph, and SQLite

This project demonstrates a **Model Context Protocol (MCP)**-style client-server architecture for an AI agent. The agent, built with **LangGraph** and **Google Gemini**, is decoupled from its tools, which are exposed by a **FastAPI** web server. The server is solely responsible for interacting with a local **SQLite** database.

The main goal is to illustrate separation of concerns:

* **The Agent (`client.py`)** acts as the "brain," reasoning, conversing with the user, and invoking remote tools over HTTP.
* **The Server (`main.py`)** acts as the "hands," executing tasks and managing database access without knowing anything about the agent.

## Project Architecture

Communication follows a client-server pattern over HTTP:

```text
[ User ] <--> [ LangGraph Agent (client.py) ] <--> [ HTTP ] <--> [ MCP Server (main.py) ] <--> [ SQLite DB (agenda.db) ]
```

## Key Concepts

* **Model Context Protocol (MCP) Pattern:** A tool server exposing metadata and invocation endpoints, consumed by a remote client over HTTP.
* **LangGraph:** Orchestration of a stateful, cyclic AI agent with tool calling.
* **FastAPI:** Lightweight HTTP API server exposing calendar and database tools.
* **SQLite:** Local relational database for storing scheduled events, with read-only enforcement for ad-hoc `SELECT` queries.
* **Tool-Calling AI Agents:** Interactive assistant capable of querying and creating calendar events.

## Project Structure

```text
servidor_mcp/
├── main.py             # MCP tool server (FastAPI)
├── client.py           # Interactive AI agent (LangGraph + Gemini)
├── setup_database.py   # Script to create and seed the SQLite database
├── requirements.txt    # Pinned Python dependencies
├── .env.example        # Environment variable template
└── README.md           # Project documentation
```

> Note: `agenda.db` and `.env` are generated/configured locally and excluded from version control.

## 1. Environment Setup

### a. Clone the Repository

```bash
git clone https://github.com/victor-rva/servidor_mcp.git
cd servidor_mcp
```

### b. Create and Activate a Virtual Environment

```bash
# Create
python -m venv venv

# Activate (Linux/macOS)
source venv/bin/activate

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1
```

### c. Install Dependencies

```bash
pip install -r requirements.txt
```

### d. Configure the Gemini API Key

Copy `.env.example` to `.env` and add your API key from [Google AI Studio](https://aistudio.google.com/):

```env
GOOGLE_API_KEY="YOUR_GOOGLE_API_KEY_HERE"
```

### e. Initialize the Database

Run the setup script once to create and seed `agenda.db`:

```bash
python setup_database.py
```

## 2. Running the Project

You will need **two terminals**, both with the virtual environment activated.

### Terminal 1: Start the MCP Server

```bash
uvicorn main:app --reload
```

Keep this terminal running (listens on `http://127.0.0.1:8000`).

### Terminal 2: Start the Interactive Agent

```bash
python client.py
```

## Example Interaction

```text
✅ Agente interativo (MCP) pronto. Digite 'sair' para terminar.

Você: Quais são meus compromissos para o dia 29 de setembro de 2025?

---CÉREBRO DO AGENTE (PENSANDO)---
Executou o nó: 'agent'
  📞 Enviando chamada MCP para 'executar_query_sql' com params: {'query': "SELECT horario, titulo FROM eventos WHERE data = '2025-09-29'"}
  📦 Resultado recebido do servidor: [('09:00', 'Reunião Kick-off'), ('14:00', 'Café com o time')]
Executou o nó: 'action'

---CÉREBRO DO AGENTE (PENSANDO)---
Executou o nó: 'agent'

------------------------------------------------------------
🤖 Agente: Seus compromissos para 29 de setembro de 2025 são:
- Reunião Kick-off às 09:00
- Café com o time às 14:00
------------------------------------------------------------

Você: agende um evento para mim no mesmo dia as 11:00. O titulo é 'Daily Sync'.

---CÉREBRO DO AGENTE (PENSANDO)---
Executou o nó: 'agent'
  📞 Enviando chamada MCP para 'criar_evento' com params: {'data': '2025-09-29', 'horario': '11:00', 'titulo': 'Daily Sync', 'descricao': None}
  📦 Resultado recebido do servidor: {'status': 'sucesso', 'evento_id': 5}
Executou o nó: 'action'

---CÉREBRO DO AGENTE (PENSANDO)---
Executou o nó: 'agent'

------------------------------------------------------------
🤖 Agente: Evento 'Daily Sync' agendado com sucesso para 29/09/2025 às 11:00. O ID do evento é 5.
------------------------------------------------------------
```
