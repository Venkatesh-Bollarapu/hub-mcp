# hub-mcp

An agent that answers questions about the RGUKT Basar student portal
(`hub.rgukt.ac.in`) in natural language — attendance, exam results, monthly-test
marks, academic profile and outpass — built on the **Model Context Protocol
(MCP)** and a **LangGraph** chat host.

> ⚠️ **Work in progress.** The core tools and the chat loop work end to end.
> Several features are still being built (see [Roadmap](#roadmap)).

## How it works

```
┌─────────────┐   cookie    ┌──────────────────┐   stores    ┌─────────────┐
│  Browser    │ ──────────► │  connect_server  │ ──────────► │ cookies.json │
│  extension  │  (per user) │  (FastAPI)       │             └─────────────┘
└─────────────┘             └──────────────────┘                    ▲
                                                                    │ reads
┌─────────────┐   tools     ┌──────────────────┐   HTTP + cookie    │
│  host_bot   │ ──────────► │   server.py      │ ───────────────────┘
│ (LangGraph) │  (MCP/stdio)│   (FastMCP)      │ ──► hub.rgukt.ac.in
└─────────────┘             └──────────────────┘     (scrapes pages)
```

- **`server.py`** — the MCP server (FastMCP). Exposes tools: `attendance_summary`,
  `get_subjects`, `get_marks`, `get_mt_marks`, `get_academic_details`,
  `get_outpass_options`, `apply_outpass`. Each tool fetches the relevant Hub page
  with the stored session cookie and parses it with BeautifulSoup.
- **`connect_server.py`** — a small FastAPI backend that receives each user's
  `hub_session` cookie from the browser extension, identifies the user, and
  stores it for the MCP server to use.
- **`hub-extension/`** — a Manifest V3 Chrome extension that reads the user's
  `hub_session` cookie after they log in normally and posts it to the backend
  (no password handling, no CAPTCHA bypass).
- **`host_bot.py`** — a LangGraph agent that loads the MCP tools and lets you chat
  with the portal. Uses a Groq-hosted model and streams responses.

## Setup

```bash
# 1. Python env
python3 -m venv venv && source venv/bin/activate
pip install -U "langchain[mcp]" langgraph langchain-groq fastmcp \
               fastapi uvicorn requests beautifulsoup4

# 2. Secrets (never commit these)
echo "GROQ_API_KEY=your_key_here" > .env

# 3. Run the cookie backend
uvicorn connect_server:app --reload --port 8000

# 4. Load hub-extension/ in Chrome (chrome://extensions → Developer mode →
#    Load unpacked), log in to the Hub once so the cookie is captured.

# 5. Chat
python3 host_bot.py
```

## Usage

```
User: get my dbms marks
User: what are my mt1 marks
User: get my attendance in operating systems
```

The bot resolves a subject name/alias to its term, fetches the right page, and
answers from the parsed data.

## Roadmap

- [ ] Exam-hall / seating allocation tool (`get_exam_hall`)
- [ ] Outpass flow: real end-to-end submission test + nicer confirmation UX
- [ ] `term=` convenience on `get_marks` / `get_mt_marks` (as `attendance_summary` has)
- [ ] Multi-user routing in the bot (one backend, many students)
- [ ] Better streaming UX (reasoning spinner, typewriter)
- [ ] Tests

## Responsible use

This project accesses **your own** student account and data. It does not bypass
authentication or CAPTCHAs — it reuses a session you created by logging in
normally. Check your institution's acceptable-use terms before running scripted
access, and never commit cookies, tokens or API keys.
