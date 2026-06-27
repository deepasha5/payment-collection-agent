# Payment Collection AI Agent

A conversational AI agent that handles end-to-end payment collection — account lookup, identity verification, and card payment processing — over a multi-turn chat interface.

---

## Project Structure

```
.
├── agent.py            # Main agent — tracks conversation state, handles all flow logic
├── api_client.py       # API wrapper — handles calls to lookup-account and process-payment
├── llm_extractor.py    # NLU layer — extracts structured entities from free-form user input
├── main.py             # Interactive CLI to talk to the agent manually
├── eval.py             # Automated batch script - comment out whichever test to run
├── requirements.txt    # Python dependencies
└── README.md
```

---


## Setup

### 1. Install Dependencies

```bash
pip install groq pydantic
```

### 2. Set Your Groq API Key

**Mac / Linux:**
```bash
export GROQ_API_KEY=your_actual_groq_api_key_here
```

**Windows (Command Prompt):**
```cmd
set GROQ_API_KEY=your_actual_groq_api_key_here
```

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY="your_actual_groq_api_key_here"
```

Get a free API key at [console.groq.com](https://console.groq.com).

---

## Running

### Talk to the Agent Manually

```bash
python main.py
```

Type messages as a real user would. Type `exit` to quit.

### Run Automated Test Scenarios

```bash
python eval.py
```

Please comment out whatever test case you wish to run.Running them all together might result is latency due to limited number of queries to llm.

---

## Agent Interface

The agent exposes a single method:

```python
from agent import Agent

agent = Agent()
response = agent.next("Hi")
# → { "message": "Hello! Could you please share your account ID?" }
```

Each call to `next()` is one conversation turn. All state is maintained internally — no setup needed between calls.

---
