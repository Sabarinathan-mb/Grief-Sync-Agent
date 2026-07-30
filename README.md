# 🕊️ GriefSync AI — Autonomous Agent Suite

> **"Compassionate guidance when families need it most"**

GriefSync AI is an autonomous multi-agent platform designed to help grieving Indian families navigate the complex legal paperwork, official document applications, banking closures, insurance claims, government pensions, funeral logistics, and emotional support following the demise of a loved one.

---

## 🚀 Getting Started

### 1. Prerequisites
- **Python 3.10+**
- **Node.js 18+** & `npm`
- **Groq API Key** (Free key at [console.groq.com](https://console.groq.com))

---

### 2. Backend Setup (FastAPI)

```bash
# Clone the repository
git clone https://github.com/Sabarinathan-mb/Grief-Sync-Agent.git
cd Grief-Sync-Agent

# Install Python dependencies
pip install -r requirements.txt

# Create .env file with your Groq API Key
echo GROQ_API_KEY=gsk_your_groq_api_key_here > .env

# Run FastAPI backend server (Port 8000)
python -m uvicorn server:app --host 0.0.0.0 --port 8000
```

---

### 3. Frontend Setup (React + Vite)

```bash
cd frontend

# Install Node dependencies
npm install

# Start Vite React dev server (Port 5173 with proxy to 8000)
npm run dev
```

Open **http://localhost:5173** in your browser.

---

## 🤖 Specialized Agents

| # | Agent | Purpose |
|---|-------|---------|
| 1 | 📋 **DocIntell Agent** | Autonomous Legal Dependency Graph, Death & Legal Heir Certificates |
| 2 | 🏦 **Bank Process** | Account Intimation Letters, Fund Transfer & FD Claims |
| 3 | 🛡️ **Insurance Steps** | LIC, PMJJBY, Term Plan Claims & Intimation PDF Auto-Generation |
| 4 | 🏛️ **Government Schemes** | Central & State (Tamil Nadu) Pensions & EDLI Benefit Guidance |
| 5 | 🙏 **Funeral Support** | Hindu, Christian, Muslim rites & Municipal Funeral Permit Checklist |
| 6 | 💚 **Grief Support** | 24/7 Helpline Reference Card & Empathetic Companion |

---

## 📄 Key Features

- **Autonomous Agent Runtime Engine:** Perception → HTN Planner & DAG → Reflection → Confidence Evaluation → Execution.
- **Multilingual Support:** English, Tamil (தமிழ்), and Hindi (हिंदी).
- **PDF Auto-Generator:** Auto-detects case context and generates downloadable, pre-filled official application letters (Death Certificate, Legal Heir, Bank Claim, LIC Claim).
- **Session Persistence:** Save and restore full family context and chat sessions via unique Family IDs (e.g. `FAM-8921`).
- **New Session Reset:** Easily clear state to start fresh for new families.

---

## ⚙️ Tech Stack

- **Frontend:** React 19, Vite, Lucide Icons, Vanilla CSS
- **Backend:** FastAPI, Python, Uvicorn, SQLite
- **LLM Engine:** Groq API (`llama-3.3-70b-versatile` & `llama-3.1-8b-instant`)
- **PDF Engine:** FPDF2

---

## 📝 License

Built with ❤️ to assist families during their hardest moments.
