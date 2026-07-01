#!/usr/bin/env python3
"""
verify_setup.py

Comprehensive verification script to test the Travel Supervisor Bot setup.
Run this before running travel_supervisor_bot.py to ensure all dependencies and config are correct.

Usage:
    python verify_setup.py
"""

import os
import sys
import asyncio
from typing import Tuple

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
CHECKMARK = "✓"
CROSS = "✗"


def print_header(text: str) -> None:
    print(f"\n{BLUE}{'='*60}")
    print(f"{text}".center(60))
    print(f"{'='*60}{RESET}")


def print_pass(text: str) -> None:
    print(f"{GREEN}{CHECKMARK} {text}{RESET}")


def print_fail(text: str) -> None:
    print(f"{RED}{CROSS} {text}{RESET}")


def print_warn(text: str) -> None:
    print(f"{YELLOW}⚠ {text}{RESET}")


def test_imports() -> Tuple[bool, str]:
    print_header("Test 1: Checking Required Imports")
    failed = []

    try:
        from dotenv import load_dotenv
        print_pass("dotenv imported successfully")
    except ImportError as e:
        print_fail(f"dotenv import failed: {e}")
        failed.append("dotenv")

    try:
        from langchain.chat_models import init_chat_model
        print_pass("langchain.chat_models.init_chat_model imported successfully")
    except ImportError as e:
        print_fail(f"langchain.chat_models import failed: {e}")
        failed.append("langchain")

    try:
        from langchain_openai import ChatOpenAI
        print_pass("langchain_openai.ChatOpenAI imported successfully")
    except ImportError as e:
        print_fail(f"langchain_openai import failed: {e}")
        failed.append("langchain-openai")

    try:
        from langchain_mcp_adapters.client import MultiServerMCPClient
        print_pass("langchain_mcp_adapters.client.MultiServerMCPClient imported successfully")
    except ImportError as e:
        print_fail(f"langchain_mcp_adapters import failed: {e}")
        failed.append("langchain-mcp-adapters")

    try:
        from langgraph.prebuilt import create_react_agent
        print_pass("langgraph.prebuilt.create_react_agent imported successfully")
    except ImportError as e:
        print_fail(f"langgraph.prebuilt import failed: {e}")
        failed.append("langgraph")

    try:
        from langgraph_supervisor import create_supervisor
        print_pass("langgraph_supervisor.create_supervisor imported successfully")
    except ImportError as e:
        print_fail(f"langgraph_supervisor import failed: {e}")
        failed.append("langgraph-supervisor")

    if failed:
        return False, f"Failed to import: {', '.join(failed)}"

    print_pass("All imports successful!")
    return True, ""


def test_env_vars() -> Tuple[bool, str]:
    print_header("Test 2: Checking Environment Variables")

    from dotenv import load_dotenv
    load_dotenv()

    openai_key = os.getenv("OPENAI_API_KEY")
    bright_data_token = os.getenv("BRIGHT_DATA_API_TOKEN")

    if openai_key:
        masked_key = openai_key[:10] + "..." + openai_key[-4:] if len(openai_key) > 14 else "***"
        print_pass(f"OPENAI_API_KEY is set: {masked_key}")
    else:
        print_fail("OPENAI_API_KEY is not set (required)")
        print_warn("  → Create a .env file with: OPENAI_API_KEY=sk-...")
        return False, "Missing OPENAI_API_KEY"

    if bright_data_token:
        masked_token = bright_data_token[:10] + "..." + bright_data_token[-4:] if len(bright_data_token) > 14 else "***"
        print_pass(f"BRIGHT_DATA_API_TOKEN is set: {masked_token}")
    else:
        print_fail("BRIGHT_DATA_API_TOKEN is not set (required)")
        print_warn("  → Add to .env: BRIGHT_DATA_API_TOKEN=eyJ...")
        return False, "Missing BRIGHT_DATA_API_TOKEN"

    print_pass("All required environment variables are set!")
    return True, ""


def test_openai_model() -> Tuple[bool, str]:
    print_header("Test 3: Testing OpenAI Model Initialization")

    from dotenv import load_dotenv
    load_dotenv()

    try:
        from langchain.chat_models import init_chat_model
        model = init_chat_model("openai:gpt-4o-mini", temperature=0.2)
        print_pass(f"OpenAI model initialized: {type(model).__name__}")
        return True, ""
    except Exception as e:
        print_fail(f"Failed to initialize OpenAI model: {e}")
        print_warn("  → Check if OPENAI_API_KEY is valid and account has billing")
        return False, str(e)


async def test_mcp_client() -> Tuple[bool, str]:
    print_header("Test 4: Testing MCP Client Connection")

    from dotenv import load_dotenv
    load_dotenv()

    bright_data_token = os.getenv("BRIGHT_DATA_API_TOKEN")
    server_url = f"https://mcp.brightdata.com/sse?token={bright_data_token}"

    try:
        from langchain_mcp_adapters.client import MultiServerMCPClient

        # Current langchain-mcp-adapters versions expect direct client usage.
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
            tool_count = len(tools) if tools else 0
            print_pass(f"MCP client connected and loaded {tool_count} tools")
            if tool_count > 0:
                print(f"  Tools: {', '.join([getattr(t, 'name', str(t))[:30] for t in tools[:5]])}")
                if tool_count > 5:
                    print(f"  ... and {tool_count - 5} more")
            return True, ""
        except Exception as e:
            print_fail(f"Failed to load MCP tools: {e}")
            return False, str(e)

    except Exception as e:
        print_fail(f"Failed to connect to MCP server: {e}")
        print_warn("  → Check if BRIGHT_DATA_API_TOKEN is valid")
        print_warn("  → Check internet connectivity")
        return False, str(e)


def test_agents_creation() -> Tuple[bool, str]:
    print_header("Test 5: Testing Agent Creation")

    from dotenv import load_dotenv
    load_dotenv()

    try:
        from langchain.chat_models import init_chat_model
        from langgraph.prebuilt import create_react_agent
        from langgraph_supervisor import create_supervisor

        model = init_chat_model("openai:gpt-4o-mini", temperature=0.2)

        # Create dummy tools list for testing
        dummy_tools = []

        # Test agent creation
        try:
            agent1 = create_react_agent(
                model=model,
                tools=dummy_tools,
                name="restaurant_agent",
                prompt="You are restaurant_agent.",
            )
            print_pass("restaurant_agent created successfully")
        except Exception as e:
            print_fail(f"Failed to create restaurant_agent: {e}")
            return False, str(e)

        try:
            agent2 = create_react_agent(
                model=model,
                tools=dummy_tools,
                name="flight_agent",
                prompt="You are flight_agent.",
            )
            print_pass("flight_agent created successfully")
        except Exception as e:
            print_fail(f"Failed to create flight_agent: {e}")
            return False, str(e)

        try:
            agent3 = create_react_agent(
                model=model,
                tools=dummy_tools,
                name="bus_agent",
                prompt="You are bus_agent.",
            )
            print_pass("bus_agent created successfully")
        except Exception as e:
            print_fail(f"Failed to create bus_agent: {e}")
            return False, str(e)

        try:
            agent4 = create_react_agent(
                model=model,
                tools=dummy_tools,
                name="attractions_agent",
                prompt="You are attractions_agent.",
            )
            print_pass("attractions_agent created successfully")
        except Exception as e:
            print_fail(f"Failed to create attractions_agent: {e}")
            return False, str(e)

        # Test supervisor creation
        try:
            supervisor = create_supervisor(
                agents=[agent1, agent2, agent3, agent4],
                model=model,
                prompt="You are the supervisor.",
                supervisor_name="travel_supervisor",
            )
            print_pass("Supervisor created successfully")
        except TypeError:
            # Try alternate API
            try:
                supervisor = create_supervisor(
                    agents=[agent1, agent2, agent3, agent4],
                    model=model,
                    prompt="You are the supervisor.",
                )
                print_pass("Supervisor created successfully (alternate API)")
            except Exception as e:
                print_fail(f"Failed to create supervisor: {e}")
                return False, str(e)

        print_pass("All agents and supervisor created successfully!")
        return True, ""

    except Exception as e:
        print_fail(f"Unexpected error during agent creation: {e}")
        return False, str(e)


def test_error_handling() -> Tuple[bool, str]:
    print_header("Test 6: Testing Error Handling")

    # Test missing env var handling
    try:
        original_key = os.getenv("OPENAI_API_KEY")
        os.environ.pop("OPENAI_API_KEY", None)

        def _require_env(var_name: str) -> str:
            value = os.getenv(var_name)
            if not value:
                raise RuntimeError(f"Missing required environment variable: {var_name}")
            return value

        try:
            _require_env("OPENAI_API_KEY")
            print_fail("Error handling for missing env vars did not work")
            return False, "Error handling test failed"
        except RuntimeError as e:
            print_pass(f"Error handling works: {e}")

        # Restore
        if original_key:
            os.environ["OPENAI_API_KEY"] = original_key

        print_pass("All error handling tests passed!")
        return True, ""

    except Exception as e:
        print_fail(f"Error handling test failed: {e}")
        return False, str(e)


async def run_all_tests() -> None:
    print(f"\n{BLUE}{'='*60}")
    print("Travel Supervisor Bot - Setup Verification".center(60))
    print(f"{'='*60}{RESET}")

    results = []

    # Test 1: Imports
    passed, error = test_imports()
    results.append(("Imports", passed, error))

    # Test 2: Environment Variables
    passed, error = test_env_vars()
    results.append(("Environment Variables", passed, error))

    # Test 3: OpenAI Model (only if env vars are set)
    if results[1][1]:  # Only run if env vars test passed
        passed, error = test_openai_model()
        results.append(("OpenAI Model", passed, error))

        # Test 4: MCP Client (only if env vars are set)
        passed, error = await test_mcp_client()
        results.append(("MCP Client", passed, error))

        # Test 5: Agents Creation
        passed, error = test_agents_creation()
        results.append(("Agents Creation", passed, error))

    # Test 6: Error Handling
    passed, error = test_error_handling()
    results.append(("Error Handling", passed, error))

    # Summary
    print_header("Summary")
    passed_count = sum(1 for _, p, _ in results if p)
    total_count = len(results)

    for name, passed, error in results:
        status = f"{GREEN}PASS{RESET}" if passed else f"{RED}FAIL{RESET}"
        print(f"  {status}  {name}")
        if error and not passed:
            print(f"       Error: {error}")

    print(f"\n  Total: {passed_count}/{total_count} tests passed\n")

    if passed_count == total_count:
        print(f"{GREEN}{'='*60}")
        print("ALL TESTS PASSED! ✓".center(60))
        print("You can now run: python travel_supervisor_bot.py".center(60))
        print(f"{'='*60}{RESET}\n")
        sys.exit(0)
    else:
        print(f"{RED}{'='*60}")
        print("SOME TESTS FAILED".center(60))
        print("Please fix the issues above and try again.".center(60))
        print(f"{'='*60}{RESET}\n")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(run_all_tests())

