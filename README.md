# Travel Supervisor Bot (LangGraph + MCP)

A production-style terminal chatbot for travel planning using:

- LangChain
- LangGraph
- LangGraph Supervisor
- OpenAI (`openai:gpt-4o-mini`)
- Bright Data MCP (live web/search/scraping tools)

The bot includes four specialized ReAct agents and one supervisor:

- `restaurant_agent`
- `flight_agent`
- `bus_agent`
- `attractions_agent`
- `travel_supervisor`

## 1) Install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2) Configure environment variables

Create a `.env` file in the project root (copy from `.env.example`):

```powershell
Copy-Item .env.example .env
```

Then edit `.env` and set values:

```dotenv
OPENAI_API_KEY=your_openai_api_key_here
BRIGHT_DATA_API_TOKEN=your_bright_data_api_token_here
```

## 3) Run the bot

```powershell
python travel_supervisor_bot.py
```

Type your query at the prompt. Use `exit` or `quit` to stop.

## 4) Example prompts

- `Plan a 2-day Mumbai trip with food, attractions and travel options.`
- `Find vegetarian restaurants in Bangalore under INR 700 with good ratings.`
- `Compare flights from Delhi to Goa next weekend.`
- `Find bus options from Pune to Mumbai tomorrow morning.`
- `Suggest attractions in Jaipur with timings, ticket prices, and nearby food.`

## Notes
## Travel Supervisor Bot (LangGraph + MCP + OpenAI)

A production-style multi-agent travel planning assistant that runs in terminal and provides live, web-grounded recommendations for:
- Restaurants
- Flights
- Buses
- Tourist attractions

It combines **LLM reasoning** with **real-time web data tools** so responses are useful, current, and less hallucinated.

---

## What Problem This Solves

Traditional travel chatbots either:
1. Generate generic answers from model memory (can be stale), or  
2. Depend on a single narrow API.

This project solves that by using:
- **Specialized agents** for each travel domain
- A **supervisor agent** to route requests intelligently
- **MCP tools** for live web search/scraping
- **OpenAI GPT model** for reasoning, summarization, and coordination

---

## Core Concepts Used

### 1) LLM-Oriented Multi-Agent Design
The bot uses a **supervisor pattern** where one orchestrator delegates tasks to domain experts:
- `restaurant_agent`
- `flight_agent`
- `bus_agent`
- `attractions_agent`
- `travel_supervisor` (orchestrator)

This enables better modularity, cleaner prompts, and scalable behavior for complex multi-part queries.

### 2) OpenAI API Integration
The system initializes OpenAI chat model as:
- **Model:** `gpt-4o-mini`
- **Temperature:** `0.2` (more factual/consistent behavior)

OpenAI is used for:
- Intent understanding
- Agent routing support
- Structured response generation
- Consolidation of multi-agent outputs

### 3) MCP (Model Context Protocol) Integration
The bot uses Bright Data MCP over SSE transport:
- MCP endpoint pattern: `https://mcp.brightdata.com/sse?token=...`
- Tools are fetched dynamically and injected into agents

Why MCP matters:
- Gives LLM agents controlled tool access to real-time web data
- Reduces hallucination risk by grounding outputs in retrieved sources
- Enables up-to-date travel suggestions

### 4) LangGraph + LangChain Orchestration
- **LangChain:** model/tool abstraction + agent construction
- **LangGraph:** supervisor workflow + stateful multi-agent execution
- **ReAct-style behavior:** reasoning + tool usage loop for each specialist agent

---

## Functional Capabilities

### Restaurant Planning
- Finds restaurants by city/cuisine/budget/preferences
- Considers ratings, distance, open hours
- Returns markdown-friendly comparison output

### Flight Assistance
- Compares routes, timing, airline preference, basic cost trade-offs
- Includes booking safety disclaimer for official/trusted booking completion

### Bus Assistance
- Compares inter-city bus options (operator, timing, fares)
- Includes operator/booking verification disclaimer

### Attractions Discovery
- Suggests top places to visit with practical details
- Supports itinerary-style outputs with nearby relevance

### Complex Trip Requests
For prompts like “Plan a 2-day trip in Mumbai”, the supervisor can coordinate multiple agents and produce a merged plan.

---

## Technical Architecture

```text
User Query
   |
   v
Travel Supervisor (LangGraph)
   |-------------------------------|
   |               |               |
   v               v               v
Restaurant      Flight           Bus         Attractions Agents
Agent           Agent            Agent       Agent
   \               |               |           /
    \--------------|---------------|----------/
                   v
       Bright Data MCP Tools (live web/search/scrape)
                   |
                   v
            Aggregated Final Response
- The bot avoids hallucinating live data and states when information cannot be verified.
- Agents summarize sources when possible.
- Flight and bus results include a reminder to complete/verify booking on official or trusted websites.

