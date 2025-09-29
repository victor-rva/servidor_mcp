# Agente de IA com Ferramentas MCP, LangChain e LangGraph

Este projeto demonstra a criação e orquestração de um agente de IA autônomo que utiliza ferramentas externas através do **Model Context Protocol (MCP)**. A lógica do agente é construída com **LangChain** e orquestrada de forma robusta e observável usando **LangGraph**, com o poder de raciocínio do modelo **Google Gemini**.

O cenário de exemplo é um "Assistente de Calendário" que pode consultar horários livres e criar eventos, interagindo com um servidor de ferramentas local.

## Conceitos e Tecnologias Demonstradas

  * **Model Context Protocol (MCP):** Um padrão para que sistemas de IA descubram e interajam com ferramentas externas de forma padronizada.
  * **LangChain:** Um framework para desenvolver aplicações potencializadas por modelos de linguagem, facilitando a criação de "chains" e a integração com ferramentas.
  * **LangGraph:** Uma extensão do LangChain para construir agentes como grafos de estados, permitindo ciclos, lógica condicional e maior controle sobre o fluxo de execução.
  * **Google Gemini API:** Utilizado como o "cérebro" do agente para interpretar os prompts do usuário e decidir quais ferramentas utilizar.
  * **Agentes de IA Autônomos (AI Agents):** Demonstração do padrão "Reasoning and Acting" (Raciocinar e Agir), onde o LLM raciocina sobre um problema e utiliza ferramentas para agir no mundo digital.

## Estrutura do Projeto

```
/projeto-agente-mcp
|
|-- .env                   # Arquivo para sua chave de API do Google
|-- main.py                # O servidor de ferramentas MCP (FastAPI)
|-- client_gemini.py       # Cliente 1: Exemplo manual com a API Gemini
|-- agent_langgraph.py     # Cliente 2: Agente robusto com LangChain/LangGraph (RECOMENDADO)
|-- requirements.txt       # Dependências do projeto
|-- README.md              # Este arquivo
```

## Setup e Instalação

Siga os passos abaixo para configurar e executar o projeto.

### 1\. Clonar o Repositório

```bash
git clone <url-do-seu-repositorio>
cd projeto-agente-mcp
```

### 2\. Criar um Ambiente Virtual e Instalar Dependências

É uma boa prática usar um ambiente virtual para isolar as dependências do projeto.

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar o ambiente (Linux/macOS)
source venv/bin/activate
# Ativar o ambiente (Windows)
.\venv\Scripts\activate

# Instalar as bibliotecas a partir do requirements.txt
pip install -r requirements.txt
```

**Conteúdo do `requirements.txt`:**

```
fastapi
uvicorn[standard]
langchain
langgraph
langchain_google_genai
python-dotenv
requests
pydantic
```

### 3\. Configurar a API Key do Gemini

a. Obtenha sua API Key gratuita no [Google AI Studio](https://aistudio.google.com/).

b. Crie um arquivo chamado `.env` na raiz do projeto.

c. Adicione sua chave ao arquivo da seguinte forma:

```
GOOGLE_API_KEY="COLE_SUA_API_KEY_AQUI"
```

## Como Executar o Projeto

Você precisará de dois terminais abertos simultaneamente: um para o servidor de ferramentas e outro para o agente.

### Terminal 1: Iniciar o Servidor MCP

Este terminal irá rodar a nossa API de ferramentas de calendário.

```bash
uvicorn main:app --reload
```

Você deverá ver uma mensagem indicando que o servidor está rodando em `http://127.0.0.1:8000`. Deixe este terminal aberto.

### Terminal 2: Executar o Agente LangGraph

Este é o cliente principal que contém a lógica do agente.

```bash
python agent_langgraph.py
```

O agente irá executar uma série de prompts pré-definidos, e você verá o log de seu "raciocínio": decidindo qual ferramenta chamar, executando-a e formulando uma resposta final.

## Como Funciona

### O Servidor MCP (`main.py`)

  * É uma simples API construída com **FastAPI**.
  * Ele expõe três endpoints que seguem a especificação do MCP:
    1.  `/.well-known/mcp.json`: O **manifesto**, que descreve o serviço e aponta para a lista de funções.
    2.  `/mcp/functions`: Descreve em detalhes cada ferramenta disponível (nome, descrição, parâmetros).
    3.  `/mcp/invoke`: O endpoint que efetivamente executa a função solicitada pelo agente.

### O Agente LangGraph (`agent_langgraph.py`)

  * **Descoberta:** Ao iniciar, o agente primeiro consulta o servidor MCP para descobrir dinamicamente quais ferramentas estão disponíveis.
  * **Grafo de Estados:** A lógica é modelada como um grafo com dois nós principais:
      * **`agent` (Cérebro):** Este nó chama o Gemini com a conversa atual e a lista de ferramentas. O Gemini decide se deve responder diretamente ou usar uma ferramenta.
      * **`action` (Mãos):** Se o Gemini decide usar uma ferramenta, este nó é ativado. Ele executa a chamada para o servidor MCP e obtém o resultado.
  * **Ciclo de Execução:** O fluxo é um ciclo: o **cérebro** (`agent`) pensa, as **mãos** (`action`) agem, e o resultado da ação volta para o **cérebro** para o próximo passo de raciocínio, até que a tarefa seja concluída.

### Exemplo de Saída do Agente

```
============================================================
💬 Iniciando novo fluxo com o prompt: 'Pode agendar uma 'Revisão de Projeto' para mim no dia 15/10/2025 às 11:00?'
============================================================

---CÉREBRO DO AGENTE---
Executou o nó: 'agent'

---MÃOS DO AGENTE---
  📞 Executando chamada MCP para 'criar_evento' com params: {'data': '2025-10-15', 'horario': '11:00', 'titulo': 'Revisão de Projeto'}
  📦 Resultado da ferramenta recebido: {'status': 'sucesso', 'evento_id': 'evt_2025-10-15_11:00'}
Executou o nó: 'action'

---CÉREBRO DO AGENTE---
Executou o nó: 'agent'

------------------------------------------------------------
✅ Resposta Final do Agente: Evento "Revisão de Projeto" agendado para 15/10/2025 às 11:00 com sucesso. O ID do evento é evt_2025-10-15_11:00.
------------------------------------------------------------
```

## Nota Sobre Segurança

Este projeto é uma demonstração de funcionalidade. Em um ambiente de produção, agentes autônomos que interagem com ferramentas externas introduzem vetores de ataque, como a **Injeção de Prompt Indireta**. É crucial implementar salvaguardas como:

  * **Permissões granulares** para as ferramentas.
  * **Sanitização** de dados obtidos de fontes externas.
  * **Passos de confirmação** com o usuário para ações críticas.
