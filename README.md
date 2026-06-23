# 🛒 RefundAgent — AI Customer Support Agent

An intelligent, multi-agent refund processing system for e-commerce built with **CrewAI**, **FastAPI**, **React**, and **Web Speech API**. The agent autonomously validates refund requests against a strict policy, reasons through edge cases, and communicates decisions via text or voice — with full real-time reasoning logs visible in an admin dashboard.

---

## ✨ Features

- 🤖 **Multi-Agent Pipeline** — Three specialized CrewAI agents (CRM Lookup → Policy Checker → Decision Maker) work in sequence to process every refund request
- 📋 **Strict Policy Enforcement** — Agent enforces a real refund policy document with no hallucinated exceptions
- 🗣️ **Voice Interface** — Speak your refund request using the browser's built-in Web Speech API (no external API needed)
- 📊 **Admin Dashboard** — Real-time reasoning logs stream via WebSocket, showing every tool call and agent decision as it happens
- 🗄️ **Mock CRM** — 15 pre-seeded customer profiles covering every policy scenario (approve, deny, escalate, partial)
- ⚠️ **Edge Case Handling** — Flagged customers, missing packaging, premium member windows, non-refundable categories all handled correctly

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     CREWAI PIPELINE                     │
│                                                         │
│  Customer Message (text or voice)                       │
│         │                                               │
│         ▼                                               │
│  🕵️  CRM Agent          ← lookup_customer()             │
│         │                                               │
│         ▼                                               │
│  📋  Policy Agent       ← check_policy()                │
│         │                                               │
│         ▼                                               │
│  ⚖️   Decision Agent    ← approve_refund()              │
│                           deny_refund()                 │
│         │                                               │
│         ▼                                               │
│  WebSocket → Admin Dashboard (real-time logs)           │
│  Web Speech API → Voice Response (browser native)       │
└─────────────────────────────────────────────────────────┘
```

---

## 🎙️ Voice Pipeline

```
Browser mic → Web Speech API (SpeechRecognition)
    → Text sent to FastAPI /api/chat
    → CrewAI agent processes text
    → Response text returned
    → Web Speech API (SpeechSynthesis) speaks response
    → No external API needed — 100% browser native
```

---

## 🗂️ Project Structure

```
refund-agent/
├── backend/
│   ├── main.py                   # FastAPI app + WebSocket server
│   ├── requirements.txt
│   ├── .env                      # API keys (git-ignored)
│   ├── venv/                     # Python virtual environment (git-ignored)
│   ├── agents/
│   │   ├── crew.py               # CrewAI crew definition
│   │   ├── agents.py             # Agent roles and personas
│   │   └── tasks.py              # Task definitions per agent
│   ├── tools/
│   │   ├── crm_tool.py           # lookup_customer()
│   │   ├── policy_tool.py        # check_policy()
│   │   └── refund_tool.py        # approve_refund() / deny_refund()
│   ├── data/
│   │   ├── models.py             # SQLAlchemy ORM models
│   │   ├── seed.py               # DB seeder — 15 customer profiles
│   │   ├── refund_policy.md      # Strict refund policy document
│   │   └── crm.db                # SQLite database (git-ignored)
│   └── voice/
│       ├── stt.py                # Web Speech API handler
│       └── tts.py                # Web Speech Synthesis handler
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.jsx     # Customer chat UI
│   │   │   ├── VoiceRecorder.jsx     # Mic + Web Speech API
│   │   │   ├── AdminDashboard.jsx    # Real-time reasoning log panel
│   │   │   └── LogPanel.jsx          # Tool call trace viewer
│   │   ├── hooks/
│   │   │   └── useWebSocket.js       # WebSocket connection hook
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── tailwind.config.js
│   └── package.json
│
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or 3.11
- Node.js 18+
- Only **one** API key needed: Groq (free, no credit card)

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/refund-agent.git
cd refund-agent
```

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate.bat

# Upgrade pip first (important on Windows)
python -m pip install --upgrade pip setuptools wheel

# Install dependencies
pip install -r requirements.txt

# Create your environment file
# Note: this repository does not include .env.example
# Create backend/.env manually with your Groq API key:
echo GROQ_API_KEY=your_groq_key_here > .env

# Seed the database with 15 customer profiles
python -m data.seed

# Start the FastAPI server from the repo root
cd ..
uvicorn backend.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the React dev server
npm run dev
```

The app will be available at `http://localhost:5173`

---

## 🔑 Environment Variables

Create a `backend/.env` file — **only one key needed:**

```env
# LLM — Get free key at https://console.groq.com (no credit card)
GROQ_API_KEY=your_groq_key_here
```

> The repository does not include a `.env.example` file, so create `backend/.env` manually.

No other keys are required. Voice runs entirely in the browser for free.

---

## 🛠️ Tech Stack

| Layer | Technology | Cost |
|-------|-----------|------|
| Agent Framework | CrewAI | Free |
| LLM | Groq — LLaMA 3 | Free |
| Backend | FastAPI + Python | Free |
| Database | SQLite + SQLAlchemy | Free |
| Real-time logs | WebSockets | Free |
| Frontend | React + Vite + Tailwind CSS | Free |
| Voice STT | Web Speech API (browser native) | Free |
| Voice TTS | Web Speech Synthesis (browser native) | Free |

**Total API cost: $0**

---

## 🧪 Test Scenarios

The database is pre-seeded with 15 customers covering every policy branch:

| # | Customer | Scenario | Expected Decision |
|---|----------|----------|------------------|
| 1 | Priya Sharma | Damaged item, within 30-day window | ✅ APPROVE |
| 2 | Arjun Mehta | Outside 30-day return window | ❌ DENY |
| 3 | Sneha Kapoor | Digital software license | ❌ DENY |
| 4 | Rohan Verma | Premium member, day 40 (within 45d) | ✅ APPROVE |
| 5 | Ananya Iyer | Wrong item received | ✅ APPROVE |
| 6 | Vikram Nair | Found cheaper elsewhere | ❌ DENY |
| 7 | Deepa Krishnan | 4+ refunds — flagged account | ⚠️ ESCALATE |
| 8 | Rahul Desai | Item never arrived | ✅ APPROVE |
| 9 | Kavitha Ramesh | Valid reason, missing packaging | ⚠️ PARTIAL (50%) |
| 10 | Amit Joshi | Personalized / custom item | ❌ DENY |
| 11 | Sunita Patel | Hygiene product (earbuds), used | ❌ DENY |
| 12 | Nikhil Bose | Duplicate order within 48h | ✅ APPROVE |
| 13 | Meera Nambiar | Gift recipient unhappy | ❌ DENY |
| 14 | Suresh Gupta | Significantly not as described | ✅ APPROVE |
| 15 | Lakshmi Venkat | Perishable goods | ❌ DENY |

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/chat` | Send a text message to the agent |
| `GET` | `/api/customers` | List all CRM customers |
| `GET` | `/api/customers/{id}` | Get single customer profile |
| `GET` | `/api/refunds` | List all refund requests for the admin dashboard |
| `WS` | `/ws/logs` | WebSocket stream for agent reasoning logs |

---

## 📌 Known Limitations & Future Work

- Voice uses browser Web Speech API — requires Chrome for best compatibility
- CRM is mock SQLite — production would use PostgreSQL
- No authentication on admin dashboard — production would add JWT auth
- Agent reasoning could be improved with memory across sessions
- Could upgrade LLM to Claude claude-sonnet-4-6 or GPT-4o with a paid key for better reasoning

---

## 📄 License

MIT License — see `LICENSE` for details.