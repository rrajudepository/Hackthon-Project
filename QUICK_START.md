# QUICK START GUIDE - Travel Supervisor Bot

## ⚡ 5-Minute Setup

### Step 1: Open PowerShell and Navigate to Project

```powershell
cd C:\Users\Rajkishor\Documents\Naggaro_Problem_Set\Hackathon-LLM-Assistant
```

### Step 2: Create Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```powershell
pip install -r requirements.txt
```

(Takes ~2-3 minutes)

### Step 4: Create `.env` File

```powershell
Copy-Item .env.example .env
notepad .env
```

Add your API keys:
```dotenv
OPENAI_API_KEY=sk-proj-xxxxx...
BRIGHT_DATA_API_TOKEN=eyJ...
```

**Get API Keys:**
- OpenAI: https://platform.openai.com/api-keys
- Bright Data: https://brightdata.com/dashboard/account

### Step 5: Verify Setup

```powershell
python verify_setup.py
```

Expected output:
```
✓ Imports
✓ Environment Variables
✓ OpenAI Model
✓ MCP Client
✓ Agents Creation
✓ Error Handling

Total: 6/6 tests passed

ALL TESTS PASSED! ✓
```

### Step 6: Run the Bot

```powershell
python travel_supervisor_bot.py
```

Expected startup:
```
Travel Supervisor Bot is ready. Type 'exit' or 'quit' to stop.

You: 
```

---

##  Test Commands to Try

### Test 1: Restaurant Recommendations

```
You: Find vegetarian restaurants in Bangalore under 700 rupees with good ratings.
```

**Expected Behavior:**
- Supervisor routes to `restaurant_agent`
- Returns markdown table with Name, Cuisine, Price, Rating, Distance, Hours

---

### Test 2: Multi-Agent Trip Planning

```
You: Plan a 2-day Mumbai trip with food, attractions and travel options.
```

**Expected Behavior:**
- Supervisor calls multiple agents:
  - `attractions_agent` → tourist sites, timings, tickets
  - `restaurant_agent` → dining recommendations
  - `flight_agent` or `bus_agent` → transport options
- Results are combined into one comprehensive plan

---

### Test 3: Flight Search

```
You: Find economy flights from Delhi to Goa next weekend under 15000 rupees.
```

**Expected Behavior:**
- Supervisor routes to `flight_agent`
- Includes booking disclaimer
- Returns comparison table

---

### Test 4: Bus Options

```
You: Compare bus options from Pune to Mumbai tomorrow morning, budget operators.
```

**Expected Behavior:**
- Supervisor routes to `bus_agent`
- Includes verification disclaimer
- Returns departure times, fares, operators

---

### Test 5: Attractions & Activities

```
You: What are top attractions in Jaipur? Include timings, ticket prices, and nearby food.
```

**Expected Behavior:**
- Supervisor routes to `attractions_agent`
- Lists attractions with hours, entry fees, nearby restaurants

---

## ❌ Common Errors & Fixes

### Error: `ModuleNotFoundError: No module named 'langchain'`

**Cause:** Virtual environment not activated

**Fix:**
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Check prompt shows `(.venv)` at start:
```powershell
(.venv) PS C:\...>
```

---

### Error: `Missing required environment variable: OPENAI_API_KEY`

**Cause:** `.env` file missing or incorrect format

**Fix:**
```powershell
Copy-Item .env.example .env
# Edit .env and add your real API keys
```

Verify with:
```powershell
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print(os.getenv('OPENAI_API_KEY'))"
```

Should show your key (starts with `sk-...`)

---

### Error: `Could not connect to Bright Data MCP server`

**Cause:** Invalid token or network issue

**Fix:**
1. Verify token on Bright Data dashboard
2. Check internet: `ping 8.8.8.8`
3. Try again in 2-3 minutes

---

### Error: `Failed to initialize OpenAI model`

**Cause:** Invalid API key or no billing

**Fix:**
1. Regenerate key: https://platform.openai.com/api-keys
2. Add billing: https://platform.openai.com/account/billing/overview
3. Verify key has no spaces/quotes

---

### Bot Starts but Returns No Results

**Cause:** MCP tools not loading or data unavailable

**Fix:**
1. Run `python verify_setup.py` and check MCP Client section
2. Try simpler, more specific query
3. Include specific details: location, date, budget, etc.

---

##  How to Check If It's Working

### Check 1: Imports OK?

```powershell
python -m py_compile travel_supervisor_bot.py
```

No output = ✓ Good

---

### Check 2: Config OK?

```powershell
python -c "from dotenv import load_dotenv; import os; load_dotenv(); ok=os.getenv('OPENAI_API_KEY') and os.getenv('BRIGHT_DATA_API_TOKEN'); print('✓ Config OK!' if ok else '✗ Missing env vars')"
```

---

### Check 3: Full Verification

```powershell
python verify_setup.py
```

All 6 tests should pass ✓

---

### Check 4: Bot Starting Up

```powershell
python travel_supervisor_bot.py
```

Should show:
```
Travel Supervisor Bot is ready. Type 'exit' or 'quit' to stop.

You: 
```

---

### Check 5: Try a Simple Query

Type and press Enter:
```
You: What are the top restaurants in New York?
```

- If bot responds with food suggestions → ✓ Working!
- If bot says data unavailable → Check API keys and MCP client
- If error → Check error messages and SETUP_AND_TEST.md

---

##  Expected Workflow Diagram

```
User Input
    ↓
[travel_supervisor] (decides which agent to use)
    ↓
    ├→ [restaurant_agent] 
    ├→ [flight_agent]
    ├→ [bus_agent]
    └→ [attractions_agent]
    ↓
[Bright Data MCP Tools] (live web search/scraping)
    ↓
Agent Returns Results (table/list with sources)
    ↓
Supervisor Combines Results (if multiple agents)
    ↓
User Sees Final Answer
```

---

##  Project Structure

```
Hackathon-LLM-Assistant/
├── travel_supervisor_bot.py      # Main bot (run this!)
├── verify_setup.py                # Setup validation (run first!)
├── requirements.txt               # Dependencies
├── .env.example                   # Template for .env
├── .env                           # Your API keys (create this!)
├── README.md                      # Basic info
├── SETUP_AND_TEST.md              # Detailed setup guide
└── QUICK_START.md                 # This file!
```

---

##  Ready?

```powershell
# Activate
.\.venv\Scripts\Activate.ps1

# Verify
python verify_setup.py

# Run
python travel_supervisor_bot.py

# Test (examples above)
# Exit: type 'exit' or 'quit'
```

Good luck! 
