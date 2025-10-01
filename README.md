# Agente de IA com Arquitetura MCP, LangGraph e Banco de Dados

Este projeto demonstra a implementação de uma arquitetura **Model Context Protocol (MCP)** pura para um agente de IA. O agente, construído com **LangGraph**, é completamente desacoplado de suas ferramentas, que são expostas por um servidor web **FastAPI**. O servidor, por sua vez, é o único responsável por interagir com um banco de dados **SQLite** local.

O objetivo principal é ilustrar a separação de responsabilidades:

  * **O Agente (`client.py`)** atua como o "cérebro", responsável por raciocinar, conversar com o usuário e consumir ferramentas remotas.
  * **O Servidor (`main.py`)** atua como as "mãos", executando as tarefas e gerenciando o acesso aos dados, sem ter conhecimento do agente.

## Arquitetura do Projeto

O fluxo de comunicação segue o padrão cliente-servidor, mediado pela rede.

```
[ Usuário ] <--> [ Agente LangGraph (client.py) ] <--> [ Rede HTTP ] <--> [ Servidor MCP (main.py) ] <--> [ Banco de Dados (agenda.db) ]
```

## Conceitos Demonstrados

  * **Model Context Protocol (MCP):** Implementação de um servidor de ferramentas e um cliente que as consome via HTTP.
  * **LangGraph:** Orquestração de um agente de IA cíclico e com estado.
  * **FastAPI:** Criação de um servidor web robusto para expor as ferramentas.
  * **SQLite:** Interação com um banco de dados local para persistência de dados.
  * **Descoberta Dinâmica de Ferramentas:** O agente descobre as ferramentas que pode usar em tempo de execução, consultando o servidor.
  * **Agentes de IA (AI Agents):** Construção de um assistente interativo capaz de usar ferramentas para responder perguntas e executar ações.

## Estrutura dos Arquivos

```
/projeto-mcp
|
|-- main.py                # O Servidor de Ferramentas MCP (FastAPI)
|-- client.py              # O Agente de IA (LangGraph)
|-- setup_database.py      # Script para criar e popular o banco de dados
|-- agenda.db              # Arquivo do banco de dados SQLite (criado pelo setup)
|-- requirements.txt       # Dependências do projeto com versões fixas
|-- .env                   # Arquivo para a chave de API do Google
|-- README.md              # Este arquivo
```

## 1\. Configuração do Ambiente

Siga estes passos para preparar seu ambiente de desenvolvimento.

### a. Clone o Repositório

```bash
git clone <url-do-repositorio>
cd projeto-mcp
```

### b. Crie e Ative um Ambiente Virtual

```bash
# Criar
python -m venv venv

# Ativar (Linux/macOS)
source venv/bin/activate
# Ativar (Windows)
.\venv\Scripts\activate
```

### c. Instale as Dependências

Crie um arquivo `requirements.txt` com o conteúdo abaixo e execute o comando de instalação.

**Arquivo `requirements.txt`:**

```txt
# Versões estáveis e compatíveis para o projeto (Outubro 2025)

# Servidor
fastapi==0.111.0
pydantic==2.8.2
uvicorn[standard]==0.30.1

# LangChain e Agente
langchain==0.2.6
langgraph==0.1.1
langchain-core==0.2.19
langchain-google-genai==1.0.6

# Utilitários
python-dotenv==1.0.1
requests==2.32.3
```

**Comando de Instalação:**

```bash
pip install -r requirements.txt
```

### d. Configure a API Key do Gemini

Crie um arquivo `.env` na raiz do projeto e adicione sua chave de API obtida no [Google AI Studio](https://aistudio.google.com/).

**Arquivo `.env`:**

```
GOOGLE_API_KEY="SUA_API_KEY_AQUI"
```

### e. Crie o Banco de Dados

Execute o script de setup uma única vez para criar e popular o arquivo `agenda.db`.

```bash
python setup_database.py
```

## 2\. Como Executar o Projeto

Você precisará de **dois terminais** abertos, ambos com o ambiente virtual ativado.

### Terminal 1: Inicie o Servidor MCP

Este terminal irá rodar a API que serve as ferramentas.

```bash
uvicorn main:app --reload
```

Deixe este terminal rodando.

### Terminal 2: Inicie o Agente Interativo

Este terminal irá rodar o agente que conversa com você e com o servidor.

```bash
python client.py
```

O agente irá carregar, descobrir as ferramentas disponíveis no servidor e então aguardar seu comando.

## Exemplo de Interação

```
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