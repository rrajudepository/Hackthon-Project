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

- The bot avoids hallucinating live data and states when information cannot be verified.
- Agents summarize sources when possible.
- Flight and bus results include a reminder to complete/verify booking on official or trusted websites.

