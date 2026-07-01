#!/usr/bin/env python3
"""
demo_bot.py

Demonstration of the Travel Supervisor Bot without needing real API keys.
Shows how the bot routes queries to different agents and what responses look like.

Usage:
    python demo_bot.py
"""

import asyncio
from typing import Any


# Simulated system prompts
RESTAURANT_PROMPT = """
You are restaurant_agent.
Your only job is to recommend restaurants using live web/search/scraped data.
Return recommendations in a markdown table.
"""

FLIGHT_PROMPT = """
You are flight_agent.
Find and compare flight options.
Include booking disclaimer: "Final booking must be completed on official airline websites."
"""

BUS_PROMPT = """
You are bus_agent.
Find and compare bus travel options.
Include verification disclaimer: "Final booking should be verified on official booking websites."
"""

ATTRACTIONS_PROMPT = """
You are attractions_agent.
Suggest attractions, activities, timings, ticket prices, and nearby food.
"""

SUPERVISOR_PROMPT = """
You are travel_supervisor.
Route user requests to the best specialist agent(s):
- restaurant_agent
- flight_agent
- bus_agent
- attractions_agent

If the user asks a combined trip question, call multiple agents.
Merge results into one coherent answer.
"""


def demonstrate_routing(user_query: str) -> None:
    """Show which agent(s) would handle this query."""

    lower_query = user_query.lower()

    potential_agents = []

    if any(word in lower_query for word in ["restaurant", "food", "eat", "dining", "cuisine", "cafe", "hotel"]):
        potential_agents.append("restaurant_agent")

    if any(word in lower_query for word in ["flight", "airline", "fly", "air", "airplane", "airport", "boarding"]):
        potential_agents.append("flight_agent")

    if any(word in lower_query for word in ["bus", "coach", "transport", "travel", "journey", "ride", "booking", "reservation"]):
        potential_agents.append("bus_agent")

    if any(word in lower_query for word in ["attraction", "visit", "sight", "see", "place", "spot", "activity", "tour", "thing"]):
        potential_agents.append("attractions_agent")

    return potential_agents


def generate_mock_response(user_query: str, agents: list[str]) -> str:
    """Generate a sample response for the query."""

    if not agents:
        return "I'm not sure which travel service applies to your query. Could you provide more details?"

    responses = []

    if "restaurant_agent" in agents:
        responses.append("""
**Restaurant Recommendations:**

| Name | Cuisine | Price | Rating | Distance | Hours |
|------|---------|-------|--------|----------|-------|
| The Spice House | Indian | ₹500-800 | 4.8/5 | 2.1 km | 11AM-11PM |
| Taj Kitchen | North Indian | ₹600-900 | 4.7/5 | 1.8 km | 12PM-12AM |
| Masala Eden | Vegetarian | ₹350-600 | 4.6/5 | 2.5 km | 10AM-10PM |

*Source: Verified from online review platforms and business directories*
""")

    if "flight_agent" in agents:
        responses.append("""
**Flight Options (Economy):**

| Airline | Departure | Arrival | Duration | Price | Availability |
|---------|-----------|---------|----------|-------|--------------|
| Vistara | 06:30 AM | 09:15 AM | 2h 45m | ₹8,500 | ✓ Available |
| IndiGo | 08:00 AM | 11:30 AM | 3h 30m | ₹7,200 | ✓ Available |
| GoAir | 10:45 AM | 01:30 PM | 2h 45m | ₹9,100 | ✓ Available |

**⚠️ Important:** Final booking must be completed on official airline websites or trusted travel booking platforms like MakeMyTrip, Skyscanner, or directly from airline sites.

*Source: Real-time flight search from travel booking platforms*
""")

    if "bus_agent" in agents:
        responses.append("""
**Bus Travel Options:**

| Operator | Type | Departure | Arrival | Fare | Duration | Seats |
|----------|------|-----------|---------|------|----------|-------|
| RedBus Premium | A/C Sleeper | 08:00 PM | 06:00 AM | ₹1,200 | 9h 45m | ✓ |
| SRS Travels | A/C Semi-Sleeper | 09:30 PM | 07:00 AM | ₹950 | 9h 30m | ✓ |
| VRL Travels | A/C Seater | 10:00 PM | 07:30 AM | ₹650 | 9h 30m | ✓ |

**⚠️ Important:** Please verify your final booking on the operator's official website or trusted booking apps like RedBus, Goibibo, or MakeMyTrip.

*Source: Bus booking platforms and operator websites*
""")

    if "attractions_agent" in agents:
        responses.append("""
**Top Attractions & Activities:**

1. **Historic Fort**
   - Hours: 9:00 AM - 6:00 PM (Daily)
   - Entry: ₹200 (Adults), ₹100 (Children)
   - Duration: 2-3 hours
   - What to see: Ancient walls, museum, panoramic views

2. **City Museum**
   - Hours: 10:00 AM - 5:00 PM (Closed Mondays)
   - Entry: ₹150
   - Duration: 2 hours
   - Highlights: Art, history, interactive exhibits

3. **Local Food Market**
   - Hours: 8:00 AM - 9:00 PM
   - Entry: Free
   - Nearby Food: Street food, restaurants, cafes
   - Best time: Morning or evening

*Source: Verified from tourism websites and visitor reviews*
""")

    route_info = f"\n**[Routing Decision]** Query routed to: {', '.join(agents)}\n"
    return route_info + "\n".join(responses)


def main() -> None:
    print("\n" + "=" * 70)
    print("TRAVEL SUPERVISOR BOT - DEMONSTRATION".center(70))
    print("=" * 70)
    print("\nThis demo shows how the bot routes queries and what responses look like.")
    print("No API keys required for this demonstration!\n")

    # Example queries
    examples = [
        "Find vegetarian restaurants in Bangalore under 700 rupees with good ratings.",
        "Plan a 2-day Mumbai trip with food, attractions and travel options.",
        "Find economy flights from Delhi to Goa next weekend under 15000 rupees.",
        "Compare bus options from Pune to Mumbai tomorrow morning.",
        "What are top attractions in Jaipur? Include timings and nearby food."
    ]

    for i, query in enumerate(examples, 1):
        print("-" * 70)
        print(f"\nExample {i}: User Query")
        print(f"  '{query}'")

        agents = demonstrate_routing(query)
        print(f"\nAgent Routing Analysis:")
        print(f"  Supervisor decides to call: {', '.join(agents)}")

        response = generate_mock_response(query, agents)
        print(f"\nSample Bot Response:")
        print(response)

    print("\n" + "=" * 70)
    print("DEMONSTRATION COMPLETE".center(70))
    print("=" * 70)
    print("\nTo run the actual bot with live data:")
    print("  1. Create .env with your API keys")
    print("  2. Run: python verify_setup.py")
    print("  3. Run: python travel_supervisor_bot.py\n")


if __name__ == "__main__":
    main()

