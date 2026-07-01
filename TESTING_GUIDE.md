# Complete Testing Guide - Travel Supervisor Bot

## Overview

This guide walks you through **4 testing stages** to verify your application is functioning correctly:

1. **Pre-Flight Checks** (Configuration & Dependencies)
2. **Unit Tests** (Component Verification)
3. **Integration Tests** (MCP & LLM Connection)
4. **End-to-End Tests** (Full Bot Functionality)

---

## Stage 1: Pre-Flight Checks ✓

Run these quick checks **before** starting the bot.

### Check 1.1: Virtual Environment Activated

```powershell
# Should show (.venv) prefix in prompt
Get-PSCallStack | Out-Null; $prefix = [Environment]::GetEnvironmentVariable('VIRTUAL_ENV'); 
if ($prefix) { Write-Host "✓ Virtual environment active: $prefix" } 
else { Write-Host "✗ Virtual environment NOT active. Run: .\.venv\Scripts\Activate.ps1" }
```

Expected:
```
✓ Virtual environment active: C:\...\Hackathon-LLM-Assistant\.venv
```

or

Check prompt - should have `(.venv)` prefix:
```
(.venv) PS C:\Users\Rajkishor\...>
```

### Check 1.2: Dependencies Installed

```powershell
pip list | grep -E "langchain|langgraph|openai"
```

Expected (at minimum):
```
langchain                        1.3.11
langchain-core                   1.4.8
langchain-mcp-adapters           0.3.0
langchain-openai                 1.3.3
langgraph                         1.2.6
langgraph-prebuilt               1.1.0
langgraph-supervisor             0.0.31
openai                           2.44.0
```

### Check 1.3: Python Syntax Valid

```powershell
python -m py_compile travel_supervisor_bot.py
python -m py_compile verify_setup.py
```

Expected output:
```
(no output = syntax OK)
```

---

## Stage 2: Configuration & Setup Tests ✓

Run the official verification script:

```powershell
python verify_setup.py
```

### What It Tests:

1. **Imports** - All required libraries can be imported
2. **Environment Variables** - `.env` file has API keys
3. **OpenAI Model** - Connection to OpenAI API works
4. **MCP Client** - Connection to Bright Data MCP server works
5. **Agents Creation** - All 4 agents + supervisor can be created
6. **Error Handling** - Error messages are clear

### Expected Output (If Everything OK):

```
============================================================
         Travel Supervisor Bot - Setup Verification         
============================================================

...

============================================================
                          Summary                           
============================================================
  PASS  Imports
  PASS  Environment Variables
  PASS  OpenAI Model
  PASS  MCP Client
  PASS  Agents Creation
  PASS  Error Handling

  Total: 6/6 tests passed

============================================================
                     ALL TESTS PASSED! ✓                    
        You can now run: python travel_supervisor_bot.py
============================================================
```

### Troubleshooting If Tests Fail:

| Test Failing | Possible Cause | Fix |
|-------------|----------------|-----|
| **Imports** | Dependencies not installed | `pip install -r requirements.txt` |
| **Env Vars** | `.env` missing or wrong format | Create `.env` with valid API keys |
| **OpenAI Model** | Invalid API key or no billing | Check https://platform.openai.com/account/billing |
| **MCP Client** | Invalid Bright Data token or network | Verify token on Bright Data dashboard; check internet |
| **Agents** | Incompatible library versions | Try `pip install --upgrade langgraph langgraph-supervisor` |
| **Error Handling** | Unexpected error | Check terminal output for details |

---

## Stage 3: Unit Tests (Individual Components) ✓

### Test 3.1: Check Environment Loading

```powershell
python -c "
from dotenv import load_dotenv
import os
load_dotenv()
openai = os.getenv('OPENAI_API_KEY')
bright = os.getenv('BRIGHT_DATA_API_TOKEN')
print(f'OPENAI_API_KEY: {openai[:15] + \"...\" if openai else \"NOT SET\"}')
print(f'BRIGHT_DATA_API_TOKEN: {bright[:15] + \"...\" if bright else \"NOT SET\"}')
"
```

### Test 3.2: Check OpenAI Connection

```powershell
python -c "
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
load_dotenv()
model = init_chat_model('openai:gpt-4o-mini', temperature=0.2)
print('✓ OpenAI model initialized:', type(model).__name__)
print('✓ Temperature:', model.temperature if hasattr(model, 'temperature') else 0.2)
"
```

### Test 3.3: Check Agent Creation

```powershell
python -c "
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import create_react_agent
load_dotenv()
model = init_chat_model('openai:gpt-4o-mini', temperature=0.2)
agent = create_react_agent(model=model, tools=[], name='test_agent', prompt='Test')
print('✓ Agent created:', agent)
"
```

---

## Stage 4: Integration & End-to-End Tests ✓

### Test 4.1: Bot Startup

```powershell
# In a terminal, run:
python travel_supervisor_bot.py

# Wait for prompt, should see:
# Travel Supervisor Bot is ready. Type 'exit' or 'quit' to stop.
# You: 

# Then type 'exit' and press Enter
```

### Test 4.2: Demo Mode (No API Keys Needed!)

```powershell
# See example responses without live API calls
python demo_bot.py
```

This shows:
- How queries are routed to agents
- What response format looks like
- Example tables and disclaimers

### Test 4.3: Live Query Test (With API Keys)

Once bot is running:

#### Test 4.3a: Simple Restaurant Query

```
You: Find cheap vegetarian restaurants in Delhi.
```

Expected within 10-30 seconds:
```
Assistant:
[Supervisor routes to restaurant_agent]
**Restaurant Recommendations:**
| Name | Cuisine | Price | Rating |...
```

#### Test 4.3b: Multi-Agent Query

```
You: Plan a weekend trip to Goa with flights and food recommendations.
```

Expected:
```
Assistant:
[Supervisor routes to flight_agent AND restaurant_agent]

**Flight Options**
...

**Restaurant Recommendations**
...
```

#### Test 4.3c: Verification of Disclaimers

For flight query:
```
You: Book a flight from Mumbai to Bangalore.
```

Should include:
```
⚠️ Important: Final booking must be completed on official airline websites...
```

For bus query:
```
You: Find buses from Pune to Mumbai tonight.
```

Should include:
```
⚠️ Important: Please verify your final booking on official booking websites...
```

### Test 4.4: Error Handling

#### Test 4.4a: Missing API Key

Remove `OPENAI_API_KEY` from `.env`, then run:

```powershell
python travel_supervisor_bot.py
```

Expected:
```
[Configuration Error] Missing required environment variable: OPENAI_API_KEY. Please set it in your environment or .env file.
```

#### Test 4.4b: Invalid API Key

Set fake key in `.env`:
```
OPENAI_API_KEY=sk-test-invalid-key
```

Run bot and try query:
```powershell
python travel_supervisor_bot.py
```

Expected error when trying to use bot:
```
[Agent Execution Error] Failed to process request: Invalid API key...
```

#### Test 4.4c: Network Disconnection

Disconnect internet, then run:
```
You: Find restaurants in Mumbai.
```

Expected:
```
[Agent Execution Error] Failed to process request: Connection error...
```

### Test 4.5: Proper Shutdown

In running bot, type:
```
exit
```

or

```
quit
```

Expected:
```
Goodbye!
(bot exits cleanly)
```

---

## Quick Test Matrix

| Test | Command | Expected Result | Pass ✓ |
|------|---------|-----------------|--------|
| Syntax | `python -m py_compile travel_supervisor_bot.py` | No output | |
| Config | `python verify_setup.py` | 6/6 tests pass | |
| Demo | `python demo_bot.py` | Shows 5 example queries | |
| Start | `python travel_supervisor_bot.py` | Shows welcome message | |
| Query | Type: `Find restaurants.` | Returns recommendations | |
| Exit | Type: `exit` | Bot closes cleanly | |

---

## Performance Checklist

### Response Times

- **Bot startup:** Should take 5-15 seconds
- **First query:** 15-30 seconds (includes MCP tool loading)
- **Subsequent queries:** 10-20 seconds
- **Multi-agent query:** 25-45 seconds

### Memory Usage

- **At startup:** ~150-200 MB
- **During query:** May spike to ~300-500 MB
- **Stable state:** ~200-250 MB

Monitor with:
```powershell
# While bot is running in another terminal
Get-Process python | Select-Object ProcessName, WorkingSet
```

### Output Quality

✓ Should include:
- Markdown tables for restaurants/flights/buses
- Source attribution (e.g., "Verified from X platform")
- Booking disclaimers for flights/buses
- Clear agent routing information

✗ Should NOT include:
- Hallucinated data (fake restaurant names without sources)
- Unsafe booking shortcuts
- Generic non-specific results without details

---

## Automated Test Script

To run all tests automatically:

```powershell
Write-Host "1. Checking syntax..."
python -m py_compile travel_supervisor_bot.py; if ($?) { Write-Host "✓ Syntax OK" } else { exit 1 }

Write-Host "`n2. Running setup verification..."
python verify_setup.py; if ($LASTEXITCODE -eq 0) { Write-Host "✓ Setup OK" } else { exit 1 }

Write-Host "`n3. Running demo..."
python demo_bot.py > $null; if ($?) { Write-Host "✓ Demo OK" } else { exit 1 }

Write-Host "`n✓ ALL PRE-FLIGHT CHECKS PASSED!"
Write-Host "Ready to run: python travel_supervisor_bot.py"
```

Save as `run_tests.ps1`, then:
```powershell
.\run_tests.ps1
```

---

## Success Criteria

Your Travel Supervisor Bot is **functioning correctly** when:

- ✓ All 6 tests in `verify_setup.py` pass
- ✓ Bot starts without errors
- ✓ Bot accepts user input
- ✓ Queries route to appropriate agent(s)
- ✓ Responses include structured tables/lists
- ✓ Responses include source attribution
- ✓ Flight/bus responses include booking disclaimers
- ✓ Bot exits cleanly with `exit`/`quit`

---

## Support & Debugging

### Enable Debug Logging

```powershell
$env:PYTHONUNBUFFERED='1'
python -u travel_supervisor_bot.py
```

### Check Logs

All errors print to terminal. Look for lines starting with:
- `[Configuration Error]`
- `[MCP Loading Error]`
- `[Agent Execution Error]`

### Get More Info

See detailed troubleshooting in:
- `SETUP_AND_TEST.md` - Detailed setup guide
- `QUICK_START.md` - Quick reference
- `README.md` - Project overview

---

## Summary

| Stage | Tests | File | Time |
|-------|-------|------|------|
| 1 | Pre-flight checks | None | 2 min |
| 2 | Config & setup | `verify_setup.py` | 5 min |
| 3 | Unit tests | Python CLI | 3 min |
| 4 | Integration/E2E | `demo_bot.py` + `travel_supervisor_bot.py` | 10-20 min |

**Total Time:** ~30 minutes to fully test

Good luck! 
