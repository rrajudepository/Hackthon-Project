# Setup & Testing Guide for Travel Supervisor Bot

## Part 1: Install Dependencies

### Step 1: Create Virtual Environment

```powershell
cd C:\Users\Rajkishor\Documents\Naggaro_Problem_Set\Hackathon-LLM-Assistant
python -m venv .venv
```

### Step 2: Activate Virtual Environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install All Dependencies

```powershell
pip install -r requirements.txt
```

This will install:
- langchain
- langchain-openai
- langchain-mcp-adapters
- langgraph
- langgraph-supervisor
- python-dotenv
- mcp (~1.28.0)
- openai (~2.44.0)
- And all transitive dependencies

---

## Part 2: Configure API Keys

### Step 1: Copy `.env.example` to `.env`

```powershell
Copy-Item .env.example .env
```

### Step 2: Add Your API Keys

Edit `.env` with your favorite editor (Notepad, VSCode, etc.):

```powershell
notepad .env
```

**Required values:**
- `OPENAI_API_KEY`: Get from https://platform.openai.com/api-keys
- `BRIGHT_DATA_API_TOKEN`: Get from Bright Data dashboard

Example `.env`:
```dotenv
OPENAI_API_KEY=sk-proj-123abc...xyz
BRIGHT_DATA_API_TOKEN=eyJhbGciOiJIUzI1NiIsInR5c...
```

---

## Part 3: Quick Verification (Before Running)

### Check 1: Syntax & Import Validation

```powershell
python -m py_compile travel_supervisor_bot.py
```

If no error appears, syntax is valid.

### Check 2: Verify .env is Readable

```powershell
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('✓ OPENAI_API_KEY:', 'SET' if os.getenv('OPENAI_API_KEY') else 'MISSING'); print('✓ BRIGHT_DATA_API_TOKEN:', 'SET' if os.getenv('BRIGHT_DATA_API_TOKEN') else 'MISSING')"
```

Expected output:
```
✓ OPENAI_API_KEY: SET
✓ BRIGHT_DATA_API_TOKEN: SET
```

### Check 3: Run Unit/Integration Tests

```powershell
python verify_setup.py
```

This will test:
- Environment variables are loaded
- OpenAI model initializes
- MCP client can be instantiated
- Agent creation succeeds
- Error handling works

---

## Part 4: Run the Application

### Start the Bot

```powershell
python travel_supervisor_bot.py
```

Expected startup:
```
Travel Supervisor Bot is ready. Type 'exit' or 'quit' to stop.

You: 
```

### Test with Example Queries

#### Test 1: Single-Agent Request (Restaurant)

```
You: Find vegetarian restaurants in Bangalore under INR 700 with good ratings.
```

Expected: The supervisor routes to `restaurant_agent`, which searches for matching restaurants and returns a markdown table.

#### Test 2: Multi-Agent Request

```
You: Plan a 2-day Mumbai trip with food, attractions and travel options.
```

Expected: The supervisor calls `attractions_agent`, `restaurant_agent`, and potentially `flight_agent` or `bus_agent` to combine results.

#### Test 3: Flight Query

```
You: Find flights from Delhi to Goa next weekend, economy class, under ₹15,000.
```

Expected: The supervisor routes to `flight_agent`, which includes booking disclaimer.

#### Test 4: Bus Query

```
You: Compare bus options from Pune to Mumbai for tomorrow morning, budget operators.
```

Expected: The supervisor routes to `bus_agent`, which includes verification disclaimer.

#### Test 5: Attractions Query

```
You: What are the top attractions in Jaipur? Include timings, ticket prices, and nearby food options.
```

Expected: The supervisor routes to `attractions_agent`.

### Stop the Bot

Type:
```
exit
```

or

```
quit
```

---

## Part 5: Troubleshooting

### Error: `ModuleNotFoundError: No module named 'langchain'`

**Fix:** Activate virtual environment and reinstall:
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Error: `Missing required environment variable: OPENAI_API_KEY`

**Fix:** 
1. Verify `.env` file exists in the project root
2. Check `.env` has correct format:
   ```dotenv
   OPENAI_API_KEY=sk-...
   BRIGHT_DATA_API_TOKEN=eyJ...
   ```

3. No quotes around values

### Error: `Could not connect to Bright Data MCP server`

**Possible causes:**
- Invalid `BRIGHT_DATA_API_TOKEN`
- Network issue (check internet connection)
- Bright Data server temporarily down

**Fix:**
- Verify token is correct on Bright Data dashboard
- Check network connectivity: `ping 8.8.8.8`
- Try again in a few minutes

### Error: `Failed to initialize OpenAI model`

**Possible causes:**
- Invalid `OPENAI_API_KEY`
- API key doesn't have sufficient quota/permissions

**Fix:**
- Verify key from https://platform.openai.com/api-keys
- Check account has active billing
- Regenerate key if unsure

### Query Returns Generic/Incomplete Response

**Possible causes:**
- MCP tools aren't loading properly
- Live data unavailable for the query

**Fix:**
- Check error logs in terminal
- Run `verify_setup.py` and check MCP section
- Try a more specific query with full details (date, location, budget, etc.)

---

## Part 6: Debug Mode (Optional)

To see detailed logs:

```powershell
$env:PYTHONUNBUFFERED=1; python -u travel_supervisor_bot.py
```

This prevents output buffering and shows real-time logs.

---

## Part 7: Summary Checklist

- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created and populated with API keys
- [ ] `python -m py_compile travel_supervisor_bot.py` passes
- [ ] `verify_setup.py` passes all checks
- [ ] Bot starts with `python travel_supervisor_bot.py`
- [ ] Test queries work and return results
- [ ] Bot exits cleanly with `exit` or `quit`
