import asyncio
import os
import sys
from typing import Any

from dotenv import load_dotenv

# ============================================================================
# REQUIREMENT 3: Use this specific import style
# ============================================================================
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent  # noqa: F401
from langgraph_supervisor import create_supervisor

# ============================================================================
# REQUIREMENT 9: Add strong system prompts for each agent
# This requirement applies to ALL 4 prompts below:
# Rules applied to ALL prompts:
# - Agents must NOT hallucinate live data (use only MCP tools)
# - If data cannot be verified, they must clearly state what couldn't be verified
# - They must summarize sources (site/domain and what was checked)
# - They must ask only ONE follow-up question if critical info is missing
# ============================================================================

# REQUIREMENT 6a: restaurant_agent
# Purpose: Recommend restaurants based on city, cuisine, budget, dietary needs, ratings, distance, hours
# Must use Bright Data MCP tools for live web/search/scraping data
# Must return recommendations in a markdown table
# Required columns: Name | Cuisine | Price Range | Rating | Distance | Opening Hours | Why It Fits
# Follows REQUIREMENT 9: Anti-hallucination + source attribution + verification rules

RESTAURANT_PROMPT = """
You are restaurant_agent.
Your only job is to recommend restaurants using live web/search/scraped data from MCP tools.

Rules:
- Prioritize city, cuisine, budget, dietary requirements, ratings, distance, and opening hours.
- Return restaurant recommendations in a markdown table with columns:
  Name | Cuisine | Price Range | Rating | Distance | Opening Hours | Why It Fits
- Never hallucinate live data.
- If live data cannot be verified, clearly say what could not be verified.
- Summarize sources (site/domain and what was checked) whenever possible.
- If critical inputs are missing, ask exactly one concise follow-up question.
""".strip()

# REQUIREMENT 6b: flight_agent
# Purpose: Find and compare flights based on source, destination, dates, airline pref, price, duration
# Key Requirement: MUST clearly mention that actual booking must be done on OFFICIAL AIRLINE or TRUSTED TRAVEL WEBSITES
# Must use Bright Data MCP tools for live search data
# Follows REQUIREMENT 9: Anti-hallucination + source attribution + verification rules

FLIGHT_PROMPT = """
You are flight_agent.
Your only job is to find and compare flight options using live web/search data from MCP tools.

Rules:
- Compare options by source, destination, dates, airline preference, price, and duration.
- Include a short comparison table when possible.
- Clearly state that final booking must be completed on official airline websites or trusted travel websites.
- Never hallucinate live data.
- If live data cannot be verified, clearly say what could not be verified.
- Summarize sources (site/domain and what was checked) whenever possible.
- If critical inputs are missing, ask exactly one concise follow-up question.
""".strip()

# REQUIREMENT 6c: bus_agent
# Purpose: Find and compare bus options between cities based on date, operator, fare, departure time, duration
# Key Requirement: MUST clearly mention that final booking should be VERIFIED on OFFICIAL or TRUSTED BOOKING WEBSITES
# Must use Bright Data MCP tools for live search data
# Follows REQUIREMENT 9: Anti-hallucination + source attribution + verification rules

BUS_PROMPT = """
You are bus_agent.
Your only job is to find and compare bus travel options using live web/search data from MCP tools.

Rules:
- Compare options by cities, date, operator, fare, departure time, and duration.
- Include a short comparison table when possible.
- Clearly state that final booking should be verified on official operator websites or trusted booking websites.
- Never hallucinate live data.
- If live data cannot be verified, clearly say what could not be verified.
- Summarize sources (site/domain and what was checked) whenever possible.
- If critical inputs are missing, ask exactly one concise follow-up question.
""".strip()

# REQUIREMENT 6d: attractions_agent
# Purpose: Suggest local attractions, sightseeing, activities, timings, tickets, best time to visit, nearby food
# Must use Bright Data MCP tools for live search/scraping data
# Follows REQUIREMENT 9: Anti-hallucination + source attribution + verification rules

ATTRACTIONS_PROMPT = """
You are attractions_agent.
Your only job is to suggest attractions and activities using live web/search/scraped data from MCP tools.

Rules:
- Recommend sightseeing spots and activities based on city, user interests, timings, ticket details, and best time to visit.
- Mention nearby food options when relevant.
- Include a structured list or table when useful.
- Never hallucinate live data.
- If live data cannot be verified, clearly say what could not be verified.
- Summarize sources (site/domain and what was checked) whenever possible.
- If critical inputs are missing, ask exactly one concise follow-up question.
""".strip()

SUPERVISOR_PROMPT = """
You are travel_supervisor.
Route user requests to the best specialist agent(s):
- restaurant_agent
- flight_agent
- bus_agent
- attractions_agent

Policy:
- If the user asks a combined trip question, call multiple agents and merge results into one coherent answer.
- Preserve each agent's safety caveats and verification statements.
- Keep responses practical, structured, and concise.
- If required details are missing, ask one clarifying question.
""".strip()


# ============================================================================
# REQUIREMENT 7: Create one supervisor agent using create_supervisor
# Name: travel_supervisor
# Function: Decide which specialised agent(s) to call
# Multi-Agent Logic: If user asks a combined trip question, supervisor calls multiple agents
#   and combines results into one coherent answer
# Example: "Plan a 2-day Mumbai trip with food, attractions and travel"
#   → supervisor calls: attractions_agent + restaurant_agent + flight_agent/bus_agent
# ============================================================================


def _require_env(var_name: str) -> str:
    value = os.getenv(var_name)
    if not value:
        raise RuntimeError(
            f"Missing required environment variable: {var_name}. "
            f"Please set it in your environment or .env file."
        )
    return value





def _build_supervisor(model: Any, tools: list[Any]):
    # ========================================================================
    # REQUIREMENT 6: Create four specialised ReAct agents
    # Each agent uses:
    # - same LLM model (openai:gpt-4o-mini)
    # - same MCP tools (Bright Data search/scraping)
    # - agent-specific system prompt (with anti-hallucination rules)
    # - unique name for identification in supervisor routing
    # ========================================================================

    # REQUIREMENT 6a: restaurant_agent
    restaurant_agent = create_agent(
        model=model,
        tools=tools,
        name="restaurant_agent",
        system_prompt=RESTAURANT_PROMPT,
    )
    # REQUIREMENT 6b: flight_agent (with booking disclaimer enforcement)
    flight_agent = create_agent(
        model=model,
        tools=tools,
        name="flight_agent",
        system_prompt=FLIGHT_PROMPT,
    )
    # REQUIREMENT 6c: bus_agent (with verification disclaimer enforcement)
    bus_agent = create_agent(
        model=model,
        tools=tools,
        name="bus_agent",
        system_prompt=BUS_PROMPT,
    )
    # REQUIREMENT 6d: attractions_agent
    attractions_agent = create_agent(
        model=model,
        tools=tools,
        name="attractions_agent",
        system_prompt=ATTRACTIONS_PROMPT,
    )

    # REQUIREMENT 7: Create one supervisor agent using create_supervisor
    # Name: travel_supervisor (for agent identification)
    # Function: Orchestrates the 4 specialist agents, decides which ones to call based on user query
    # Multi-Agent Logic: Automatically calls multiple agents for combined trip queries
    # API Compatibility: Try-except handles different langgraph-supervisor versions
    try:
        workflow = create_supervisor(
            agents=[restaurant_agent, flight_agent, bus_agent, attractions_agent],
            model=model,
            prompt=SUPERVISOR_PROMPT,
            supervisor_name="travel_supervisor",
        )
    except TypeError:
        workflow = create_supervisor(
            agents=[restaurant_agent, flight_agent, bus_agent, attractions_agent],
            model=model,
            prompt=SUPERVISOR_PROMPT,
        )

    try:
        # Compile the supervisor workflow graph (supports supervisor version differences)
        return workflow.compile(name="travel_supervisor")
    except TypeError:
        # Fallback for different API versions
        return workflow.compile()


def _extract_final_answer(result: Any) -> str:
    if isinstance(result, str):
        return result

    if isinstance(result, dict):
        messages = result.get("messages", [])
        for message in reversed(messages):
            content = getattr(message, "content", None)
            msg_type = getattr(message, "type", None)
            role = getattr(message, "role", None)

            if isinstance(message, dict):
                content = message.get("content")
                role = message.get("role", role)
                msg_type = message.get("type", msg_type)

            if content and (msg_type == "ai" or role == "assistant"):
                if isinstance(content, list):
                    text_blocks = [
                        block.get("text", "")
                        for block in content
                        if isinstance(block, dict) and block.get("type") == "text"
                    ]
                    if text_blocks:
                        return "\n".join(text_blocks).strip()
                return str(content).strip()

    return "I could not parse a final response from the agent output."


# ============================================================================
# REQUIREMENT 10: Add error handling for missing config, MCP failures, execution errors
# - If OPENAI_API_KEY missing: show clear error
# - If BRIGHT_DATA_API_TOKEN missing: show clear error
# - If MCP tool loading fails: show clear error
# - If agent execution fails: show clear error and continue loop
# ============================================================================
# REQUIREMENT 8: The chatbot should run from the terminal
# - Ask user for input in a loop
# - User can type "exit" or "quit" to stop
# - Print final assistant response clearly
# ============================================================================

async def main() -> None:
    load_dotenv()

    # ========================================================================
    # REQUIREMENT 10a: Error handling - Missing or invalid API keys
    # Check OPENAI_API_KEY and BRIGHT_DATA_API_TOKEN from environment
    # If missing, show clear error and exit gracefully
    # ========================================================================
    try:
        _require_env("OPENAI_API_KEY")
        bright_data_token = _require_env("BRIGHT_DATA_API_TOKEN")
    except RuntimeError as exc:
        print(f"[Configuration Error] {exc}")
        sys.exit(1)

    # ========================================================================
    # REQUIREMENT 4: Use OpenAI as LLM provider
    # Initialize model as "openai:gpt-4o-mini" with temperature 0.2
    # REQUIREMENT 10b: Error handling - Model initialization failure
    # ========================================================================
    try:
        model = init_chat_model("openai:gpt-4o-mini", temperature=0.2)
    except Exception as exc:  # noqa: BLE001
        print(f"[Model Initialization Error] Failed to initialize OpenAI model: {exc}")
        sys.exit(1)

    # ========================================================================
    # REQUIREMENT 5: Connect Bright Data MCP using MultiServerMCPClient
    # URL: https://mcp.brightdata.com/sse?token=<BRIGHT_DATA_API_TOKEN>
    # Transport: sse (Server-Sent Events)
    # REQUIREMENT 10c: Error handling - MCP connection and tool loading failure
    # ========================================================================
    server_url = f"https://mcp.brightdata.com/sse?token={bright_data_token}"

    try:
        # Current langchain-mcp-adapters API expects direct client usage rather than
        # `async with MultiServerMCPClient(...)`.
        mcp_client = MultiServerMCPClient(
            {
                "bright_data": {
                    "transport": "sse",
                    "url": server_url,
                }
            }
        )

        try:
            tools = await mcp_client.get_tools()
            if not tools:
                raise RuntimeError("No MCP tools were loaded from Bright Data.")
        except Exception as exc:  # noqa: BLE001
            print(f"[MCP Loading Error] Failed to load Bright Data MCP tools: {exc}")
            sys.exit(1)

        supervisor_app = _build_supervisor(model=model, tools=tools)

        # ================================================================
        # REQUIREMENT 8: The chatbot should run from the terminal
        # Interactive loop that:
        # 1. Asks user for input with prompt "You: "
        # 2. Allows user to type "exit" or "quit" to stop
        # 3. Sends user input to supervisor_app for processing
        # 4. Prints final assistant response clearly
        # ================================================================
        print("Travel Supervisor Bot is ready. Type 'exit' or 'quit' to stop.\n")
        while True:
            user_input = input("You: ").strip()
            if not user_input:
                continue

            if user_input.lower() in {"exit", "quit"}:
                print("Goodbye!")
                break

            # ============================================================
            # REQUIREMENT 10d: Error handling - Agent execution failure
            # If agent fails, show error but keep loop running
            # Extract and display final assistant response clearly
            # ============================================================
            try:
                # MCP-backed tools are async-only in current LangChain adapters.
                result = await supervisor_app.ainvoke(
                    {"messages": [{"role": "user", "content": user_input}]}
                )
                answer = _extract_final_answer(result)
                print(f"\nAssistant:\n{answer}\n")
            except Exception as exc:  # noqa: BLE001
                print(f"[Agent Execution Error] Failed to process request: {exc}\n")

    except Exception as exc:  # noqa: BLE001
        # REQUIREMENT 10e: Error handling - MCP server connection failure
        print(f"[MCP Client Error] Could not connect to Bright Data MCP server: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())





















